RGB Unit
========

.. include:: ../refs/unit.rgb.ref

Each RGB Unit contains three individually addressable SK6812 RGB LEDs.
You can connect multiple Units in series and control them as one strip.

See :doc:`../quick-reference/board-capabilities` for firmware support and
:doc:`../quick-reference/board-pins` for the default Port A pins.

The following products are supported:

    |RGB|


UiFlow2 Example
---------------

The UiFlow2 project selects M5Stack Basic and Port B ``(36, 26)``.
Check that your base exposes this port. GPIO26 carries the LED data.

    |example.png|

.. only:: builder_html

    |rgb_core_example.m5f2|


MicroPython Example
-------------------

The following example uses Port A on CoreS3. Connect one RGB Unit and
pass ``(1, 2)`` for the port and ``3`` for the LED count. GPIO2 carries
the LED data. Keep it free of I2C traffic while driving the Unit.

.. code-block:: python

    import M5
    from unit import RGBUnit

    M5.begin()
    strip = RGBUnit((1, 2), 3)
    strip.set_brightness(80)
    strip.fill_color(0xFF0000)
    strip.set_color(0, 0x33FF33)


API
---

class RGBUnit
^^^^^^^^^^^^^

.. autoclass:: unit.rgb.RGBUnit
    :members:
    :inherited-members:
    :member-order: bysource

    Use ``0xRRGGBB`` or ``(r, g, b)`` for this three-byte RGB Unit.
    The inherited ``color_to_wrgb()`` method only converts a value.
    The Unit has no separate white channel. See :doc:`../hardware/rgb` for
    external strip examples and color formats.

UiFlow2 blocks
^^^^^^^^^^^^^^

.. list-table::
    :header-rows: 1
    :widths: 40 60

    * - RGBUnit method
      - UiFlow2 block
    * - :meth:`~unit.rgb.RGBUnit.set_brightness`
      - |set_brightness.png|
    * - :meth:`~unit.rgb.RGBUnit.fill_color`
      - |fill_color.png|
    * - :meth:`~unit.rgb.RGBUnit.set_color`
      - |set_color.png|
