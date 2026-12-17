// SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
// SPDX-License-Identifier: MIT

#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum {
    TAB5X_CAMERA_WIDTH = 1280,
    TAB5X_CAMERA_HEIGHT = 720,
    TAB5X_CAMERA_FRAME_BYTES = TAB5X_CAMERA_WIDTH * TAB5X_CAMERA_HEIGHT * 2,
};

typedef struct {
    uint16_t width, height;
    bool hmirror, vflip;
} tab5x_view_t;

#ifdef __cplusplus
extern "C" {
#endif

// Calls run under the MicroPython GIL. Errors are positive POSIX errno values.
bool tab5x_camera_ready(void);
int tab5x_camera_open(void);
int tab5x_camera_read(uint8_t *pixels, const tab5x_view_t *view);
void *tab5x_alloc_pixels(size_t size);
int tab5x_camera_snapshot(uint8_t *pixels, const tab5x_view_t *view, bool dma_output);
int tab5x_camera_close(void);

#ifdef __cplusplus
}
#endif
