###########
AtomS3 Lite
###########

.. include:: ../refs/controllers.atoms3_lite.ref

Support the following products:

    |AtomS3 Lite|

Supported Components
--------------------

AtomS3 Lite supports the following components:

* `Base <../base/index.html>`_: The ``base`` package for Base devices.
* `Unit <../unit/index.html>`_: The ``unit`` package containing Unit drivers.
* `Chain <../chain/index.html>`_: The ``chain`` package for Chain devices.
* `USB <../advanced/usb/device/index.html>`_: The ``usb.device`` package for HID devices.

Board Features
--------------

AtomS3 Lite supports the following built-in functions and peripherals:

* `Button <../hardware/button.html>`_: One onboard button mapped to ``M5.BtnA``.
* `RGB <../hardware/rgb.html>`_: One built-in WS2812 RGB LED, returned by
  ``RGB()`` without arguments.
* `Infrared <../hardware/ir.html>`_: NEC infrared transmitter on GPIO4 with no
  receiver.
* Port A I2C on GPIO1 (SCL) and GPIO2 (SDA).
* Wi-Fi and Bluetooth LE through the onboard ESP32-S3.

UiFlow2 Example
---------------

Quick Start
^^^^^^^^^^^

Open the |atoms3_lite_quick_start_example.m5f2| project in UiFlow2.

This example demonstrates the AtomS3 Lite quick start workflow. It initializes
the built-in RGB LED and toggles it between red and off when ``M5.BtnA`` is
clicked.

UiFlow2 Code Block:

    |atoms3_lite_quick_start_example.png|

Example output:

    None

Each click on ``M5.BtnA`` toggles the built-in RGB LED between red and off.

MicroPython Example
-------------------

Quick Start
^^^^^^^^^^^

Call ``M5.begin()`` to initialize the board, then call ``RGB()`` without
arguments to get the built-in RGB LED driver. Call ``M5.update()`` in the main
loop and toggle the LED between red and off when ``M5.BtnA`` is clicked.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/atoms3_lite/atoms3_lite_quick_start_example.py
        :language: python
        :linenos:

Example output:

    None

Each click on ``M5.BtnA`` toggles the built-in RGB LED between red and off.
