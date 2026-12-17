// SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
// SPDX-License-Identifier: MIT

#include <errno.h>
#include <fcntl.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/time.h>
#include <unistd.h>
#include "driver/i2c_master.h"
#include "esp_log.h"
#include "esp_heap_caps.h"
#include "esp_timer.h"
#include "esp_video_device.h"
#include "esp_video_init.h"
#include "esp_video_ioctl.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "linux/videodev2.h"
#include "preview.h"
#include "tab5x_camera.h"

#define VIDEO_FLAGS (ESP_VIDEO_INIT_FLAGS_MIPI_CSI | ESP_VIDEO_INIT_FLAGS_ISP)
enum { BUFFER_COUNT = 2, FRAME_TIMEOUT_US = 2000000 };

i2c_master_bus_handle_t tab5x_camera_i2c_bus(void);

static struct {
    int fd;
    int64_t last_frame_us;
    bool video_owned, buffers_owned, streaming, ready;
    struct {
        void *data;
        size_t size;
    } buffers[BUFFER_COUNT];
} camera = { .fd = -1 };

static int video_error(esp_err_t err) {
    switch (err) {
        case ESP_OK: return 0;
        case ESP_ERR_NO_MEM: return ENOMEM;
        case ESP_ERR_NOT_FOUND: return ENODEV;
        case ESP_ERR_TIMEOUT: return ETIMEDOUT;
        default: return EIO;
    }
}

bool tab5x_camera_ready(void) {
    return camera.ready;
}

int tab5x_camera_close(void) {
    camera.ready = false;
    camera.last_frame_us = 0;
    // Retain ownership of any unfinished step so deinit/init can retry.
    // In particular, never unmap a buffer that CSI may still be writing.
    if (camera.streaming) {
        enum v4l2_buf_type type = V4L2_BUF_TYPE_VIDEO_CAPTURE;
        if (ioctl(camera.fd, VIDIOC_STREAMOFF, &type) < 0) {
            return errno;
        }
        camera.streaming = false;
    }
    for (unsigned i = 0; i < BUFFER_COUNT; ++i) {
        if (camera.buffers[i].data) {
            if (munmap(camera.buffers[i].data, camera.buffers[i].size) < 0) {
                return errno;
            }
            camera.buffers[i].data = NULL;
        }
    }
    if (camera.buffers_owned) {
        struct v4l2_requestbuffers release = {
            .type = V4L2_BUF_TYPE_VIDEO_CAPTURE, .memory = V4L2_MEMORY_MMAP,
        };
        if (ioctl(camera.fd, VIDIOC_REQBUFS, &release) < 0) {
            return errno;
        }
        camera.buffers_owned = false;
    }
    if (camera.fd >= 0) {
        if (close(camera.fd) < 0) {
            return errno;
        }
        camera.fd = -1;
    }
    if (camera.video_owned) {
        int error = video_error(esp_video_deinit_with_flags(VIDEO_FLAGS));
        if (error) {
            return error;
        }
        camera.video_owned = false;
    }
    return tab5x_preview_close();
}

static int start_capture(void) {
    i2c_master_bus_handle_t bus = tab5x_camera_i2c_bus();
    if (!bus) {
        return ENODEV;
    }
    // Allow the sensor to settle even if called immediately after M5.begin().
    vTaskDelay(pdMS_TO_TICKS(10) + 1);
    const esp_video_init_csi_config_t csi = {
        .sccb_config = { .init_sccb = false, .i2c_handle = bus, .freq = 100000 },
        .reset_pin = -1, .pwdn_pin = -1,
    };
    const esp_video_init_config_t config = { .csi = &csi };
    int error = video_error(esp_video_init_with_flags(&config, VIDEO_FLAGS));
    if (error) {
        return error;
    }
    camera.video_owned = true;
    // esp_video may initialize the ISP even when sensor detection fails.
    camera.fd = open(ESP_VIDEO_MIPI_CSI_DEVICE_NAME, O_RDWR);
    if (camera.fd < 0) {
        return errno == ENOENT ? ENODEV : errno;
    }
    struct v4l2_format fmt = {
        .type = V4L2_BUF_TYPE_VIDEO_CAPTURE,
        .fmt.pix = {
            .width = TAB5X_CAMERA_WIDTH, .height = TAB5X_CAMERA_HEIGHT,
            .pixelformat = V4L2_PIX_FMT_RGB565,
        },
    };
    if (ioctl(camera.fd, VIDIOC_S_FMT, &fmt) < 0) {
        return errno;
    }
    if (fmt.fmt.pix.width != TAB5X_CAMERA_WIDTH || fmt.fmt.pix.height != TAB5X_CAMERA_HEIGHT ||
        fmt.fmt.pix.pixelformat != V4L2_PIX_FMT_RGB565) {
        return EIO;
    }
    struct v4l2_requestbuffers req = {
        .count = BUFFER_COUNT, .type = V4L2_BUF_TYPE_VIDEO_CAPTURE, .memory = V4L2_MEMORY_MMAP,
    };
    if (ioctl(camera.fd, VIDIOC_REQBUFS, &req) < 0) {
        return errno;
    }
    camera.buffers_owned = true;
    if (req.count != BUFFER_COUNT) {
        return ENOMEM;
    }
    for (unsigned i = 0; i < BUFFER_COUNT; ++i) {
        struct v4l2_buffer buf = {
            .type = V4L2_BUF_TYPE_VIDEO_CAPTURE, .memory = V4L2_MEMORY_MMAP, .index = i,
        };
        if (ioctl(camera.fd, VIDIOC_QUERYBUF, &buf) < 0) {
            return errno;
        }
        if (buf.length < TAB5X_CAMERA_FRAME_BYTES) {
            return EIO;
        }
        void *data = mmap(NULL, buf.length, PROT_READ | PROT_WRITE, MAP_SHARED, camera.fd, buf.m.offset);
        if (data == MAP_FAILED || !data) {
            return ENOMEM;
        }
        camera.buffers[i].data = data;
        camera.buffers[i].size = buf.length;
        if (ioctl(camera.fd, VIDIOC_QBUF, &buf) < 0) {
            return errno;
        }
    }
    enum v4l2_buf_type type = V4L2_BUF_TYPE_VIDEO_CAPTURE;
    if (ioctl(camera.fd, VIDIOC_STREAMON, &type) < 0) {
        return errno;
    }
    camera.streaming = true;
    camera.ready = true;
    return 0;
}

int tab5x_camera_open(void) {
    if (camera.ready) {
        return 0;
    }
    int error = tab5x_camera_close();
    if (error) {
        return error;
    }
    error = start_capture();
    if (error) {
        int cleanup = tab5x_camera_close();
        if (cleanup) {
            ESP_LOGE("camera", "capture cleanup failed: %d", cleanup);
        }
    }
    return error;
}

// The CSI/ISP always delivers HD. For 4:3 output, sample the centres of
// destination pixels from a centred 960x720 crop. All supported scale
// ratios (1, 3/2, 3 and 6) are exact in half-pixel units.
static void copy_view(uint16_t *out, const uint16_t *in, const tab5x_view_t *view) {
    int width = view->width, height = view->height;
    if (width == TAB5X_CAMERA_WIDTH && !view->hmirror && !view->vflip) {
        memcpy(out, in, TAB5X_CAMERA_FRAME_BYTES);
        return;
    }
    // Stage each output line internally so CSI reads and PSRAM writes do not
    // compete on every pixel. Camera operations are serialized by the GIL.
    static uint16_t line[TAB5X_CAMERA_WIDTH];
    int crop = width == TAB5X_CAMERA_WIDTH ? width : 960;
    int left = (TAB5X_CAMERA_WIDTH - crop) / 2;
    int step = 2 * crop / width;
    for (int y = 0; y < height; ++y) {
        int sy = ((view->vflip ? height - 1 - y : y) * step + step / 2) / 2;
        const uint16_t *row = in + sy * TAB5X_CAMERA_WIDTH + left;
        int sx = step / 2 + (view->hmirror ? (width - 1) * step : 0);
        int dx = view->hmirror ? -step : step;
        for (int x = 0; x < width; ++x, sx += dx) {
            line[x] = row[sx / 2];
        }
        memcpy(out, line, width * sizeof(*out));
        out += width;
    }
}

// Every capture owns its pixels. Return the CSI slot as soon as the copy finishes.
static int process_frame(uint8_t *snapshot, const tab5x_view_t *view, unsigned frames_to_skip, bool dma_output) {
    if (!camera.ready) {
        return ENODEV;
    }
    int64_t deadline = esp_timer_get_time() + FRAME_TIMEOUT_US;
    for (unsigned i = 0; i <= frames_to_skip; ++i) {
        int64_t left = deadline - esp_timer_get_time();
        if (left < 1000) {
            return ETIMEDOUT;
        }
        struct timeval timeout = { .tv_sec = left / 1000000, .tv_usec = left % 1000000 };
        if (ioctl(camera.fd, VIDIOC_S_DQBUF_TIMEOUT, &timeout) < 0) {
            return errno;
        }
        struct v4l2_buffer buf = { .type = V4L2_BUF_TYPE_VIDEO_CAPTURE, .memory = V4L2_MEMORY_MMAP };
        if (ioctl(camera.fd, VIDIOC_DQBUF, &buf) < 0) {
            // esp_video 2.3 maps an empty dequeue at its deadline to EPERM.
            return errno == EPERM || errno == EAGAIN ? ETIMEDOUT : errno;
        }
        if (buf.index >= BUFFER_COUNT) {
            camera.ready = false;
            return EIO;
        }
        bool valid = (buf.flags & V4L2_BUF_FLAG_DONE) && !(buf.flags & V4L2_BUF_FLAG_ERROR) &&
            buf.bytesused == TAB5X_CAMERA_FRAME_BYTES;
        int result = valid ? 0 : EIO;
        if (valid && i == frames_to_skip) {
            const uint8_t *data = camera.buffers[buf.index].data;
            if (dma_output && view->width == TAB5X_CAMERA_WIDTH) {
                result = tab5x_copy_hd(data, snapshot, view);
            } else {
                copy_view((uint16_t *)snapshot, (const uint16_t *)data, view);
            }
        }
        if (ioctl(camera.fd, VIDIOC_QBUF, &buf) < 0) {
            camera.ready = false;
            return errno;
        }
        if (result) {
            return result;
        }
    }
    camera.last_frame_us = esp_timer_get_time();
    return 0;
}

int tab5x_camera_read(uint8_t *pixels, const tab5x_view_t *view) {
    return process_frame(pixels, view, BUFFER_COUNT, false);
}

void *tab5x_alloc_pixels(size_t size) {
    return heap_caps_malloc(size, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT | MALLOC_CAP_CACHE_ALIGNED);
}

int tab5x_camera_snapshot(uint8_t *pixels, const tab5x_view_t *view, bool dma_output) {
    // After an idle period both CSI slots may predate the shutter. During a
    // live snapshot/show loop use the next frame instead of discarding two.
    const int64_t queue_time_us = BUFFER_COUNT * 1000000 / 30;
    bool stale = !camera.last_frame_us || esp_timer_get_time() - camera.last_frame_us > queue_time_us;
    return process_frame(pixels, view, stale ? BUFFER_COUNT : 0, dma_output);
}
