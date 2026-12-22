######
AtomS3
######

.. include:: ../refs/controllers.atoms3.ref

Support the following products:

    |AtomS3|

Supported Components
--------------------

AtomS3 supports the following components:

* `Base <../base/index.html>`_: The ``base`` package for Base devices.
* `Unit <../unit/index.html>`_: The ``unit`` package containing Unit drivers.
* `Chain <../chain/index.html>`_: The ``chain`` package for Chain devices.
* `USB <../advanced/usb/device/index.html>`_: The ``usb.device`` package for HID devices.

Supported Display Fonts
-----------------------

The AtomS3 firmware provides the following Montserrat fonts through
``M5.Lcd.FONTS`` and ``M5.Widgets.FONTS``: ``Montserrat12``, ``Montserrat14``,
``Montserrat16``, ``Montserrat18``, ``Montserrat24``, ``Montserrat40``,
``Montserrat44``, and ``Montserrat48``.

Use ``M5.Lcd`` and ``M5.Widgets`` for graphics and UI. The firmware does not
include M5UI/LVGL.

For ``M5.Lcd.FONTS``, the firmware also provides ``AlibabaPuHuiTiCN24``,
``AlibabaSansJA24``, and ``AlibabaSansKR24`` for Chinese, Japanese, and Korean
text respectively.

Board Features
--------------

AtomS3 supports the following built-in functions and peripherals:

* `Display <../hardware/display.html>`_: 128 x 128 LCD output through ``M5.Lcd``.
* `Button <../hardware/button.html>`_: One onboard button mapped to ``M5.BtnA``.
* `IMU <../hardware/imu.html>`_: Built-in MPU6886 accelerometer and gyroscope
  through ``M5.Imu``.
* `Infrared <../hardware/ir.html>`_: NEC infrared transmitter on GPIO4 with no
  receiver.
* Port A I2C on GPIO1 (SCL) and GPIO2 (SDA).
* Wi-Fi and Bluetooth LE through the onboard ESP32-S3.

UiFlow2 Example
---------------

Quick Start
^^^^^^^^^^^

Open the |atoms3_quick_start_example.m5f2| project in UiFlow2.

This example demonstrates the AtomS3 quick start workflow. It initializes the
built-in display, shows the status label, and toggles the status between ``OFF``
and ``ON`` when ``M5.BtnA`` is clicked.

UiFlow2 Code Block:

    |atoms3_quick_start_example.png|

Example output:

    None

Each click on ``M5.BtnA`` toggles the status between ``OFF`` and ``ON``.

MicroPython Example
-------------------

Quick Start
^^^^^^^^^^^

Call ``M5.begin()`` to initialize the board and its built-in display. Use
``M5.Widgets`` for the interface, and call ``M5.update()`` in the main loop to
detect clicks on ``M5.BtnA``. Each click toggles the status label between
``OFF`` and ``ON``.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/atoms3/atoms3_quick_start_example.py
        :language: python
        :linenos:

Example output:

    None

Each click on ``M5.BtnA`` toggles the status between ``OFF`` and ``ON``.
