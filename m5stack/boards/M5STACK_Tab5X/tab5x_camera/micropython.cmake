# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

add_library(usermod_tab5x_camera INTERFACE)
set(tab5x_omv ${CMAKE_CURRENT_LIST_DIR}/../../../cmodules/omv)
target_sources(usermod_tab5x_camera INTERFACE
    ${CMAKE_CURRENT_LIST_DIR}/modcamera.c
    ${CMAKE_CURRENT_LIST_DIR}/photo.c
    ${tab5x_omv}/modules/py_image.c
    ${tab5x_omv}/modules/py_helper.c
    ${tab5x_omv}/imlib/draw.c
    ${tab5x_omv}/imlib/font.c
    ${tab5x_omv}/imlib/fmath.c
    ${tab5x_omv}/imlib/imlib.c
    ${tab5x_omv}/utils/utils.c)
target_include_directories(usermod_tab5x_camera INTERFACE
    ${tab5x_omv}/modules ${tab5x_omv}/imlib ${tab5x_omv}/utils
    ${tab5x_omv}/../../components/esp32-camera/driver/include
    ${tab5x_omv}/../../managed_components/espressif__quirc/quirc/lib)
target_include_directories(usermod_tab5x_camera INTERFACE ${CMAKE_CURRENT_LIST_DIR})
target_link_libraries(usermod_tab5x_camera INTERFACE idf::tab5x_camera idf::esp_driver_jpeg idf::espressif__esp_jpeg idf::espressif__quirc)
target_link_libraries(usermod INTERFACE usermod_tab5x_camera)
