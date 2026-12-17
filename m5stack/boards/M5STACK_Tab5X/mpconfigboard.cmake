# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

# Reuse Tab5 display, touch, audio, power and camera support.
include(${CMAKE_CURRENT_LIST_DIR}/../M5STACK_Tab5/mpconfigboard.cmake)

set(BOARD_ID 35)
list(APPEND SDKCONFIG_DEFAULTS
    boards/M5STACK_Tab5X/sdkconfig.p4x
)
