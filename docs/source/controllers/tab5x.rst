#####
Tab5X
#####

.. py:currentmodule:: controllers.tab5x

.. include:: ../refs/controllers.tab5x.ref

Support the following products:

    |Tab5X|

Supported Components
--------------------

Tab5X supports the following components:

* `M5UI <../m5ui/index.html>`_: The ``m5ui`` LVGL component library, including ``m5ui.M5Keyboard``.
* `Module <../module/index.html>`_: The ``module`` package for M-BUS expansion modules.
* `Unit <../unit/index.html>`_: The ``unit`` package for Unit drivers.
* `USB <../advanced/usb/device/index.html>`_: The ``usb.device`` package, including HID, mouse, and keyboard support.
* `OpenMV <../advanced/camera.html#tab5-camera>`_ provides ``camera`` for image capture, `image <../advanced/image.html>`_ for drawing and QR code scanning, and `jpg <../advanced/jpg.html>`_ for JPEG encoding and decoding.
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
* `Camera <../advanced/camera.html#tab5-camera>`_: Live preview, JPEG photo capture and QR code scanning.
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

.. note::
   Use the firmware for your controller. Tab5 and Tab5X require different firmware images.

.. _tab5x-camera-projects:

UiFlow2 Example
---------------

Camera Preview on the LCD
^^^^^^^^^^^^^^^^^^^^^^^^^

Open the |tab5x_camera_preview.m5f2| project in UiFlow2.

This example displays a full-screen HD (1280 × 720) preview from the camera in landscape mode.

UiFlow2 Code Block:

    |tab5x_01_camera_preview.png|

Example output:

    None

QR Code Scanning
^^^^^^^^^^^^^^^^

Open the |tab5x_qrcode_detect.m5f2| project in UiFlow2.

Point the camera at a QR code. The preview connects the four corners with green lines. The decoded text appears on the screen and in the serial terminal.

Choose **frame size** in the **Init camera with** block. This example uses QVGA (320 × 240) by default. Switching to VGA (640 × 480) slows down scanning.

UiFlow2 Code Block:

    |tab5x_02_qrcode_detect.png|

Example output:

    ``M5Stack``

Taking and Saving Photos
^^^^^^^^^^^^^^^^^^^^^^^^

Open the |tab5x_take_photo.m5f2| project in UiFlow2.

Tap anywhere on the preview to save one HD (1280 × 720) JPEG photo in ``/flash/res/img``. File names start at ``photo_1.jpg`` and skip numbers already in use.

UiFlow2 Code Block:

    |tab5x_03_take_photo.png|

Example output:

    ``res/img/photo_1.jpg``

Camera Preview and Capture with M5UI
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Open the |tab5x_camera_preview_m5ui.m5f2| project in UiFlow2.

The M5UI canvas shows a live QVGA (320 × 240) preview. Tap **Take photo** to save one 320 × 240 JPEG in ``/flash/res/img``. The preview continues while the label shows the numbered file path or a save error.

UiFlow2 Code Block:

    |tab5x_04_camera_preview_m5ui.png|

Example output:

    ``Saved /flash/res/img/photo_1.jpg``

Power Management
^^^^^^^^^^^^^^^^

Open the |tab5x_power_example.m5f2| project in UiFlow2.

This example controls the PORT.A output, USB Type-A output, and battery charging.
It also displays the battery level, voltage, current, and charging state.

UiFlow2 Code Block:

    |tab5x_power_example.png|

Example output:

    None

Audio Recording and Playback
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Open the |tab5x_audio_example.m5f2| project in UiFlow2.

This example records up to 10 seconds of 16 kHz, 16-bit mono PCM audio and plays
the recording back. The controls update as recording and playback state changes.

UiFlow2 Code Block:

    |tab5x_audio_example.png|

Example output:

    None

IMU Sensor
^^^^^^^^^^

Open the |tab5x_imu_example.m5f2| project in UiFlow2.

This example displays the three-axis accelerometer data in ``g`` and the
three-axis gyroscope data in ``dps``.

UiFlow2 Code Block:

    |tab5x_imu_example.png|

Example output:

    None

RTC
^^^

Open the |tab5x_rtc_example.m5f2| project in UiFlow2.

This example displays the date and time from the hardware RTC. The hour, minute,
and second controls update the RTC immediately.

UiFlow2 Code Block:

    |tab5x_rtc_example.png|

Example output:

    None

MicroPython Example
-------------------

.. _tab5x-camera-lcd:

Camera Preview on the LCD
^^^^^^^^^^^^^^^^^^^^^^^^^

This example displays a full-screen HD (1280 × 720) preview from the camera in landscape mode.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5/tab5_camera_preview.py
        :language: python
        :linenos:

Example output:

    None

.. _tab5x-camera-qr:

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

.. _tab5x-camera-photo:

Taking and Saving Photos
^^^^^^^^^^^^^^^^^^^^^^^^

Tap anywhere on the preview to save one HD (1280 × 720) JPEG photo in ``/flash/res/img``. File names start at ``photo_1.jpg`` and skip numbers already in use.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5/tab5_take_photo.py
        :language: python
        :linenos:

Example output:

    ``res/img/photo_1.jpg``

.. _tab5x-m5ui-camera:

Camera Preview and Capture with M5UI
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The M5UI canvas shows a live QVGA (320 × 240) preview. Tap **Take photo** to save one 320 × 240 JPEG in ``/flash/res/img``. The preview continues while the label shows the numbered file path or a save error.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5/tab5_camera_preview_m5ui.py
        :language: python
        :linenos:

Example output:

    ``Saved /flash/res/img/photo_1.jpg``

Power Management
^^^^^^^^^^^^^^^^

This example controls PORT.A, USB Type-A, and battery charging while displaying
battery level, voltage, current, and charging state.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5x/tab5x_power_example.py
        :language: python
        :linenos:

Example output:

    None

Audio Recording and Playback
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This example records up to 10 seconds of PCM audio and plays the recorded buffer.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5x/tab5x_audio_example.py
        :language: python
        :linenos:

Example output:

    None

IMU Sensor
^^^^^^^^^^

This example reads and displays the three accelerometer and three gyroscope axes.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5x/tab5x_imu_example.py
        :language: python
        :linenos:

Example output:

    None

RTC
^^^

This example displays and updates the hardware RTC date and time.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/tab5x/tab5x_rtc_example.py
        :language: python
        :linenos:

Example output:

    None
