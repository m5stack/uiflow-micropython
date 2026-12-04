# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

from driver.neopixel.sk6812 import SK6812


class RGBUnit(SK6812):
    """Control one or more RGB Units with the SK6812 driver.

    :param tuple port: Port pin pair. The second pin outputs the LED data
        and must support GPIO output.
    :param int number: Total number of LEDs. Count three per RGB Unit.

    UiFlow2 Code Block:

        |init.png|

    MicroPython Code Block:

        .. code-block:: python

            import M5
            from unit import RGBUnit

            M5.begin()
            strip = RGBUnit((1, 2), 3)  # CoreS3 Port A
    """

    def __init__(self, port, number):
        super().__init__(port[1], number)
