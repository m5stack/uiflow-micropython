# SPDX-FileCopyrightText: 2025 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import os, sys, io
import M5
from M5 import *
from base import AtomicTFCardBase
import time


title0 = None
base_tfcard = None


def setup():
    global title0, base_tfcard

    M5.begin()
    title0 = Widgets.Title("TFCard e.g.", 3, 0xFFFFFF, 0x0000FF, Widgets.FONTS.DejaVu18)

    base_tfcard = AtomicTFCardBase(slot=3, width=1, sck=7, miso=8, mosi=6, freq=1000000)
    os.chdir("/sd")
    print((str("Current dir:") + str((os.getcwd()))))
    print(str("Files in /sd/: ") + str(os.listdir("/sd/")))
    if "sdcard_test" not in os.listdir("/sd/"):
        print("Creating 'sdcard_test' in /sd/")
        os.mkdir("/sd/sdcard_test")
        print(str("'sdcard_test' is a directory: ") + str(os.stat("/sd/sdcard_test")[0] == 0x4000))
        print(str("'sdcard_test' is a file: ") + str(os.stat("/sd/sdcard_test")[0] == 0x8000))
        print("Removing the new directory in 1 second")
        time.sleep(1)
        os.rmdir("/sd/sdcard_test")
        if "sdcard_test" not in os.listdir("/sd/"):
            print("Directory 'sdcard_test' deleted successfully")
    else:
        print("Skipping /sd/sdcard_test: the name is already in use")


def loop():
    global title0, base_tfcard
    M5.update()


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
