Unit C6L
========

Monochrome Text
---------------

Unit C6L has a 64 × 48 monochrome OLED. On this board, ``M5.begin()`` sets the
display font to ``DejaVu9``. When you omit ``font``, ``Widgets.Label`` and
``Widgets.Title`` use the same bitmap font as ``Widgets.FONTS.Montserrat12``,
which is an alias for ``DejaVu9`` on Unit C6L.

For sharp text, use black and white with an integer scale factor. Gray text and
antialiased fonts can produce a dotted pattern on this display.

.. code-block:: python

    import M5
    from M5 import Widgets

    M5.begin()
    label = Widgets.Label("C6L 123", 0, 0, 1.0, 0xFFFFFF, 0x000000)
