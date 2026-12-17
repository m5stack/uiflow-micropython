# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import os, sys, io
import M5
from M5 import *
import camera
import image


import math

frame = None
code = None
corners = None
p0 = None
offset_x = None
offset_y = None
p1 = None
payload = None


def setup():
    global frame, corners, p0, offset_x, offset_y, payload, p1

    M5.begin()
    Widgets.setRotation(3)
    Widgets.fillScreen(0x000000)

    camera.init(pixformat=camera.RGB565, framesize=camera.FRAME_QVGA)
    camera.set_hmirror(True)
    camera.set_vflip(False)
    frame = camera.snapshot()
    offset_x = round((1280 - (frame.width())) / 2)
    offset_y = round((720 - (frame.height())) / 2)


def loop():
    global frame, corners, p0, offset_x, offset_y, payload, p1
    M5.update()
    frame = camera.snapshot(into=frame)
    for code in frame.find_qrcodes():
        corners = code.corners()
        p0 = corners[-1]
        for p1 in corners:
            frame.draw_line(p0[0], p0[-1], p1[0], p1[-1], color=0x33FF99, thickness=3)
            p0 = p1
        payload = code.payload()
        frame.draw_string(4, 4, str(payload), color=0xFFCC33, scale=2)
        print(payload)
    M5.Display.show(frame, offset_x, offset_y, frame.width(), frame.height())


if __name__ == "__main__":
    try:
        setup()
        while True:
            loop()
    except (Exception, KeyboardInterrupt) as e:
        try:
            from utility import print_error_msg

            print_error_msg(e)
        except ImportError:
            print("please update to latest firmware")
