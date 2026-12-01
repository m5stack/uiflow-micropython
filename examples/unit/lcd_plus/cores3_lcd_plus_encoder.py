# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

"""Unit LCD Plus on CoreS3 or StackChan PORT.A.

Turn the knob to change the count, click to zero it, double-click to
switch the long-press time between 500 and 1000 ms, or hold the button.
"""

import time

import M5
from M5 import Widgets
from hardware import I2C, Pin
from unit import LCDPlusUnit


def main():
    M5.begin()
    i2c = I2C(0, scl=Pin(1), sda=Pin(2), freq=100000)
    lcd = LCDPlusUnit(i2c, address=0x3E)
    screen = lcd.display
    screen.setRotation(1)

    background = 0x222222
    foreground = 0xFFFFFF
    font = Widgets.FONTS.DejaVu18
    Widgets.fillScreen(background, screen)

    def label_at(text, x, y, width, color=foreground):
        # Render the widget in memory, then transfer just its rectangle over I2C.
        canvas = screen.newCanvas(width, 24, 16)
        canvas.fillScreen(background)
        label = Widgets.Label(text, 0, 0, 1, color, background, font, parent=canvas)
        canvas.push(x, y)

        def set_text(value):
            label.setText(value)
            canvas.push(x, y)

        return set_text

    label_at("Unit LCD Plus", 8, 8, 160, 0x66CCFF)
    set_button_text = label_at("Up", 177, 8, 62)
    label_at("Position", 8, 37, 80)

    position = lcd.get_encoder_position()
    set_position_text = label_at(str(position), 92, 37, 138)
    gesture = "Ready"
    set_gesture_text = label_at("Action: " + gesture, 8, 66, 224)
    hold_ms = lcd.get_long_press_ms()
    set_hold_text = label_at(f"Hold: {hold_ms} ms", 8, 95, 224)
    gestures = {
        LCDPlusUnit.EVENT_SINGLE_CLICK: "Single click",
        LCDPlusUnit.EVENT_DOUBLE_CLICK: "Double click",
        LCDPlusUnit.EVENT_LONG_PRESS: "Long press",
    }

    while True:
        M5.update()
        for _ in range(8):
            event = lcd.read_event()
            if event is None:
                break

            event_type = event["type"]
            if event_type == LCDPlusUnit.EVENT_PRESS:
                set_button_text("Down")
            elif event_type == LCDPlusUnit.EVENT_RELEASE:
                set_button_text("Up")

            if event_type == LCDPlusUnit.EVENT_SINGLE_CLICK:
                lcd.set_encoder_position(0)
            elif event_type == LCDPlusUnit.EVENT_DOUBLE_CLICK:
                hold_ms = 1000 if hold_ms == 500 else 500
                lcd.set_long_press_ms(hold_ms)
                set_hold_text(f"Hold: {hold_ms} ms")

            action = gestures.get(event_type)
            if action is not None and action != gesture:
                gesture = action
                set_gesture_text("Action: " + gesture)

        new_position = lcd.get_encoder_position()
        if new_position != position:
            position = new_position
            set_position_text(str(position))
        time.sleep_ms(20)


if __name__ == "__main__":
    main()
