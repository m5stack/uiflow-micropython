# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

"""Run on the host with mpremote installed: python tab5_app_switch.py PORT.

Interrupts the running app. Both test programs run in RAM on a Tab5 or Tab5X.
"""

import argparse

from mpremote.transport_serial import SerialTransport


FIRST_APP = """
import M5, lvgl as lv, m5ui, time
from M5 import Widgets
M5.begin()
Widgets.setRotation(3)
m5ui.init()

def slow_callback(timer):
    print("in callback")
    # Let M5UI timer ticks queue while the USB interrupt arrives.
    time.sleep_ms(180)

try:
    page = m5ui.M5Page(bg_c=0x102030)
    page.screen_load()
    timer = lv.timer_create(slow_callback, 120, None)
    timer.set_repeat_count(1)
    for i in range(150):
        M5.update()
        time.sleep_ms(10)
    print("missed interrupt")
except KeyboardInterrupt:
    print("stopped")
finally:
    m5ui.deinit()
"""

SECOND_APP = """
import M5, lvgl as lv, m5ui, time
from M5 import Widgets
M5.begin()
Widgets.setRotation(3)
m5ui.init()
try:
    page = m5ui.M5Page(bg_c=0x102030)
    label = m5ui.M5Label("Second app", x=64, y=64, text_c=0xffffff, parent=page)
    page.screen_load()
    display = lv.display_get_default()
    assert (display.get_horizontal_resolution(), display.get_vertical_resolution()) == (1280, 720)
    tick = lv.tick_get()
    time.sleep_ms(180)
    assert lv.tick_get() != tick
    assert label.get_text() == "Second app"
finally:
    m5ui.deinit()
print("restarted")
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port")
    args = parser.parse_args()
    board = SerialTransport(args.port)
    try:
        board.enter_raw_repl(soft_reset=False)
        name, err = board.exec_raw("import os; print(os.uname().machine)")
        if err or b"Tab5" not in name:
            raise RuntimeError((name, err))
        board.exec_raw_no_follow(FIRST_APP)
        marker = b"in callback\r\n"
        output = board.read_until(1, marker, timeout_overall=5)
        if not output.endswith(marker):
            raise RuntimeError("M5UI callback did not start", output)
        board.serial.write(b"\x03")
        output, err = board.follow(timeout=5)
        if err or output.splitlines() != [b"stopped"]:
            raise RuntimeError("Ctrl-C did not reach the app", output, err)
        output, err = board.exec_raw(SECOND_APP, timeout=5)
        if err or output.splitlines() != [b"restarted"]:
            raise RuntimeError("Second app failed", output, err)
        print("PASS: one interrupt stopped the first app and the second app ran")
    finally:
        board.exit_raw_repl()
        board.close()


if __name__ == "__main__":
    main()
