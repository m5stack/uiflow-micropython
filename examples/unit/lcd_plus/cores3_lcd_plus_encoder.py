# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

"""Show encoder position and button gestures on Unit LCD Plus at CoreS3 PORT.A."""

import time

import M5
from M5 import Widgets
from hardware import I2C, Pin
from unit import LCDPlusUnit


def main():
    M5.begin()
    i2c = I2C(0, scl=Pin(1), sda=Pin(2), freq=100000)
    lcd = LCDPlusUnit(i2c)
    lcd.display.setRotation(1)

    background = 0x222222
    foreground = 0xFFFFFF
    font = Widgets.FONTS.DejaVu18
    lcd.display.fillScreen(background)
    position_label = Widgets.Label(
        "Position: 0", 10, 35, 1, foreground, background, font, lcd.display
    )
    gesture_label = Widgets.Label(
        "Button: ready", 10, 75, 1, foreground, background, font, lcd.display
    )
    gestures = {
        LCDPlusUnit.EVENT_SINGLE_CLICK: "Single click",
        LCDPlusUnit.EVENT_DOUBLE_CLICK: "Double click",
        LCDPlusUnit.EVENT_LONG_PRESS: "Long press",
    }

    last_position = 0
    while True:
        M5.update()
        state = lcd.read_encoder_state()
        if state["position"] != last_position:
            last_position = state["position"]
            position_label.setText("Position: {}".format(last_position))

        for _ in range(min(state["pending_count"], 8)):
            event = lcd.peek_event()
            if event is None:
                break
            gesture = gestures.get(event["type"])
            if gesture is not None:
                gesture_label.setText("Button: " + gesture)
            lcd.acknowledge_event(event["sequence"])

        time.sleep_ms(20)


if __name__ == "__main__":
    main()
