*************
Unit LCD Plus
*************

.. sku: U242

.. include:: ../refs/unit.lcd_plus.ref

Unit LCD Plus (U242) is a 135 × 240 color display with a rotary encoder and a
push button. The driver uses hardware I2C with the default 7-bit address ``0x3E``
and supports internal firmware 1.2. Each encoder detent changes the reported
position by two counts.

Support the following products:

    |LCDPlusUnit|

Call ``M5.begin()`` before creating ``LCDPlusUnit``. Initialization resets the Unit,
takes control of its screen and restores the startup encoder position, queue
and long-press threshold. Complete a draw operation before reading or
acknowledging an event on the same bus.

MicroPython Example
===================

Show encoder position and button gestures
-----------------------------------------

Connect Unit LCD Plus to CoreS3 PORT.A (SCL GPIO1, SDA GPIO2). The example uses
100 kHz I2C and shows the encoder position and the last single-click,
double-click or long-press gesture on the Unit LCD Plus display.

.. literalinclude:: ../../../examples/unit/lcd_plus/cores3_lcd_plus_encoder.py
    :language: python
    :linenos:

API
===

.. autoclass:: unit.lcd_plus.LCDPlusUnit
    :members:
