# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import os, sys, io
import M5
from M5 import *
import m5ui
import lvgl as lv
import camera
import image


page0 = None
viewfinder = None
status = None
shutter = None
file_0 = None


capture_requested = None
frame = None
number = None
path = None


def shutter_clicked_event(event_struct):
    global page0, viewfinder, status, shutter, file_0, capture_requested, frame, number, path
    capture_requested = True


def shutter_event_handler(event_struct):
    global page0, viewfinder, status, shutter, file_0, capture_requested, frame, number, path
    event = event_struct.code
    if event == lv.EVENT.CLICKED and True:
        shutter_clicked_event(event_struct)
    return


def setup():
    global page0, viewfinder, status, shutter, file_0, capture_requested, frame, number, path

    M5.begin()
    Widgets.setRotation(3)
    m5ui.init()
    page0 = m5ui.M5Page(bg_c=0x101A29)
    viewfinder = m5ui.M5Canvas(
        x=480,
        y=140,
        w=320,
        h=240,
        color_format=lv.COLOR_FORMAT.ARGB8888,
        bg_c=0x000000,
        bg_opa=255,
        parent=page0,
    )
    status = m5ui.M5Label(
        "Tap to save a photo",
        x=510,
        y=422,
        text_c=0xE1EDF8,
        bg_c=0x101A29,
        bg_opa=0,
        font=lv.font_montserrat_24,
        parent=page0,
    )
    shutter = m5ui.M5Button(
        text="Take photo",
        x=480,
        y=510,
        bg_c=0x1463DB,
        text_c=0xFFFFFF,
        font=lv.font_montserrat_36,
        parent=page0,
    )

    shutter.add_event_cb(shutter_event_handler, lv.EVENT.ALL, None)

    camera.init(pixformat=camera.RGB565, framesize=camera.FRAME_QVGA)
    camera.set_hmirror(True)
    camera.set_vflip(False)
    frame = camera.snapshot()
    capture_requested = False
    number = 0
    shutter.set_size(320, 96)
    page0.screen_load()
    status.align_to(page0, lv.ALIGN.TOP_MID, 0, 422)


def loop():
    global page0, viewfinder, status, shutter, file_0, capture_requested, frame, number, path
    M5.update()
    frame = camera.snapshot(into=frame)
    viewfinder.set_buffer(memoryview(frame), frame.width(), frame.height(), lv.COLOR_FORMAT.RGB565)
    if capture_requested:
        capture_requested = False
        while True:
            number = number + 1
            path = str((str("res/img/photo_") + str(number))) + str(".jpg")
            try:
                file_0 = open("/flash/" + str(path), "rb")
                file_0.close()
            except:
                break

        try:
            frame.save("/flash/" + str(path), 85)
            status.set_text(str((str("Saved /flash/") + str(path))))
        except:
            status.set_text(str("Save failed. Check storage."))

        status.align_to(page0, lv.ALIGN.TOP_MID, 0, 422)


if __name__ == "__main__":
    try:
        setup()
        while True:
            loop()
    except (Exception, KeyboardInterrupt) as e:
        try:
            m5ui.deinit()
            from utility import print_error_msg

            print_error_msg(e)
        except ImportError:
            print("please update to latest firmware")
