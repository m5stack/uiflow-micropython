LCD Plus Unit
=============

.. sku: U242

.. include:: ../refs/unit.lcd_plus.ref

Unit LCD Plus (U242) is a 135 × 240 color LCD with a push-button rotary encoder.
The display and encoder share the same I2C bus.

Support the following products:

    |LCDPlusUnit|

UiFlow2 Example
---------------

Read the Encoder and Button
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Open the |cores3_lcd_plus_example.m5f2| project in UiFlow2.

Connect Unit LCD Plus to **Port A** on **CoreS3** (SCL on GPIO1, SDA on GPIO2).
The example uses I2C at 400 kHz with the default address ``0x3E``.

Turn the knob to change the encoder position and watch the delta and event type.

UiFlow2 Code Block:

    |cores3_lcd_plus_example.png|

Example output:

    The Unit displays the encoder position (``pos``), the event delta (``delta``)
    and the event type (``type``).

MicroPython Example
-------------------

Read the Encoder and Button
^^^^^^^^^^^^^^^^^^^^^^^^^^^

This example uses ``Widgets.Label`` to display the encoder position, event delta
and event type on Unit LCD Plus.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/unit/lcd_plus/cores3_lcd_plus_example.py
        :language: python
        :linenos:

Example output:

    The Unit displays the encoder position (``pos``), the event delta
    (``delta``) and the event type (``type``).

API
---

LCDPlusUnit
^^^^^^^^^^^

.. autoclass:: unit.lcd_plus.LCDPlusUnit
    :members: display, get_encoder_position, set_encoder_position, read_event, read_encoder_state, peek_event, acknowledge_event, get_long_press_ms, set_long_press_ms, EVENT_ROTATE, EVENT_PRESS, EVENT_RELEASE, EVENT_SINGLE_CLICK, EVENT_DOUBLE_CLICK, EVENT_LONG_PRESS
    :member-order: bysource
