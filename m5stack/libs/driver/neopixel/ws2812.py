# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

# WS2812 dreiver
from . import NeoPixel
from machine import Pin


class WS2812(NeoPixel):
    """Create a WS2812 LED strip driver.

    :param int io: Data GPIO.
    :param int n: Number of LEDs in the strip.
    :param int bpp: Bytes per pixel. Default is 3.
    :param timing: Signal timing. Use 1 for 800 kHz, 0 for 400 kHz, or a custom tuple in nanoseconds. Default is 1.
    :type timing: int or tuple

    MicroPython Code Block:

        .. code-block:: python

            from driver.neopixel.ws2812 import WS2812

            strip = WS2812(io=2, n=30)
    """

    # G R B W
    ORDER = (1, 0, 2, 3)

    def __init__(self, io: int, n: int, bpp: int = 3, timing: int = 1) -> None:
        pin = Pin(io)
        self.br = 1.0
        super().__init__(pin=pin, n=n, bpp=bpp, timing=timing)
