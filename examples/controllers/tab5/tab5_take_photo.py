# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import os, sys, io
import M5
from M5 import *
import camera
import image


file_0 = None


frame = None
touched = None
held = None
number = None
path = None


def setup():
    global file_0, frame, touched, held, number, path

    M5.begin()
    Widgets.setRotation(3)
    Widgets.fillScreen(0x000000)

    camera.init(pixformat=camera.RGB565, framesize=camera.FRAME_HD)
    camera.set_hmirror(True)
    camera.set_vflip(False)
    held = False
    number = 0
    frame = camera.snapshot()


def loop():
    global file_0, frame, touched, held, number, path
    M5.update()
    frame = camera.snapshot(into=frame)
    M5.Display.show(frame, 0, 0, frame.width(), frame.height())
    touched = (M5.Touch.getCount()) > 0
    if touched and not held:
        while True:
            number = number + 1
            path = str((str("res/img/photo_") + str(number))) + str(".jpg")
            try:
                file_0 = open("/flash/" + str(path), "rb")
                file_0.close()
            except:
                break

        frame.save("/flash/" + str(path), 85)
        print(path)
    held = touched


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
