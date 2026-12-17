# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import os, sys, io
import M5
from M5 import *
import camera
import image


frame = None


def setup():
    global frame

    M5.begin()
    Widgets.setRotation(3)
    Widgets.fillScreen(0x000000)

    camera.init(pixformat=camera.RGB565, framesize=camera.FRAME_HD)
    camera.set_hmirror(True)
    camera.set_vflip(False)
    frame = camera.snapshot()


def loop():
    global frame
    M5.update()
    frame = camera.snapshot(into=frame)
    M5.Display.show(frame, 0, 0, frame.width(), frame.height())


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
