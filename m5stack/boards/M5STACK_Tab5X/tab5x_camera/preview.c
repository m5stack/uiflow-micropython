// SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
// SPDX-License-Identifier: MIT

#include <errno.h>
#include "driver/ppa.h"
#include "preview.h"
#include "tab5x_camera.h"

static ppa_client_handle_t client;

static int open_client(void) {
    if (!client) {
        const ppa_client_config_t config = {
            .oper_type = PPA_OPERATION_SRM, .max_pending_trans_num = 1,
        };
        esp_err_t err = ppa_register_client(&config, &client);
        if (err != ESP_OK) {
            return err == ESP_ERR_NO_MEM ? ENOMEM : EIO;
        }
    }
    return 0;
}

// Copy the CSI slot into an independently owned, cache-line aligned RGB565
// frame. This transfer has no panel rotation and preserves sensor coordinates.
int tab5x_copy_hd(const uint8_t *src, uint8_t *dst, const tab5x_view_t *view) {
    int error = open_client();
    if (error) return error;
    const ppa_srm_oper_config_t transfer = {
        .in = {
            .buffer = src, .pic_w = TAB5X_CAMERA_WIDTH, .pic_h = TAB5X_CAMERA_HEIGHT,
            .block_w = TAB5X_CAMERA_WIDTH, .block_h = TAB5X_CAMERA_HEIGHT,
            .srm_cm = PPA_SRM_COLOR_MODE_RGB565,
        },
        .out = {
            .buffer = dst, .buffer_size = TAB5X_CAMERA_FRAME_BYTES,
            .pic_w = TAB5X_CAMERA_WIDTH, .pic_h = TAB5X_CAMERA_HEIGHT, .srm_cm = PPA_SRM_COLOR_MODE_RGB565,
        },
        .mirror_x = view->hmirror, .mirror_y = view->vflip,
        .scale_x = 1, .scale_y = 1, .mode = PPA_TRANS_MODE_BLOCKING,
    };
    return ppa_do_scale_rotate_mirror(client, &transfer) == ESP_OK ? 0 : EIO;
}

// Synchronous RGB565 transfer shared by M5.Lcd.show and the LVGL flush
// callback. Apply only the panel transform, never the camera mirror/flip.
int tab5x_blit_hd(const uint8_t *frame, bool swap_bytes) {
    unsigned rotation;
    void *panel = tab5x_camera_panel_buffer(&rotation);
    if (!panel || !(rotation & 1) || rotation > 7) {
        return ENODEV;
    }
    // The PPA reads RGB565 words. Only its destination needs cache-line
    // alignment (checked, along with transfer size, by the IDF driver).
    if (!frame || ((uintptr_t)frame & 1) || frame == panel) {
        return EINVAL;
    }
    int error = open_client();
    if (error) return error;
    const ppa_srm_oper_config_t transfer = {
        .in = {
            .buffer = frame,
            .pic_w = TAB5X_CAMERA_WIDTH, .pic_h = TAB5X_CAMERA_HEIGHT,
            .block_w = TAB5X_CAMERA_WIDTH, .block_h = TAB5X_CAMERA_HEIGHT,
            .srm_cm = PPA_SRM_COLOR_MODE_RGB565,
        },
        .out = {
            .buffer = panel, .buffer_size = TAB5X_CAMERA_FRAME_BYTES,
            .pic_w = TAB5X_CAMERA_HEIGHT, .pic_h = TAB5X_CAMERA_WIDTH,
            .srm_cm = PPA_SRM_COLOR_MODE_RGB565,
        },
        .rotation_angle = (rotation & 2) ? PPA_SRM_ROTATION_ANGLE_90 : PPA_SRM_ROTATION_ANGLE_270,
        // After a quarter turn, panel X corresponds to image Y. M5GFX
        // rotations 5 and 7 add a reflection on that same panel axis.
        .mirror_x = (rotation & 4) != 0,
        .byte_swap = swap_bytes, .scale_x = 1.0f, .scale_y = 1.0f, .mode = PPA_TRANS_MODE_BLOCKING,
    };
    error = ppa_do_scale_rotate_mirror(client, &transfer) == ESP_OK ? 0 : EIO;
    if (!tab5x_camera_ready()) {
        int cleanup = tab5x_preview_close();
        if (!error) error = cleanup;
    }
    return error;
}

int tab5x_preview_close(void) {
    if (client) {
        if (ppa_unregister_client(client) != ESP_OK) {
            return EIO;
        }
        client = NULL;
    }
    return 0;
}
