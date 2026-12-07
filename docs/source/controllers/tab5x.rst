#####
Tab5X
#####

.. include:: ../refs/controllers.tab5x.ref

Support the following products:

    |Tab5X|

Supported Components
--------------------

Tab5X inherits the Tab5 manifest and includes these user-facing packages:

* `M5UI <../m5ui/index.html>`_: The ``m5ui`` LVGL component library, including ``m5ui.M5Keyboard``.
* `Module <../module/index.html>`_: The ``module`` package for M-BUS expansion modules.
* `Unit <../unit/index.html>`_: The ``unit`` package for Unit drivers.
* `USB <../advanced/usb/device/index.html>`_: The ``usb.device`` package, including HID, mouse, and keyboard support.
* `Chain <../chain/index.html>`_: The ``chain`` package for Chain devices.
* `Tab5 <../tab5/index.html>`_: The ``tab5`` package for Tab5 and Tab5X keyboard support.

Supported Display Fonts
-----------------------

The Tab5X firmware includes the following Montserrat fonts for LVGL and M5UI:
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

Tab5X shares the following peripherals with Tab5 and adds a separate power
output for the bottom Hat.

* Display, touch, IMU, RTC, speaker, microphone, microSD, PWR485, Grove, and
  M-BUS with the Port C UART pair (GPIO6 TX, GPIO7 RX).
* `Power <../system/power.html>`_ controls charging, the shared 5 V supply for
  PORT.A and M-BUS, and USB Type-A power. The INA226 monitors battery voltage
  and current.
* Wi-Fi 6 (2.4 GHz) and Bluetooth LE through the onboard ESP32-C6
  co-processor. Use the standard ``network.WLAN`` and ``bluetooth`` modules.
* `USB Host <../hardware/usbhost.html>`_: the USB Type-A port supports HID
  input.

After ``M5.begin()``, call ``M5.Power.setExtOutput(True, M5.Power.PORT.EXT)``
to power the bottom Hat. Pass ``False`` with the same mask to turn it off. The
default mask ``0xFF`` leaves this output unchanged.

See :doc:`Tab5 <tab5>` for battery measurements, charging controls and the
Module LLM UART wiring example.

UiFlow2 Example
---------------

Power Management
^^^^^^^^^^^^^^^^

Open the |tab5x_power_example.m5f2| project in UiFlow2.

This example controls the PORT.A output, USB Type-A output, and battery charging.
It also displays the battery level, voltage, current, and charging state.

UiFlow2 Code Block:

    |tab5x_power_example.png|

Audio Recording and Playback
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Open the |tab5x_audio_example.m5f2| project in UiFlow2.

This example records up to 10 seconds of 16 kHz, 16-bit mono PCM audio and plays
the recording back. The controls update as recording and playback state changes.

UiFlow2 Code Block:

    |tab5x_audio_example.png|

IMU Sensor
^^^^^^^^^^

Open the |tab5x_imu_example.m5f2| project in UiFlow2.

This example displays the three-axis accelerometer data in ``g`` and the
three-axis gyroscope data in ``dps``.

UiFlow2 Code Block:

    |tab5x_imu_example.png|

RTC
^^^

Open the |tab5x_rtc_example.m5f2| project in UiFlow2.

This example displays the date and time from the hardware RTC. The hour, minute,
and second controls update the RTC immediately.

UiFlow2 Code Block:

    |tab5x_rtc_example.png|

MicroPython Example
-------------------

Power Management
^^^^^^^^^^^^^^^^

This example controls PORT.A, USB Type-A, and battery charging while displaying
battery level, voltage, current, and charging state.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5x/tab5x_power_example.py
        :language: python
        :linenos:

Audio Recording and Playback
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This example records up to 10 seconds of PCM audio and plays the recorded buffer.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5x/tab5x_audio_example.py
        :language: python
        :linenos:

IMU Sensor
^^^^^^^^^^

This example reads and displays the three accelerometer and three gyroscope axes.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5x/tab5x_imu_example.py
        :language: python
        :linenos:

RTC
^^^

This example displays and updates the hardware RTC date and time.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5x/tab5x_rtc_example.py
        :language: python
        :linenos:
