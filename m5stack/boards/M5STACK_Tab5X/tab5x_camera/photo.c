// SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
// SPDX-License-Identifier: MIT

#include <string.h>
#include "driver/jpeg_encode.h"
#include "jpeg_decoder.h"
#include "esp_heap_caps.h"
#include "extmod/vfs.h"
#include "py/gc.h"
#include "py/mperrno.h"
#include "py/runtime.h"
#include "py/stream.h"
#include "py_image.h"

static void check_codec(esp_err_t status) {
    if (status == ESP_ERR_NO_MEM) {
        mp_raise_msg(&mp_type_MemoryError, MP_ERROR_TEXT("JPEG buffer"));
    }
    if (status != ESP_OK) {
        mp_raise_OSError(status == ESP_ERR_TIMEOUT ? MP_ETIMEDOUT : MP_EIO);
    }
}

typedef struct {
    nlr_jump_callback_node_t cleanup;
    uint8_t *data;
    uint16_t *converted;
} jpeg_buffer_t;

static void free_jpeg_buffer(void *ctx) {
    jpeg_buffer_t *buffer = ctx;
    heap_caps_free(buffer->converted);
    heap_caps_free(buffer->data);
}

static mp_obj_t write_image(mp_obj_t path, const uint8_t *pixels, size_t length) {
    mp_obj_t open_args[] = { path, MP_OBJ_NEW_QSTR(MP_QSTR_wb) };
    mp_obj_t file = mp_vfs_open(2, open_args, (mp_map_t *)&mp_const_empty_map);
    int error;
    size_t written = mp_stream_write_exactly(file, pixels, length, &error);
    mp_stream_close(file);
    if (error || written != length) {
        mp_raise_OSError(error ? error : MP_ENOSPC);
    }
    return mp_const_none;
}

static mp_obj_t encode_image(mp_obj_t image, int quality, mp_obj_t path) {
    py_image_obj_t *self = py_image_ref(image);
    image_t *img = &self->_cobj;
    if (quality < 1 || quality > 100) {
        mp_raise_ValueError(MP_ERROR_TEXT("JPEG quality must be 1..100"));
    }
    if (img->pixfmt == OMV_PIXFORMAT_JPEG) {
        return path == MP_OBJ_NULL ? image : write_image(path, img->data, img->size);
    }
    if (img->pixfmt != OMV_PIXFORMAT_RGB565) {
        mp_raise_ValueError(MP_ERROR_TEXT("expected an RGB565 image"));
    }
    jpeg_buffer_t buffer = {0};
    nlr_push_jump_callback(&buffer.cleanup, free_jpeg_buffer);
    // An unmodified camera snapshot is already in native P4 pixel order.
    // An image exposed through bytearray() or a drawing method is in UIFlow2 order.
    const uint8_t *input = img->data;
    if (!self->native_rgb565) {
        buffer.converted = heap_caps_malloc(img->size, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
        if (!buffer.converted) {
            check_codec(ESP_ERR_NO_MEM);
        }
        const uint16_t *source = (const uint16_t *)img->data;
        for (size_t i = 0; i < img->size / 2; ++i) {
            buffer.converted[i] = __builtin_bswap16(source[i]);
        }
        input = (const uint8_t *)buffer.converted;
    }
    const jpeg_encode_engine_cfg_t engine_cfg = {.timeout_ms = 1000};
    const jpeg_encode_cfg_t config = {
        .width = img->w, .height = img->h, .src_type = JPEG_ENCODE_IN_FORMAT_RGB565,
        .image_quality = quality, .sub_sample = JPEG_DOWN_SAMPLING_YUV422,
    };
    // Try one byte/pixel at typical qualities. The IDF reports a full DMA
    // descriptor as INVALID_STATE. Retry once with the original capacity.
    const jpeg_encode_memory_alloc_cfg_t alloc = {.buffer_direction = JPEG_ENC_ALLOC_OUTPUT_BUFFER};
    const size_t full = img->size + 1024;
    size_t request = quality <= 90 ? img->size / 2 + 1024 : full;
    uint32_t length = 0;
    for (;;) {
        size_t capacity = 0;
        buffer.data = jpeg_alloc_encoder_mem(request, &alloc, &capacity);
        if (!buffer.data) {
            gc_collect();
            buffer.data = jpeg_alloc_encoder_mem(request, &alloc, &capacity);
        }
        if (!buffer.data) check_codec(ESP_ERR_NO_MEM);
        jpeg_encoder_handle_t encoder;
        check_codec(jpeg_new_encoder_engine(&engine_cfg, &encoder));
        esp_err_t status = jpeg_encoder_process(encoder, &config, input, img->size,
            buffer.data, capacity, &length);
        jpeg_del_encoder_engine(encoder);
        if (status == ESP_ERR_INVALID_STATE && request < full) {
            heap_caps_free(buffer.data);
            buffer.data = NULL;
            request = full;
            continue;
        }
        check_codec(status);
        if (length < 4 || length > capacity) mp_raise_OSError(MP_EIO);
        break;
    }
    heap_caps_free(buffer.converted);
    buffer.converted = NULL;
    if (path != MP_OBJ_NULL) {
        // save() can stream straight from the encoder. Only jpg.encode()
        // needs an independent Python-owned copy of the compressed data.
        write_image(path, buffer.data, length);
        nlr_pop_jump_callback(true);
        return mp_const_none;
    }
    uint8_t *pixels = m_new(uint8_t, length);
    memcpy(pixels, buffer.data, length);
    nlr_pop_jump_callback(true);
    return py_image(img->w, img->h, OMV_PIXFORMAT_JPEG, length, pixels);
}

static mp_obj_t jpg_encode(size_t n_args, const mp_obj_t *args) {
    return encode_image(args[0], n_args == 2 ? mp_obj_get_int(args[1]) : 85, MP_OBJ_NULL);
}
static MP_DEFINE_CONST_FUN_OBJ_VAR_BETWEEN(jpg_encode_obj, 1, 2, jpg_encode);

static mp_obj_t jpg_decode(mp_obj_t image) {
    image_t *img = py_image_cobj(image);
    if (img->pixfmt != OMV_PIXFORMAT_JPEG) {
        mp_raise_ValueError(MP_ERROR_TEXT("expected a JPEG image"));
    }
    esp_jpeg_image_cfg_t cfg = {
        .indata = img->data, .indata_size = img->size, .out_format = JPEG_IMAGE_FORMAT_RGB565,
        .out_scale = JPEG_IMAGE_SCALE_0, .flags.swap_color_bytes = true,
    };
    esp_jpeg_image_output_t decoded;
    check_codec(esp_jpeg_get_image_info(&cfg, &decoded));
    cfg.outbuf_size = decoded.output_len;
    cfg.outbuf = m_new(uint8_t, cfg.outbuf_size);
    check_codec(esp_jpeg_decode(&cfg, &decoded));
    return py_image(decoded.width, decoded.height, OMV_PIXFORMAT_RGB565, decoded.output_len, cfg.outbuf);
}
static MP_DEFINE_CONST_FUN_OBJ_1(jpg_decode_obj, jpg_decode);

static mp_obj_t image_save(size_t n_args, const mp_obj_t *pos, mp_map_t *kw) {
    static const mp_arg_t allowed[] = {
        { MP_QSTR_path, MP_ARG_REQUIRED | MP_ARG_OBJ, {.u_obj = MP_OBJ_NULL} },
        { MP_QSTR_quality, MP_ARG_INT, {.u_int = 85} },
    };
    mp_arg_val_t args[MP_ARRAY_SIZE(allowed)];
    mp_arg_parse_all(n_args - 1, pos + 1, kw, MP_ARRAY_SIZE(allowed), allowed, args);
    return encode_image(pos[0], args[1].u_int, args[0].u_obj);
}
MP_DEFINE_CONST_FUN_OBJ_KW(tab5x_image_save_obj, 1, image_save);

static const mp_rom_map_elem_t jpg_globals_table[] = {
    { MP_ROM_QSTR(MP_QSTR___name__), MP_ROM_QSTR(MP_QSTR_jpg) },
    { MP_ROM_QSTR(MP_QSTR_encode), MP_ROM_PTR(&jpg_encode_obj) },
    { MP_ROM_QSTR(MP_QSTR_decode), MP_ROM_PTR(&jpg_decode_obj) },
};
static MP_DEFINE_CONST_DICT(jpg_globals, jpg_globals_table);
const mp_obj_module_t tab5x_jpg_module = {
    .base = { &mp_type_module }, .globals = (mp_obj_dict_t *)&jpg_globals,
};
MP_REGISTER_MODULE(MP_QSTR_jpg, tab5x_jpg_module);
