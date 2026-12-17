// SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
// SPDX-License-Identifier: MIT

#pragma once

#include "tab5x_camera.h"

#ifdef __cplusplus
extern "C" {
#endif

void *tab5x_camera_panel_buffer(unsigned *rotation);
int tab5x_blit_hd(const uint8_t *frame, bool swap_bytes);
int tab5x_preview_close(void);
int tab5x_copy_hd(const uint8_t *src, uint8_t *dst, const tab5x_view_t *view);

#ifdef __cplusplus
}
#endif
