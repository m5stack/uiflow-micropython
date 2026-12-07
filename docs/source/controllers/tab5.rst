####
Tab5
####

.. include:: ../refs/controllers.tab5.ref

Support the following products:

    |Tab5|

Supported Components
--------------------

Tab5 includes these user-facing packages:

* `M5UI <../m5ui/index.html>`_: The ``m5ui`` LVGL component library, including ``m5ui.M5Keyboard``.
* `Module <../module/index.html>`_: The ``module`` package for M-BUS expansion modules.
* `Unit <../unit/index.html>`_: The ``unit`` package for Unit drivers.
* `USB <../advanced/usb/device/index.html>`_: The ``usb.device`` package, including HID, mouse, and keyboard support.
* `Chain <../chain/index.html>`_: The ``chain`` package for Chain devices.
* `Tab5 <../tab5/index.html>`_: The ``tab5`` package for Tab5 keyboard support.

Supported Display Fonts
-----------------------

The Tab5 firmware includes the following Montserrat fonts for LVGL and M5UI:
``lv.font_montserrat_12``, ``lv.font_montserrat_14``, ``lv.font_montserrat_16``,
``lv.font_montserrat_18``, ``lv.font_montserrat_20``, ``lv.font_montserrat_22``,
``lv.font_montserrat_24``, ``lv.font_montserrat_30``, ``lv.font_montserrat_36``,
``lv.font_montserrat_40``, ``lv.font_montserrat_44``, and
``lv.font_montserrat_48``.

For ``M5.Lcd.FONTS``, the firmware also provides ``AlibabaPuHuiTiCN24``,
``AlibabaSansJA24``, and ``AlibabaSansKR24`` for Chinese, Japanese, and Korean
text respectively.

Board Features
--------------

Tab5 supports the following built-in functions and board peripherals:

* `Display <../hardware/display.html>`_: 5-inch, 1280 x 720 MIPI-DSI touchscreen display.
* `Touch <../hardware/touch.html>`_: Capacitive touch input.
* `IMU <../hardware/imu.html>`_: BMI270 accelerometer and gyroscope readings.
* `Speaker <../hardware/speaker.html>`_ playback and `microphone <../hardware/mic.html>`_ recording.
* RX8130CE real-time clock for date and time keeping.
* `Power <../system/power.html>`_ controls charging, the shared 5 V supply for
  PORT.A and M-BUS, and USB Type-A power. The INA226 monitors battery voltage
  and current.
* microSD card access through ``hardware.SDCard``.
* `PWR485 <../hardware/pwr485.html>`_: RS485 communication.
* Grove and M-BUS expansion interfaces, including the Port C UART pair.
* Wi-Fi 6 (2.4 GHz) and Bluetooth LE through the onboard ESP32-C6 co-processor,
  which is connected to the ESP32-P4 over SDIO. Use the standard
  ``network.WLAN`` and ``bluetooth`` modules.
* `USB Host <../hardware/usbhost.html>`_: the USB Type-A port supports HID
  keyboards and mice.

Battery and Charging
--------------------

``M5.Power.getBatteryVoltage()`` returns the total voltage of the two cells in
series, in millivolts. ``M5.Power.getBatteryLevel()`` divides the pack voltage
by two and estimates the battery level from 0% at 3.30 V per cell to 100% at
4.10 V per cell.

``M5.Power.isCharging()`` returns ``True`` when the measured current into the
battery exceeds 10 mA. ``M5.Power.setChargeCurrent(0)`` selects the 500 mA
setting. To stop charging, call ``M5.Power.setBatteryCharge(False)``. See
:doc:`Power <../system/power>` for both current settings.

Module LLM
----------

The ``module`` package includes ``LlmModule``, which communicates over UART at
115200 baud (8N1) by default. The driver defaults to UART1, TX GPIO17 and RX
GPIO16. It does not select pins based on the host board.

If the Module LLM adapter uses M-BUS pins 15 and 16, use the Port C UART pins
on Tab5 or Tab5X. The host receives on GPIO7 (pin 15) and transmits on GPIO6
(pin 16). If the adapter uses different pins, set ``tx`` and ``rx`` to match
the wiring.

This example enables the shared 5 V supply for PORT.A and M-BUS before opening
UART1.

.. code-block:: python

    import M5

    M5.begin()
    from module import LlmModule

    M5.Power.setExtOutput(True, M5.Power.PORT.A)
    llm = LlmModule(uart_id=1, tx=6, rx=7)

``LlmModule`` supports UART only. See :doc:`Module LLM <../module/llm>` for
the driver API.
