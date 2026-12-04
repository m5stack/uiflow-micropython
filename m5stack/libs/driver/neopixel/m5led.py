# SPDX-FileCopyrightText: 2025 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

# M5LED driver
from . import NeoPixel
from machine import Pin
from M5 import Led


class M5LED(NeoPixel):
    """Create a driver backed by the M5Unified LED controller.

    The M5Unified LED driver provides ``set_color()``, ``fill_color()``, and
    ``set_brightness()``. Use ``M5.Led`` directly for other operations.

    MicroPython Code Block:

        .. code-block:: python

            from driver.neopixel.m5led import M5LED

            led = M5LED()
    """

    def __init__(self) -> None:
        pass

    def _map(self, x: int, in_min: int, in_max: int, out_min: int, out_max: int) -> int:
        return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)

    def set_color(self, index: int, color: int) -> None:
        """Set one LED and apply it to the M5Unified LED controller immediately.

        :param int index: LED index, starting from 0.
        :param int color: Color in ``0xRRGGBB`` format.

        MicroPython Code Block:

            .. code-block:: python

                led.set_color(0, 0x00FF00)
        """
        if index < 0:
            return
        Led.setColor(index, color)
        Led.display()

    def fill_color(self, color: int) -> None:
        """Set all LEDs to one color and apply it immediately.

        :param int color: Color in ``0xRRGGBB`` format.

        MicroPython Code Block:

            .. code-block:: python

                led.fill_color(0xFF0000)
        """
        Led.setAllColor(color)
        Led.display()

    def set_brightness(self, br: int) -> None:
        """Set the brightness as a percentage from 0 to 100.

        :param int br: Brightness percentage.

        MicroPython Code Block:

            .. code-block:: python

                led.set_brightness(50)
        """
        br = self._map(br, 0, 100, 0, 255)
        Led.setBrightness(br)
