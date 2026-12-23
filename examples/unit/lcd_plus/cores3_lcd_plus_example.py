# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import os, sys, io
import M5
from M5 import *
from unit import LCDPlusUnit
from hardware import Pin
from hardware import I2C


label0 = None
title0 = None
label1 = None
label2 = None
i2c0 = None
lcdplus_0 = None


position = None
delta = None
type2 = None


def get_lcdplus_0_event(arg):
    global label0, title0, label1, label2, i2c0, lcdplus_0, position, delta, type2
    if arg is not None:
        position = arg.get("position", 0)
        delta = arg.get("delta", 0)
        type2 = arg.get("type", 0)
        label0.setText(str((str("pos:") + str(position))))
        label1.setText(str((str("delta:") + str(delta))))
        label2.setText(str((str("type:") + str(type2))))


def setup():
    global label0, title0, label1, label2, i2c0, lcdplus_0, position, delta, type2

    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0x222222)

    i2c0 = I2C(0, scl=Pin(1), sda=Pin(2), freq=400000)
    lcdplus_0 = LCDPlusUnit(i2c0, 0x3E)
    lcdplus_0_dis = lcdplus_0.display
    Widgets.fillScreen(0x000000, lcdplus_0_dis)
    label0 = Widgets.Label(
        "label0", 1, 54, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.Montserrat18, lcdplus_0_dis
    )
    title0 = Widgets.Title(
        "LCD Plus", 3, 0xFFFFFF, 0x0000FF, Widgets.FONTS.Montserrat18, lcdplus_0_dis
    )
    label1 = Widgets.Label(
        "label1", 2, 106, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.Montserrat18, lcdplus_0_dis
    )
    label2 = Widgets.Label(
        "label2", 1, 159, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.Montserrat18, lcdplus_0_dis
    )


def loop():
    global label0, title0, label1, label2, i2c0, lcdplus_0, position, delta, type2
    M5.update()
    get_lcdplus_0_event(lcdplus_0.read_event())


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
