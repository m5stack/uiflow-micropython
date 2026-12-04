# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

# SK6812 dreiver
from . import NeoPixel
from machine import Pin


class SK6812(NeoPixel):
    """Create an SK6812 LED strip driver.

    :param int io: Data GPIO.
    :param int n: Number of LEDs in the strip.
    :param int bpp: Bytes per pixel. Use 3 for RGB and 4 for RGBW. Default is 3.
    :param timing: Signal timing. Use 1 for 800 kHz, 0 for 400 kHz, or a custom tuple in nanoseconds. Default is 1.
    :type timing: int or tuple

    MicroPython Code Block:

        .. code-block:: python

            from driver.neopixel.sk6812 import SK6812

            strip = SK6812(io=2, n=30)
    """

    # G R B W
    ORDER = (1, 0, 2, 3)

    def __init__(self, io: int, n: int, bpp: int = 3, timing: int = 1) -> None:
        pin = Pin(io)
        self.br = 1.0
        super().__init__(pin=pin, n=n, bpp=bpp, timing=timing)

    def set_screen(self, color_list: list) -> None:
        """Set LEDs from a list of packed colors and write the strip immediately.

        Start at LED 0 and provide at most one color per LED. A shorter
        list leaves the remaining LEDs unchanged.

        :param list color_list: Colors in ``0xRRGGBB`` or ``0xWWRRGGBB`` format.

        MicroPython Code Block:

            .. code-block:: python

                strip.set_screen([0xFF0000, 0x00FF00, 0x0000FF])
        """
        for i in range(len(color_list)):
            offset = i * self.bpp
            v = None
            if self.bpp == 3:
                v = self.color_to_rgb(color_list[i])
            elif self.bpp == 4:
                v = self.color_to_wrgb(color_list[i])
            for i in range(self.bpp):
                self.buf[offset + self.ORDER[i]] = v[i]
        self.write()
