# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

# add cdrivers
include(${CMAKE_CURRENT_LIST_DIR}/cdriver/cdriver.cmake)

# add m5audio2 module
if(IDF_TARGET STREQUAL "esp32" OR IDF_TARGET STREQUAL "esp32s3" OR IDF_TARGET STREQUAL "esp32p4")
    include(${CMAKE_CURRENT_LIST_DIR}/m5audio2/m5audio2.cmake)
endif()

include(${CMAKE_CURRENT_LIST_DIR}/m5utils/m5utils.cmake)

if (M5_CAMERA_MODULE_ENABLE)
    if (BOARD_TYPE STREQUAL "cores3" OR BOARD_TYPE STREQUAL "stackchan")
        # Add OMV modules
        include(${CMAKE_CURRENT_LIST_DIR}/omv/micropython.cmake)
    else()
        # Add M5Camera module
        include(${CMAKE_CURRENT_LIST_DIR}/m5camera/m5camera.cmake)
    endif()
endif()

if (BOARD_TYPE STREQUAL "atoms3r_cam" OR BOARD_TYPE STREQUAL "stamps3bat")
    include(${CMAKE_CURRENT_LIST_DIR}/omv/omv_atoms3r_cam.cmake)
endif()

if (BOARD_TYPE STREQUAL "unit_poep4" OR
    BOARD_TYPE STREQUAL "unit_poep4x")
    include(${CMAKE_CURRENT_LIST_DIR}/lt6911/micropython.cmake)
endif()

# add m5can module
if(NOT IDF_TARGET STREQUAL "esp32c5" AND NOT IDF_TARGET STREQUAL "esp32c61")
    include(${CMAKE_CURRENT_LIST_DIR}/m5can/m5can.cmake)
endif()

# add m5unified module
include(${CMAKE_CURRENT_LIST_DIR}/m5unified/m5unified.cmake)

if(NOT IDF_TARGET STREQUAL "esp32c61")
    # add rf433 module
    include(${CMAKE_CURRENT_LIST_DIR}/rf433/micropython.cmake)

    # add rmt_ir module
    include(${CMAKE_CURRENT_LIST_DIR}/rmt_ir/micropython.cmake)
endif()

# QM33120 UWB support for Stamp hosts.
if(BOARD_TYPE STREQUAL "stamps3mini" OR
   BOARD_TYPE STREQUAL "stampc6" OR
   BOARD_TYPE STREQUAL "stampc5")
    include(${CMAKE_CURRENT_LIST_DIR}/uwb/micropython.cmake)
endif()

# add esp_zigbee_host module
include(${CMAKE_CURRENT_LIST_DIR}/esp_zigbee_host/micropython.cmake)

if(IDF_TARGET STREQUAL "esp32p4")
    # add esp_hosted_utils module
    include(${CMAKE_CURRENT_LIST_DIR}/esp_hosted_utils/micropython.cmake)
endif()

if(ADF_MODULE_ENABLE)
    include(${CMAKE_CURRENT_LIST_DIR}/adf_module/micropython.cmake)
endif()

if(MICROPY_PY_LVGL)
include(${CMAKE_CURRENT_LIST_DIR}/lv_binding_micropython/micropython.cmake)
include(${CMAKE_CURRENT_LIST_DIR}/lv_utils/lv_utils.cmake)
endif()

if(BOARD_TYPE STREQUAL "tab5" OR BOARD_TYPE STREQUAL "tab5x" OR BOARD_TYPE STREQUAL "stamp4x_hub")
    include(${CMAKE_CURRENT_LIST_DIR}/usbhost/micropython.cmake)
endif()

if(TAB5_CAMERA_DIR)
    include(${TAB5_CAMERA_DIR}/micropython.cmake)
endif()
