*************
Unit LCD Plus
*************

.. sku: U242

.. include:: ../refs/unit.lcd_plus.ref

Unit LCD Plus (U242) combines a 135 × 240 color screen with a rotary knob and
push button. This driver supports Unit firmware 1.2.

|LCDPlusUnit|

Initialization and display
==========================

On CoreS3 or StackChan, connect the Unit to PORT.A and use hardware I²C bus 0
with SCL on GPIO1 and SDA on GPIO2. This example uses 100 kHz and the default
address ``0x3E``.

Follow the :doc:`Unit LCD <lcd>` drawing example. Create ``LCDPlusUnit`` and
use ``lcd_0.display`` as the Widgets target.

.. code-block:: python

    import M5
    from M5 import Widgets
    from hardware import I2C, Pin
    from unit import LCDPlusUnit

    M5.begin()
    i2c0 = I2C(0, scl=Pin(1), sda=Pin(2), freq=100000)
    lcd_0 = LCDPlusUnit(i2c0, address=0x3E)
    Widgets.fillScreen(0x222222, lcd_0.display)
    label0 = Widgets.Label(
        "LCD", 48, 109, 1.0, 0xFFFFFF, 0x222222,
        Widgets.FONTS.DejaVu18, parent=lcd_0.display
    )

Read the knob and handle a click
================================

Read the current count with ``get_encoder_position()``. Each detent moves it
by two counts. Use ``set_encoder_position(0)`` to zero it. Setting the
position also clears any input events still waiting to be read.

Call ``read_event()`` to read and remove the next input event. It returns
``None`` when no event is waiting. Use the event's ``type`` to identify a turn,
press, release, single click, double click or long press. A single click is
reported after the double-click window closes.

.. code-block:: python

    event = lcd_0.read_event()
    if event is not None and event["type"] == LCDPlusUnit.EVENT_SINGLE_CLICK:
        lcd_0.set_encoder_position(0)

Adjust how long a press takes
=============================

For a hold of one second, call ``set_long_press_ms(1000)``. Use
``get_long_press_ms()`` to check the setting. The range is 500 to 5000 ms.
A new setting applies on the next press, and the Unit returns to 500 ms
after a reset.

Complete MicroPython example
============================

The example draws each Widgets.Label on a small canvas and sends only the
label's rectangle when its text changes. A single click zeros the count.
A double click switches the hold time between 500 and 1000 ms. Turn the knob
to update the count label.

.. literalinclude:: ../../../examples/unit/lcd_plus/cores3_lcd_plus_encoder.py
    :language: python

API reference
=============

.. autoclass:: unit.lcd_plus.LCDPlusUnit
    :members: display, get_encoder_position, set_encoder_position, read_event, get_long_press_ms, set_long_press_ms, EVENT_ROTATE, EVENT_PRESS, EVENT_RELEASE, EVENT_SINGLE_CLICK, EVENT_DOUBLE_CLICK, EVENT_LONG_PRESS
    :member-order: bysource
