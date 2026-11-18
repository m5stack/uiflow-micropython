/*
 * SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
 *
 * SPDX-License-Identifier: MIT
 */
#pragma once

#include <M5GFX.h>
#include <LGFX_Fonts.hpp>

// Match the public Montserrat12 alias on Unit C6L's monochrome OLED. Using
// the antialiased font here bypasses that alias and dithers the glyph edges.
static inline const m5gfx::IFont *m5_default_font() {
    #if BOARD_ID == 25
    return &m5gfx::fonts::DejaVu9;
    #else
    return &m5gfx::fonts::lvFontMontserrat12;
    #endif
}
