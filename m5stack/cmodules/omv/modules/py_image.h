#ifdef __cplusplus
extern "C" {
#endif

#pragma once

#include "py/obj.h"
#include "imlib.h"


typedef struct _py_image_obj_t {
    mp_obj_base_t base;
    image_t _cobj;
    #if MICROPY_HW_TAB5_CAMERA
    bool native_rgb565;
    bool view_exported;
    struct _py_image_pixels_t *storage;
    mp_obj_t exposed_pixels;
    #endif
} py_image_obj_t;

extern const mp_obj_type_t py_image_type;

mp_obj_t py_image(int width, int height, omv_pixformat_t pixfmt, uint32_t size, void *pixels);
mp_obj_t py_image_from_struct(image_t *img);
void *py_image_cobj(mp_obj_t img_obj);
#if MICROPY_HW_TAB5_CAMERA
py_image_obj_t *py_image_ref(mp_obj_t img_obj);
mp_obj_t py_image_camera_frame(int width, int height);
void py_image_release_pixels(py_image_obj_t *image);
#endif




#ifdef __cplusplus
}
#endif
