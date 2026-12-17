# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

idf_component_register(SRCS "capture.c" "preview.c"
    INCLUDE_DIRS "."
    PRIV_REQUIRES esp_driver_i2c esp_driver_ppa esp_timer esp_driver_jpeg espressif__quirc)
