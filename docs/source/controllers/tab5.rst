####
Tab5
####

.. py:currentmodule:: controllers.tab5

.. include:: ../refs/controllers.tab5.ref

Support the following products:

    |Tab5|

Supported Components
--------------------

Tab5 supports the following components:

* `M5UI <../m5ui/index.html>`_: The ``m5ui`` LVGL component library, including ``m5ui.M5Keyboard``.
* `Module <../module/index.html>`_: The ``module`` package for M-BUS expansion modules.
* `Unit <../unit/index.html>`_: The ``unit`` package for Unit drivers.
* `USB <../advanced/usb/device/index.html>`_: The ``usb.device`` package, including HID, mouse, and keyboard support.
* `OpenMV <../advanced/camera.html#tab5-camera>`_ provides ``camera`` for image capture, `image <../advanced/image.html>`_ for drawing and QR code scanning, and `jpg <../advanced/jpg.html>`_ for JPEG encoding and decoding.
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

Tab5 supports the following features and peripherals:

* `Display <../hardware/display.html>`_: 5-inch, 1280 × 720 MIPI-DSI display.
* `Touch <../hardware/touch.html>`_: Capacitive touch input.
* `Camera <../advanced/camera.html#tab5-camera>`_: Live preview, JPEG photo capture and QR code scanning.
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

.. note::
   Use the firmware for your controller. Tab5 and Tab5X require different firmware images.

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

.. _tab5-camera-projects:

UiFlow2 Example
---------------

Camera Preview on the LCD
^^^^^^^^^^^^^^^^^^^^^^^^^

Open the |tab5_camera_preview.m5f2| project in UiFlow2.

This example displays a full-screen HD (1280 × 720) preview from the camera in landscape mode.

UiFlow2 Code Block:

    |tab5_01_camera_preview.png|

Example output:

    None

QR Code Scanning
^^^^^^^^^^^^^^^^

Open the |tab5_qrcode_detect.m5f2| project in UiFlow2.

Point the camera at a QR code. The preview connects the four corners with green lines. The decoded text appears on the screen and in the serial terminal.

Choose **frame size** in the **Init camera with** block. This example uses QVGA (320 × 240) by default. Switching to VGA (640 × 480) slows down scanning.

UiFlow2 Code Block:

    |tab5_02_qrcode_detect.png|

Example output:

    ``M5Stack``

Taking and Saving Photos
^^^^^^^^^^^^^^^^^^^^^^^^

Open the |tab5_take_photo.m5f2| project in UiFlow2.

Tap anywhere on the preview to save one HD (1280 × 720) JPEG photo in ``/flash/res/img``. File names start at ``photo_1.jpg`` and skip numbers already in use.

UiFlow2 Code Block:

    |tab5_03_take_photo.png|

Example output:

    ``res/img/photo_1.jpg``

Camera Preview and Capture with M5UI
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Open the |tab5_camera_preview_m5ui.m5f2| project in UiFlow2.

The M5UI canvas shows a live QVGA (320 × 240) preview. Tap **Take photo** to save one 320 × 240 JPEG in ``/flash/res/img``. The preview continues while the label shows the numbered file path or a save error.

UiFlow2 Code Block:

    |tab5_04_camera_preview_m5ui.png|

Example output:

    ``Saved /flash/res/img/photo_1.jpg``

MicroPython Example
-------------------

.. _tab5-camera-lcd:

Camera Preview on the LCD
^^^^^^^^^^^^^^^^^^^^^^^^^

This example displays a full-screen HD (1280 × 720) preview from the camera in landscape mode.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5/tab5_camera_preview.py
        :language: python
        :linenos:

Example output:

    None

.. _tab5-camera-qr-vga:
.. _tab5-camera-qr:

QR Code Scanning
^^^^^^^^^^^^^^^^

Point the camera at a QR code. The preview connects the four corners with green lines. The decoded text appears on the screen and in the serial terminal.

This example sets ``framesize`` to ``camera.FRAME_QVGA`` (320 × 240) in ``camera.init()``. Changing it to ``camera.FRAME_VGA`` (640 × 480) slows down scanning.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5/tab5_qrcode_detect.py
        :language: python
        :linenos:

Example output:

    ``M5Stack``

.. _tab5-camera-photo:

Taking and Saving Photos
^^^^^^^^^^^^^^^^^^^^^^^^

Tap anywhere on the preview to save one HD (1280 × 720) JPEG photo in ``/flash/res/img``. File names start at ``photo_1.jpg`` and skip numbers already in use.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5/tab5_take_photo.py
        :language: python
        :linenos:

Example output:

    ``res/img/photo_1.jpg``

.. _tab5-m5ui-camera:

Camera Preview and Capture with M5UI
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The M5UI canvas shows a live QVGA (320 × 240) preview. Tap **Take photo** to save one 320 × 240 JPEG in ``/flash/res/img``. The preview continues while the label shows the numbered file path or a save error.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5/tab5_camera_preview_m5ui.py
        :language: python
        :linenos:

Example output:

    ``Saved /flash/res/img/photo_1.jpg``
