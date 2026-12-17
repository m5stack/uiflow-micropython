// SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
// SPDX-License-Identifier: MIT

#include <M5Unified.h>
#include "driver/i2c_master.h"
#include "lgfx/v1/platforms/esp32p4/Panel_DSI.hpp"
#include "preview.h"
#include "tab5x_camera.h"

static constexpr auto camera_board = static_cast<m5::board_t>(BOARD_ID);
static_assert(camera_board == m5::board_t::board_M5Tab5 || camera_board == m5::board_t::board_M5Tab5X);

// M5.begin() owns the bus and releases CAM_RST on the 0x43 expander.
extern "C" i2c_master_bus_handle_t tab5x_camera_i2c_bus(void) {
    i2c_master_bus_handle_t bus = nullptr;
    if (M5.getBoard() != camera_board ||
        i2c_master_get_bus_handle(M5.In_I2C.getPort(), &bus) != ESP_OK) {
        return nullptr;
    }
    return bus;
}

extern "C" void *tab5x_camera_panel_buffer(unsigned *rotation) {
    auto *panel = M5.Display.getPanel();
    if (M5.Display.getBoard() != camera_board || !panel ||
        !panel->getBus() || panel->getBus()->busType() != lgfx::bus_type_t::bus_dsi) {
        return nullptr;
    }
    const auto &geometry = panel->config();
    if (geometry.panel_width != TAB5X_CAMERA_HEIGHT || geometry.panel_height != TAB5X_CAMERA_WIDTH ||
        geometry.offset_rotation != 0) {
        return nullptr;
    }
    *rotation = M5.Display.getRotation();
    return static_cast<lgfx::Panel_DSI *>(panel)->config_detail().buffer;
}
