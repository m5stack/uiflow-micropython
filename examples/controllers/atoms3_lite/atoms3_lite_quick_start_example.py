# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import os, sys, io
import M5
from M5 import *
from hardware import RGB
import time


rgb = None


is_on = None


def setup():
    global rgb, is_on

    M5.begin()
    rgb = RGB()
    rgb.set_brightness(40)
    rgb.fill_color(0x000000)
    is_on = False


def loop():
    global rgb, is_on
    M5.update()
    if BtnA.wasClicked():
        is_on = not is_on
        if is_on:
            rgb.fill_color(0xFF0000)
        else:
            rgb.fill_color(0x000000)
    time.sleep_ms(20)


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
