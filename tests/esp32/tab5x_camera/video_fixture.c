// SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
// SPDX-License-Identifier: MIT

#undef NDEBUG
#include <assert.h>
#include <errno.h>
#include <fcntl.h>
#include <linux/videodev2.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/time.h>
#include <time.h>
#include "video_fixture.h"
#include "py/runtime.h"
#include "py_image.h"
#include "preview.h"
#include "tab5x_camera.h"

static bool video, opened, allocated, streaming, queued[2];
static uint8_t *slots[2];
static unsigned sequence;
static int bus;

static bool fault(const char *name) {
    const char *active = getenv("TAB5X_CAMERA_FAULT");
    return active && strcmp(active, name) == 0;
}

static int fail(int error) {
    errno = error;
    return -1;
}

i2c_master_bus_handle_t tab5x_camera_i2c_bus(void) {
    return fault("bus") ? NULL : &bus;
}

void *heap_caps_malloc(size_t size, unsigned caps) {
    assert(caps == (MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT | MALLOC_CAP_CACHE_ALIGNED));
    if (fault("native_alloc")) return NULL;
    void *pixels = NULL;
    return posix_memalign(&pixels, 64, size) == 0 ? pixels : NULL;
}

static bool ppa_active;
static uint8_t panel_marker;

void *tab5x_camera_panel_buffer(unsigned *rotation) {
    const char *setting = getenv("TAB5X_TEST_ROTATION");
    *rotation = setting ? atoi(setting) : 3;
    return fault("panel") ? NULL : &panel_marker;
}

esp_err_t ppa_register_client(const ppa_client_config_t *cfg, ppa_client_handle_t *client) {
    assert(!ppa_active && cfg->oper_type == PPA_OPERATION_SRM && cfg->max_pending_trans_num == 1);
    if (fault("ppa_alloc")) return ESP_ERR_NO_MEM;
    ppa_active = true;
    *client = &ppa_active;
    return ESP_OK;
}

esp_err_t ppa_do_scale_rotate_mirror(ppa_client_handle_t client, const ppa_srm_oper_config_t *op) {
    assert(ppa_active && client == &ppa_active);
    assert(op->in.pic_w == 1280 && op->in.pic_h == 720 && op->in.block_w == 1280 && op->in.block_h == 720);
    assert(op->in.srm_cm == PPA_SRM_COLOR_MODE_RGB565 && op->out.srm_cm == PPA_SRM_COLOR_MODE_RGB565);
    if (op->out.buffer != &panel_marker) {
        unsigned index = op->in.buffer == slots[0] ? 0 : 1;
        assert(streaming && op->in.buffer == slots[index] && !queued[index]);
        assert(op->rotation_angle == 0 && op->out.pic_w == 1280 && op->out.pic_h == 720);
        uint16_t *out = op->out.buffer;
        const uint16_t *in = op->in.buffer;
        for (unsigned y = 0; y < 720; ++y) {
            for (unsigned x = 0; x < 1280; ++x) {
                *out++ = in[(op->mirror_y ? 719-y : y)*1280 + (op->mirror_x ? 1279-x : x)];
            }
        }
        return ESP_OK;
    }
    assert(op->in.buffer != slots[0] && op->in.buffer != slots[1]);
    assert(op->out.buffer == &panel_marker && op->out.pic_w == 720 && op->out.pic_h == 1280);
    assert(op->out.buffer_size == TAB5X_CAMERA_FRAME_BYTES && op->mode == PPA_TRANS_MODE_BLOCKING);
    assert(op->rotation_angle == PPA_SRM_ROTATION_ANGLE_90 || op->rotation_angle == PPA_SRM_ROTATION_ANGLE_270);
    const char *expected = getenv("TAB5X_TEST_TRANSFORM");
    if (expected) {
        unsigned transform = (op->rotation_angle == PPA_SRM_ROTATION_ANGLE_90 ? 4 : 0)
            | (op->mirror_y ? 2 : 0) | (op->mirror_x ? 1 : 0);
        assert(transform == (unsigned)atoi(expected));
    }
    assert(op->in.block_offset_x == (1280 - op->in.block_w) / 2);
    assert(op->out.block_offset_y == op->in.block_offset_x);
    const char *swap = getenv("TAB5X_TEST_SWAP");
    assert(op->byte_swap == (swap && atoi(swap)));
    assert(op->scale_x == 1 && op->scale_y == 1 && !op->rgb_swap);
    return fault("ppa_draw") ? -1 : ESP_OK;
}

esp_err_t ppa_unregister_client(ppa_client_handle_t client) {
    assert(ppa_active && client == &ppa_active);
    ppa_active = false;
    return ESP_OK;
}

int esp_video_init_with_flags(const esp_video_init_config_t *config, unsigned flags) {
    assert(!video && flags == (ESP_VIDEO_INIT_FLAGS_MIPI_CSI | ESP_VIDEO_INIT_FLAGS_ISP));
    assert(!config->csi->sccb_config.init_sccb && config->csi->sccb_config.i2c_handle == &bus);
    assert(config->csi->sccb_config.freq == 100000 && config->csi->reset_pin == -1);
    video = true;
    return ESP_OK;
}

int esp_video_deinit_with_flags(unsigned flags) {
    assert(video && !opened && !allocated && !streaming);
    assert(flags == (ESP_VIDEO_INIT_FLAGS_MIPI_CSI | ESP_VIDEO_INIT_FLAGS_ISP));
    video = false;
    return ESP_OK;
}

int64_t esp_timer_get_time(void) {
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (int64_t)now.tv_sec * 1000000 + now.tv_nsec / 1000;
}

int fixture_open(const char *path, int flags) {
    assert(video && !opened && !strcmp(path, "/dev/video0") && flags == O_RDWR);
    if (fault("absent")) return fail(ENOENT);
    opened = true;
    return 51;
}

int fixture_close(int fd) {
    assert(fd == 51 && opened && !allocated && !streaming);
    opened = false;
    return 0;
}

void *fixture_map(void *addr, size_t size, int prot, int flags, int fd, off_t offset) {
    unsigned index = offset / 4096;
    assert(fd == 51 && allocated && index < 2 && !slots[index]);
    assert(!addr && size == TAB5X_CAMERA_FRAME_BYTES && flags == MAP_SHARED && (prot & PROT_READ));
    if (index == 1 && fault("map")) return MAP_FAILED;
    slots[index] = malloc(size);
    assert(slots[index]);
    return slots[index];
}

int fixture_unmap(void *addr, size_t size) {
    assert(!streaming && size == TAB5X_CAMERA_FRAME_BYTES);
    unsigned index = addr == slots[0] ? 0 : 1;
    assert(addr && addr == slots[index]);
    free(slots[index]);
    slots[index] = NULL;
    return 0;
}

int fixture_ioctl(int fd, unsigned long cmd, void *arg) {
    assert(opened && fd == 51);
    struct v4l2_buffer *buf = arg;
    switch (cmd) {
        case VIDIOC_S_FMT: {
            struct v4l2_pix_format *fmt = &((struct v4l2_format *)arg)->fmt.pix;
            assert(fmt->width == 1280 && fmt->height == 720 && fmt->pixelformat == V4L2_PIX_FMT_RGB565);
            if (fault("format")) fmt->width = 640;
            return 0;
        }
        case VIDIOC_REQBUFS: {
            unsigned count = ((struct v4l2_requestbuffers *)arg)->count;
            assert(!streaming && !slots[0] && !slots[1]);
            assert((count == 2 && !allocated) || (count == 0 && allocated));
            if (count && fault("allocate")) return fail(ENOMEM);
            allocated = count != 0;
            queued[0] = queued[1] = false;
            return 0;
        }
        case VIDIOC_QUERYBUF:
            assert(allocated && buf->index < 2);
            buf->length = TAB5X_CAMERA_FRAME_BYTES;
            buf->m.offset = buf->index * 4096;
            return 0;
        case VIDIOC_QBUF:
            assert(buf->index < 2 && !queued[buf->index]);
            if (streaming && fault("requeue")) return fail(EIO);
            queued[buf->index] = true;
            return 0;
        case VIDIOC_STREAMON:
            assert(!streaming && queued[0] && queued[1]);
            if (fault("start")) return fail(EIO);
            streaming = true;
            return 0;
        case VIDIOC_STREAMOFF:
            assert(streaming);
            if (fault("stop")) return fail(EIO);
            streaming = false;
            return 0;
        case VIDIOC_S_DQBUF_TIMEOUT: {
            struct timeval *limit = arg;
            long usec = limit->tv_sec * 1000000L + limit->tv_usec;
            assert(usec > 0 && usec <= 2000000);
            return 0;
        }
        case VIDIOC_DQBUF: {
            assert(streaming);
            if (fault("timeout")) return fail(EPERM);
            unsigned index = sequence++ % 2;
            assert(queued[index]);
            queued[index] = false;
            buf->index = fault("index") ? 2 : index;
            buf->flags = V4L2_BUF_FLAG_DONE;
            buf->bytesused = TAB5X_CAMERA_FRAME_BYTES - (fault("short") ? 1 : 0);
            uint16_t *pixels = (uint16_t *)slots[index];
            for (size_t i = 0; i < TAB5X_CAMERA_FRAME_BYTES / 2; i++) {
                pixels[i] = (uint16_t)(sequence + i);
            }
            return 0;
        }
        default:
            abort();
    }
}

// Stand in for the HD path of M5.Lcd.show() on the Unix port.
static mp_obj_t fixture_show(mp_obj_t obj) {
    py_image_obj_t *img = py_image_ref(obj);
    assert(img->_cobj.w == TAB5X_CAMERA_WIDTH && img->_cobj.h == TAB5X_CAMERA_HEIGHT);
    int error = tab5x_blit_hd(img->_cobj.data, !img->native_rgb565);
    if (!tab5x_camera_ready()) assert(!ppa_active);
    if (error) mp_raise_OSError(error);
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_1(fixture_show_obj, fixture_show);
static const mp_rom_map_elem_t lcd_globals_table[] = {
    { MP_ROM_QSTR(MP_QSTR___name__), MP_ROM_QSTR(MP_QSTR_lcd_fixture) },
    { MP_ROM_QSTR(MP_QSTR_show), MP_ROM_PTR(&fixture_show_obj) },
};
static MP_DEFINE_CONST_DICT(lcd_globals, lcd_globals_table);
const mp_obj_module_t lcd_fixture_module = {
    .base = { &mp_type_module },
    .globals = (mp_obj_dict_t *)&lcd_globals,
};
MP_REGISTER_MODULE(MP_QSTR_lcd_fixture, lcd_fixture_module);
