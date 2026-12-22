# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import os, sys, io
import M5
from M5 import *
import time


label_title = None
label_state = None
label_tip = None


is_on = None


def setup():
    global label_title, label_state, label_tip, is_on

    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0x101820)
    label_title = Widgets.Label(
        "AtomS3", 8, 16, 1.0, 0xFFFFFF, 0x101820, Widgets.FONTS.Montserrat18
    )
    label_state = Widgets.Label("OFF", 8, 56, 1.0, 0x8A94A6, 0x101820, Widgets.FONTS.Montserrat24)
    label_tip = Widgets.Label(
        "Click BtnA", 8, 100, 1.0, 0x8A94A6, 0x101820, Widgets.FONTS.Montserrat12
    )

    is_on = False


def loop():
    global label_title, label_state, label_tip, is_on
    M5.update()
    if BtnA.wasClicked():
        is_on = not is_on
        if is_on:
            label_state.setColor(0x00E5A0, 0x101820)
            label_state.setText(str("ON"))
        else:
            label_state.setColor(0x8A94A6, 0x101820)
            label_state.setText(str("OFF"))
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
