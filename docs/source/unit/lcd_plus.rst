LCD Plus Unit
=============

.. sku: U242

.. include:: ../refs/unit.lcd_plus.ref

Unit LCD Plus (U242) is a 135 × 240 color LCD with a push-button rotary encoder.
The display and encoder share the same I2C bus. This driver supports Unit firmware 1.2.

Support the following products:

    |LCDPlusUnit|

UiFlow2 Example
---------------

Read the Encoder and Button
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Open the |cores3_lcd_plus_encoder.m5f2| project in UiFlow2.

Connect Unit LCD Plus to **Port A** on **CoreS3** (SCL on GPIO1, SDA on GPIO2).
The example uses I2C at 100 kHz with the default address ``0x3E``.

Turn the knob to change the count. Click once to reset it to zero, or double-click
to switch the long-press time between 500 and 1000 ms.

UiFlow2 Code Block:

    |cores3_lcd_plus_encoder.png|

Example output:

    The Unit displays the count (``Position``), the last button action (``Action``)
    and the long-press time (``Hold``). Hold the knob down for the time shown
    to see ``Long press``.

MicroPython Example
-------------------

Read the Encoder and Button
^^^^^^^^^^^^^^^^^^^^^^^^^^^

This example uses ``Widgets.Label`` to display the encoder position and button
events on Unit LCD Plus. Only the labels whose text changes are refreshed.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/unit/lcd_plus/cores3_lcd_plus_encoder.py
        :language: python
        :linenos:

Example output:

    Each turn of one detent increases or decreases ``Position`` by two.
    A single click sets ``Position`` to zero and displays ``Single click`` under ``Action``.

**API**
-------

LCDPlusUnit
^^^^^^^^^^^

.. autoclass:: unit.lcd_plus.LCDPlusUnit
    :members: display, get_encoder_position, set_encoder_position, read_event, get_long_press_ms, set_long_press_ms, EVENT_ROTATE, EVENT_PRESS, EVENT_RELEASE, EVENT_SINGLE_CLICK, EVENT_DOUBLE_CLICK, EVENT_LONG_PRESS
    :member-order: bysource
