.. _hardware.RGB:

***
RGB
***

The firmware provides drivers for board-mounted RGB LEDs and for external
WS2812 and SK6812 strips.

The table lists the drivers that ``RGB()`` selects for built-in LEDs.

.. table::
    :widths: auto
    :align: center

    +--------------------+------------------+
    | Controller         | Built-in RGB     |
    +====================+==================+
    | Atom               | SK6812, 1 LED    |
    +--------------------+------------------+
    | AtomU              | SK6812, 1 LED    |
    +--------------------+------------------+
    | Atom Echo          | SK6812, 1 LED    |
    +--------------------+------------------+
    | StampPico          | SK6812, 1 LED    |
    +--------------------+------------------+
    | Atom Matrix        | SK6812, 25 LEDs  |
    +--------------------+------------------+
    | AtomS3 Lite        | WS2812, 1 LED    |
    +--------------------+------------------+
    | AtomS3U            | WS2812, 1 LED    |
    +--------------------+------------------+
    | StampS3            | WS2812, 1 LED    |
    +--------------------+------------------+
    | StamPLC            | WS2812, 1 LED    |
    +--------------------+------------------+
    | Capsule            | WS2812, 1 LED    |
    +--------------------+------------------+
    | Cardputer ADV      | WS2812, 1 LED    |
    +--------------------+------------------+
    | Station            | WS2812, 7 LEDs   |
    +--------------------+------------------+
    | NanoC6             | WS2812, 1 LED    |
    +--------------------+------------------+
    | Unit C6L           | WS2812, 1 LED    |
    +--------------------+------------------+
    | DualKey            | WS2812, 2 LEDs   |
    +--------------------+------------------+
    | PowerHub           | M5Unified LED    |
    +--------------------+------------------+
    | StampS3Bat         | M5Unified LED    |
    +--------------------+------------------+
    | PaperColor         | M5Unified LED    |
    +--------------------+------------------+
    | PaperMono          | M5Unified LED    |
    +--------------------+------------------+

For boards marked ``M5Unified LED``, check ``M5.Led.getCount()`` after
``M5.begin()``. On ChainCaptain, ``RGB()`` can return a driver object even
when M5Unified reports zero LEDs.

For an external strip, choose an unused GPIO that supports output. See
:doc:`../quick-reference/board-pins` for the default Port A pins.


UiFlow2 Example
===============

See the :doc:`../controllers/dualkey` page for an example that controls
built-in RGB LEDs. For an external RGB Unit project, see
:doc:`../unit/rgb`.


MicroPython Example
===================

Board-mounted RGB LED
---------------------

Call ``M5.begin()``, then call ``RGB()`` to get the built-in LED driver.
If the board has no matching driver, this first call returns ``None``.

If you also use an external strip, keep the built-in driver in a variable
before configuring the strip. Once you pass an external configuration to
``RGB()``, later calls without arguments reuse that configuration.

MicroPython Code Block:

    .. code-block:: python

        import M5
        from hardware import RGB

        M5.begin()
        rgb = RGB()
        if rgb is not None:
            rgb.set_brightness(40)
            rgb.fill_color(0xFF0000)
            rgb.set_color(0, 0x00FF00)

M5Unified LED
-------------

The ``M5Unified LED`` driver uses ``M5.Led``. Its ``set_brightness()``
method takes a percentage from 0 to 100. The direct
``M5.Led.setBrightness()`` API takes a value from 0 to 255.

MicroPython Code Block:

    .. code-block:: python

        import M5

        M5.begin()
        if M5.Led.getCount() > 0:
            M5.Led.setBrightness(128)
            M5.Led.setAllColor(0xFF0000)
            M5.Led.setColor(0, 0x00FF00)
            M5.Led.display()

External WS2812 and SK6812 strips
---------------------------------

For an external strip, provide all three keyword arguments ``io``,
``n``, and ``type``. This example connects a WS2812 strip to GPIO2 on
CoreS3. Do not use Port A for I2C while this pin drives the strip.

MicroPython Code Block:

    .. code-block:: python

        import M5
        from hardware import RGB

        M5.begin()
        strip = RGB(io=2, n=30, type="ws2812")  # CoreS3 Port A SDA
        strip.set_brightness(50)
        strip.fill_color(0xFF0000)
        strip.set_color(0, 0x00FF00)

Use ``type="sk6812"`` for a three-byte SK6812 strip.

MicroPython Code Block:

    .. code-block:: python

        import M5
        from hardware import RGB

        M5.begin()
        strip = RGB(io=2, n=30, type="sk6812")  # CoreS3 Port A SDA

SK6812 RGBW strip
-----------------

A four-byte SK6812 RGBW strip requires ``bpp=4``. Create the driver
directly from ``driver.neopixel.sk6812``.

MicroPython Code Block:

    .. code-block:: python

        import M5
        from driver.neopixel.sk6812 import SK6812

        M5.begin()
        strip = SK6812(io=2, n=30, bpp=4)  # CoreS3 Port A SDA
        strip.set_brightness(40)
        strip.fill_color(0x00FF0000)       # red, white channel off
        strip.set_color(0, 0x80FFFFFF)     # white channel 0x80, RGB white


API
===

Constructors
------------

.. class:: RGB(**kwargs)

    Create a driver for the built-in RGB LED or an external strip.

    Before you configure an external strip, ``RGB()`` selects the built-in
    driver or returns ``None``. After you provide ``io``, ``n``, and ``type``,
    each no-argument call creates another driver for that strip.
    You can also create a ``WS2812`` or ``SK6812`` instance directly to
    leave the configuration of ``RGB()`` unchanged.

    :param int io: Data GPIO for an external strip.
    :param int n: Number of LEDs in the strip. Use a positive integer.
    :param str type: Use ``"ws2812"`` or ``"sk6812"`` for three-byte RGB
        strips. A string containing ``"sk6812"`` selects SK6812 regardless
        of case. Other strings select WS2812.

    MicroPython Code Block:

        .. code-block:: python

            import M5
            from hardware import RGB

            M5.begin()
            builtin = RGB()
            strip = RGB(io=2, n=30, type="ws2812")

Methods
-------

``WS2812`` and ``SK6812`` inherit the common strip methods from
``driver.neopixel.NeoPixel``. Only ``SK6812`` provides ``set_screen()``.
The M5Unified LED driver supports ``set_brightness()``, ``set_color()``,
and ``fill_color()``.

.. method:: RGB.set_brightness(br: int) -> None

    Set the brightness as a percentage from 0 to 100.

    :param int br: Brightness percentage.

    MicroPython Code Block:

        .. code-block:: python

            strip.set_brightness(50)

.. method:: RGB.set_color(i: int, c: int) -> None

    Set one LED and write it to the strip immediately. Three-byte pixels use
    ``0xRRGGBB`` and four-byte pixels use ``0xWWRRGGBB``.

    :param int i: LED index, starting from 0.
    :param int c: Packed color value.

    MicroPython Code Block:

        .. code-block:: python

            strip.set_color(0, 0x00FF00)

.. method:: RGB.fill_color(c: int) -> None

    Set all LEDs to one color and write the strip immediately.

    :param int c: Packed color value.

    MicroPython Code Block:

        .. code-block:: python

            strip.fill_color(0xFF0000)

.. method:: RGB.set_screen(color_list: list) -> None

    On SK6812, set colors starting at LED 0 and write them immediately.
    Provide at most one color per LED. A shorter list leaves the remaining
    LEDs unchanged.

    :param list color_list: Colors in ``0xRRGGBB`` or ``0xWWRRGGBB`` format.

    MicroPython Code Block:

        .. code-block:: python

            import M5
            from driver.neopixel.sk6812 import SK6812

            M5.begin()
            strip = SK6812(io=2, n=3)
            strip.set_screen([0xFF0000, 0x00FF00, 0x0000FF])

.. method:: RGB.fill(v: tuple) -> None

    Write one color tuple to the whole buffer. The tuple uses
    ``(red, green, blue)`` or ``(red, green, blue, white)`` order. Call
    ``write()`` afterwards to update the strip.

    :param tuple v: Color tuple.

    MicroPython Code Block:

        .. code-block:: python

            strip.fill((255, 0, 0))
            strip.write()

.. method:: RGB.write() -> None

    Send the current buffer to the strip.

    MicroPython Code Block:

        .. code-block:: python

            strip.write()

The ``WS2812`` and ``SK6812`` drivers also support ``len(strip)``,
``strip[index]``, and ``strip[index] = value``. Both ``fill()`` and
indexed assignment store the raw channel values without applying the
brightness setting. Send the buffer to the LEDs with ``write()``.
