# NeoPixel driver for MicroPython
# MIT license; Copyright (c) 2016 Damien P. George, 2021 Jim Mussared
# Copyright (c) 2024 M5Stack Technology CO LTD

from machine import bitstream, Pin


class NeoPixel:
    """Create a driver for WS2812 and similar addressable LED strips.

    The driver stores pixel data in a buffer. ``set_color()``,
    ``fill_color()``, and ``set_brightness()`` update the strip immediately,
    while ``fill()`` and indexed assignment change only the buffer until
    ``write()`` is called.

    When creating ``NeoPixel`` directly, set the brightness before using
    packed colors. ``WS2812`` and ``SK6812`` initialize it to 100 percent.

    :param Pin pin: The pin used to drive the LED strip.
    :param int n: Number of LEDs in the strip.
    :param int bpp: Bytes per pixel. Use 3 for RGB and 4 for RGBW. Default is 3.
    :param timing: Signal timing. Use 1 for 800 kHz, 0 for 400 kHz, or a custom tuple in nanoseconds. Default is 1.
    :type timing: int or tuple

    MicroPython Code Block:

        .. code-block:: python

            from machine import Pin
            from driver.neopixel import NeoPixel

            strip = NeoPixel(Pin(2), 30)
            strip.set_brightness(100)
    """

    ORDER = (1, 0, 2, 3)

    def __init__(self, pin: Pin, n: int, bpp: int = 3, timing: int = 1) -> None:
        self.pin = pin
        self.n = n
        self.bpp = bpp
        self.buf = bytearray(n * bpp)
        # Drive LOW immediately so the first bitstream call sees a clean
        # WS2812 reset, even if this pin was previously used as I2C SDA
        # (e.g. AtomS3 Lite Port A G2, Fire Port A G21) and left HIGH by pull-up.
        self.pin.init(pin.OUT, value=0)
        self.timing = (
            ((400, 850, 800, 450) if timing else (800, 1700, 1600, 900))
            if isinstance(timing, int)
            else timing
        )

    def __len__(self) -> int:
        """Return the number of LEDs in the strip.

        :returns: Number of LEDs.
        :rtype: int

        MicroPython Code Block:

            .. code-block:: python

                len(strip)
        """
        return self.n

    def __setitem__(self, i: int, v: int) -> None:
        """Set one pixel in the buffer using an ``(r, g, b)`` or ``(r, g, b, w)`` tuple.

        This stores the channel values without applying the brightness
        setting. Call ``write()`` to update the LEDs.

        :param int i: LED index, starting from 0.
        :param tuple v: Pixel color values.

        MicroPython Code Block:

            .. code-block:: python

                strip[0] = (255, 0, 0)
                strip.write()
        """
        offset = i * self.bpp
        for i in range(self.bpp):
            self.buf[offset + self.ORDER[i]] = v[i]

    def __getitem__(self, i: int) -> tuple:
        """Return the color of one pixel as a tuple.

        :param int i: LED index, starting from 0.
        :returns: Pixel color values.
        :rtype: tuple

        MicroPython Code Block:

            .. code-block:: python

                color = strip[0]
        """
        offset = i * self.bpp
        return tuple(self.buf[offset + self.ORDER[i]] for i in range(self.bpp))

    def fill(self, v: int) -> None:
        """Fill the whole buffer with one color tuple.

        This stores the channel values without applying the brightness
        setting. Call ``write()`` to update the LEDs.

        :param tuple v: Color tuple in ``(r, g, b)`` or ``(r, g, b, w)`` order.

        MicroPython Code Block:

            .. code-block:: python

                strip.fill((255, 0, 0))
                strip.write()
        """
        b = self.buf
        l = len(self.buf)
        bpp = self.bpp
        for i in range(bpp):
            c = v[i]
            j = self.ORDER[i]
            while j < l:
                b[j] = c
                j += bpp

    def write(self) -> None:
        """Send the current buffer to the strip.

        MicroPython Code Block:

            .. code-block:: python

                strip.write()
        """
        bitstream(self.pin, 0, self.timing, self.buf)

    def color_to_rgb(self, c: int) -> tuple:
        """Convert a packed color to an ``(r, g, b)`` tuple scaled by brightness.

        :param int c: Packed color in ``0xRRGGBB`` format.
        :returns: Scaled RGB values.
        :rtype: tuple

        MicroPython Code Block:

            .. code-block:: python

                strip.color_to_rgb(0xFF0000)
        """
        v = []
        v.append(int(((c >> 16) & 0xFF) * self.br))  # R
        v.append(int(((c >> 8) & 0xFF) * self.br))  # G
        v.append(int(((c >> 0) & 0xFF) * self.br))  # B
        return tuple(v)

    def color_to_wrgb(self, c: int) -> tuple:
        """Convert a packed color to an ``(r, g, b, w)`` tuple scaled by brightness.

        :param int c: Packed color in ``0xWWRRGGBB`` format.
        :returns: Scaled RGBW values.
        :rtype: tuple

        MicroPython Code Block:

            .. code-block:: python

                strip.color_to_wrgb(0x00FF0000)
        """
        v = []
        v.append(int(((c >> 16) & 0xFF) * self.br))  # R
        v.append(int(((c >> 8) & 0xFF) * self.br))  # G
        v.append(int(((c >> 0) & 0xFF) * self.br))  # B
        v.append(int(((c >> 24) & 0xFF) * self.br))  # W
        return tuple(v)

    def set_color(self, i, c: int) -> None:
        """Set one LED and write it to the strip immediately.

        Three-byte pixels use ``0xRRGGBB`` and four-byte pixels use
        ``0xWWRRGGBB``.

        :param int i: LED index, starting from 0.
        :param int c: Packed color value.

        MicroPython Code Block:

            .. code-block:: python

                strip.set_color(0, 0x00FF00)
        """
        offset = i * self.bpp
        v = None
        if self.bpp == 3:
            v = self.color_to_rgb(c)
        elif self.bpp == 4:
            v = self.color_to_wrgb(c)
        for i in range(self.bpp):
            self.buf[offset + self.ORDER[i]] = v[i]
        self.write()

    def fill_color(self, c: int) -> None:
        """Set all LEDs to one color and write the strip immediately.

        :param int c: Packed color value.

        MicroPython Code Block:

            .. code-block:: python

                strip.fill_color(0xFF0000)
        """
        v = None
        if self.bpp == 3:
            v = self.color_to_rgb(c)
        elif self.bpp == 4:
            v = self.color_to_wrgb(c)
        self.fill(v)
        self.write()

    def set_brightness(self, br: int) -> None:
        """Set the brightness as a percentage from 0 to 100.

        This rescales the current buffer and updates the LEDs. After
        setting the brightness to zero, set a positive brightness and
        send the colors again to restore them.

        :param int br: Brightness percentage.

        MicroPython Code Block:

            .. code-block:: python

                strip.set_brightness(50)
        """
        if hasattr(self, "br") and self.br > 0:
            for i in range(len(self.buf)):
                self.buf[i] = min(255, int(self.buf[i] / self.br))

        b = self.buf
        self.br = br / 100.0
        for i in range(len(self.buf)):
            self.buf[i] = int(b[i] * self.br)
        self.write()
