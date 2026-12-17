// SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
// SPDX-License-Identifier: MIT

#include "py/runtime.h"
#include "py/mperrno.h"
#include "tab5x_camera.h"
#include "sensor.h"
#include "py_image.h"

static tab5x_view_t view;
static framesize_t current_size;

static void require_camera(void) {
    if (!tab5x_camera_ready()) {
        mp_raise_OSError(MP_ENODEV);
    }
}

static tab5x_view_t sized_view(int size) {
    tab5x_view_t next = view;
    switch (size) {
        case FRAMESIZE_QQVGA: next.width = 160; next.height = 120; break;
        case FRAMESIZE_QVGA: next.width = 320; next.height = 240; break;
        case FRAMESIZE_VGA: next.width = 640; next.height = 480; break;
        case FRAMESIZE_HD: next.width = TAB5X_CAMERA_WIDTH; next.height = TAB5X_CAMERA_HEIGHT; break;
        default: mp_raise_ValueError(MP_ERROR_TEXT("framesize must be QQVGA, QVGA, VGA or HD"));
    }
    return next;
}

static mp_obj_t camera_init(size_t n_args, const mp_obj_t *pos, mp_map_t *kw) {
    enum { ARG_pixformat, ARG_framesize };
    static const mp_arg_t allowed[] = {
        { MP_QSTR_pixformat, MP_ARG_INT, {.u_int = PIXFORMAT_RGB565} },
        { MP_QSTR_framesize, MP_ARG_OBJ, {.u_obj = MP_OBJ_NULL} },
    };
    mp_arg_val_t args[MP_ARRAY_SIZE(allowed)];
    mp_arg_parse_all(n_args, pos, kw, MP_ARRAY_SIZE(allowed), allowed, args);
    if (args[ARG_pixformat].u_int != PIXFORMAT_RGB565) {
        mp_raise_ValueError(MP_ERROR_TEXT("Tab5/Tab5X capture format is RGB565"));
    }
    bool was_open = tab5x_camera_ready();
    int size = args[ARG_framesize].u_obj == MP_OBJ_NULL
        ? (was_open ? current_size : FRAMESIZE_HD) : mp_obj_get_int(args[ARG_framesize].u_obj);
    tab5x_view_t next = sized_view(size);
    int error = tab5x_camera_open();
    if (error) {
        mp_raise_OSError(error);
    }
    if (!was_open) {
        next.hmirror = false;
        next.vflip = false;
    }
    current_size = size;
    view = next;
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_KW(camera_init_obj, 0, camera_init);

static mp_obj_t set_framesize(mp_obj_t size_in) {
    require_camera();
    int size = mp_obj_get_int(size_in);
    view = sized_view(size);
    current_size = size;
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_1(set_framesize_obj, set_framesize);

static mp_obj_t get_framesize(void) {
    require_camera();
    return MP_OBJ_NEW_SMALL_INT(current_size);
}
static MP_DEFINE_CONST_FUN_OBJ_0(get_framesize_obj, get_framesize);

static mp_obj_t set_hmirror(mp_obj_t enable) {
    require_camera();
    view.hmirror = mp_obj_is_true(enable);
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_1(set_hmirror_obj, set_hmirror);

static mp_obj_t get_hmirror(void) {
    require_camera();
    return mp_obj_new_bool(view.hmirror);
}
static MP_DEFINE_CONST_FUN_OBJ_0(get_hmirror_obj, get_hmirror);

static mp_obj_t set_vflip(mp_obj_t enable) {
    require_camera();
    view.vflip = mp_obj_is_true(enable);
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_1(set_vflip_obj, set_vflip);

static mp_obj_t get_vflip(void) {
    require_camera();
    return mp_obj_new_bool(view.vflip);
}
static MP_DEFINE_CONST_FUN_OBJ_0(get_vflip_obj, get_vflip);

static mp_obj_t camera_capture(void) {
    require_camera();
    vstr_t frame;
    vstr_init_len(&frame, view.width * view.height * 2);
    int error = tab5x_camera_read((uint8_t *)frame.buf, &view);
    if (error) {
        vstr_clear(&frame);
        mp_raise_OSError(error);
    }
    return mp_obj_new_bytes_from_vstr(&frame);
}
static MP_DEFINE_CONST_FUN_OBJ_0(camera_capture_obj, camera_capture);

static mp_obj_t camera_snapshot(size_t n_args, const mp_obj_t *pos, mp_map_t *kw) {
    static const mp_arg_t allowed[] = {
        { MP_QSTR_into, MP_ARG_KW_ONLY | MP_ARG_OBJ, {.u_obj = mp_const_none} },
    };
    mp_arg_val_t args[MP_ARRAY_SIZE(allowed)];
    mp_arg_parse_all(n_args, pos, kw, MP_ARRAY_SIZE(allowed), allowed, args);
    require_camera();
    bool fresh = args[0].u_obj == mp_const_none;
    mp_obj_t image = fresh ? py_image_camera_frame(view.width, view.height) : args[0].u_obj;
    py_image_obj_t *frame = py_image_ref(image);
    image_t *img = &frame->_cobj;
    if (img->pixfmt != OMV_PIXFORMAT_RGB565 || img->w != view.width || img->h != view.height ||
        img->size != view.width * view.height * 2) {
        mp_raise_ValueError(MP_ERROR_TEXT("into must match the RGB565 frame size"));
    }
    // Only a camera-owned, cache-aligned allocation can be a PPA destination.
    // bytearray() and detached drawing buffers use the CPU copy instead.
    int error = tab5x_camera_snapshot(img->data, &view, frame->storage && frame->native_rgb565);
    if (error) {
        if (fresh) py_image_release_pixels(frame);
        mp_raise_OSError(error);
    }
    if (!frame->native_rgb565) {
        uint16_t *pixels = (uint16_t *)img->data;
        for (size_t i = 0; i < img->size / 2; ++i) {
            pixels[i] = __builtin_bswap16(pixels[i]);
        }
    }
    return image;
}
static MP_DEFINE_CONST_FUN_OBJ_KW(camera_snapshot_obj, 0, camera_snapshot);

static mp_obj_t camera_deinit(void) {
    int error = tab5x_camera_close();
    if (error) {
        mp_raise_OSError(error);
    }
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_0(camera_deinit_obj, camera_deinit);

static const mp_rom_map_elem_t camera_globals_table[] = {
    { MP_ROM_QSTR(MP_QSTR___name__), MP_ROM_QSTR(MP_QSTR_camera) },
    { MP_ROM_QSTR(MP_QSTR_init), MP_ROM_PTR(&camera_init_obj) },
    { MP_ROM_QSTR(MP_QSTR_snapshot), MP_ROM_PTR(&camera_snapshot_obj) },
    { MP_ROM_QSTR(MP_QSTR_set_framesize), MP_ROM_PTR(&set_framesize_obj) },
    { MP_ROM_QSTR(MP_QSTR_framesize), MP_ROM_PTR(&set_framesize_obj) },
    { MP_ROM_QSTR(MP_QSTR_get_framesize), MP_ROM_PTR(&get_framesize_obj) },
    { MP_ROM_QSTR(MP_QSTR_set_hmirror), MP_ROM_PTR(&set_hmirror_obj) },
    { MP_ROM_QSTR(MP_QSTR_get_hmirror), MP_ROM_PTR(&get_hmirror_obj) },
    { MP_ROM_QSTR(MP_QSTR_set_vflip), MP_ROM_PTR(&set_vflip_obj) },
    { MP_ROM_QSTR(MP_QSTR_get_vflip), MP_ROM_PTR(&get_vflip_obj) },
    { MP_ROM_QSTR(MP_QSTR_RGB565), MP_ROM_INT(PIXFORMAT_RGB565) },
    // UIFlow2's OpenMV blocks use FRAME_* names. Keep the short names for existing scripts.
    { MP_ROM_QSTR(MP_QSTR_FRAME_QQVGA), MP_ROM_INT(FRAMESIZE_QQVGA) },
    { MP_ROM_QSTR(MP_QSTR_FRAME_QVGA), MP_ROM_INT(FRAMESIZE_QVGA) },
    { MP_ROM_QSTR(MP_QSTR_FRAME_VGA), MP_ROM_INT(FRAMESIZE_VGA) },
    { MP_ROM_QSTR(MP_QSTR_FRAME_HD), MP_ROM_INT(FRAMESIZE_HD) },
    { MP_ROM_QSTR(MP_QSTR_QQVGA), MP_ROM_INT(FRAMESIZE_QQVGA) },
    { MP_ROM_QSTR(MP_QSTR_QVGA), MP_ROM_INT(FRAMESIZE_QVGA) },
    { MP_ROM_QSTR(MP_QSTR_VGA), MP_ROM_INT(FRAMESIZE_VGA) },
    { MP_ROM_QSTR(MP_QSTR_HD), MP_ROM_INT(FRAMESIZE_HD) },
    { MP_ROM_QSTR(MP_QSTR_capture), MP_ROM_PTR(&camera_capture_obj) },
    { MP_ROM_QSTR(MP_QSTR_deinit), MP_ROM_PTR(&camera_deinit_obj) },
};
static MP_DEFINE_CONST_DICT(camera_globals, camera_globals_table);

const mp_obj_module_t tab5x_camera_module = {
    .base = { &mp_type_module },
    .globals = (mp_obj_dict_t *)&camera_globals,
};
MP_REGISTER_MODULE(MP_QSTR_camera, tab5x_camera_module);
