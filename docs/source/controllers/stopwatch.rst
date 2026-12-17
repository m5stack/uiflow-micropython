#########
StopWatch
#########

.. include:: ../refs/controllers.stopwatch.ref

Support the following products:

    |StopWatch|

Supported Components
--------------------

StopWatch supports the following components:

* `M5UI <../m5ui/index.html>`_: The ``m5ui`` LVGL component library.
* `Unit <../unit/index.html>`_: The ``unit`` package containing Unit drivers.
* `Chain <../chain/index.html>`_: The ``chain`` package for Chain devices.

Supported Display Fonts
-----------------------

The StopWatch firmware includes the following Montserrat fonts for LVGL and M5UI:
``lv.font_montserrat_12``, ``lv.font_montserrat_14``, ``lv.font_montserrat_16``,
``lv.font_montserrat_18``, ``lv.font_montserrat_24``, ``lv.font_montserrat_40``,
``lv.font_montserrat_44``, and ``lv.font_montserrat_48``.

For ``M5.Lcd.FONTS``, the firmware also provides ``AlibabaPuHuiTiCN24``,
``AlibabaSansJA24``, and ``AlibabaSansKR24`` for Chinese, Japanese, and Korean
text respectively.

Board Features
--------------

StopWatch supports the following built-in functions and peripherals:

* `Display <../hardware/display.html>`_: 468 x 468 round AMOLED output.
* `Touch <../hardware/touch.html>`_: CST820 or CST9217 capacitive touch input.
* `RTC <../hardware/rtc.html>`_ date and time display and adjustment.
* Button input and round-display output.
* USB, battery, and Grove voltage monitoring with charging and external-output control.
* `Microphone <../hardware/mic.html>`_ and `Speaker <../hardware/speaker.html>`_ through ES8311.
* `IMU <../hardware/imu.html>`_: BMI270 accelerometer and gyroscope (no magnetometer).

Pins and Grove
---------------

.. list-table::
    :header-rows: 1
    :widths: 35 65

    * - Function
      - Pins / ownership
    * - Internal I2C
      - SDA GPIO47, SCL GPIO48; managed by M5Unified for PMIC/IMU/RTC/etc.
    * - Touch interrupt
      - GPIO13; connected to the CST820 or CST9217 touch controller.
    * - Grove J3 pin 1 / 2
      - GND / GROVE_5V (controlled external power).
    * - Grove J3 pin 3 / 4
      - GPIO10 / GPIO11, respectively; wire SDA/SCL or other signals explicitly.
    * - User buttons KEY1 / KEY2
      - GPIO2 / GPIO1; use ``M5.BtnA`` / ``M5.BtnB``.
    * - Native USB
      - D- GPIO19, D+ GPIO20; do not reuse while USB is active.

The table follows the
`official StopWatch schematic/pin map <https://docs.m5stack.com/en/core/StopWatch>`_.
The Grove signals are different from StickS3's GPIO9/GPIO10. Do not
reinitialize the internal system bus or use internal audio/display pins for
external Units. Select bus id and SDA/SCL to match the actual peripheral's
wiring, and enable external output when its power supply requires it.

Display, Touch, and IMU
-----------------------

The StopWatch uses a square 468 x 468 AMOLED panel with a round visible area.
Query the live size with ``M5.Lcd.width()`` and ``M5.Lcd.height()`` instead of
hard-coding it; content near the corners is clipped by the circular mask.
``M5.Lcd`` and M5UI draw to the same panel, so use one of them per program
instead of mixing the two.

Brightness
^^^^^^^^^^

``M5.Display.setBrightness(value)`` sets the AMOLED brightness from 0 (off)
to 255 (maximum); ``M5.Display.getBrightness()`` reads it back. Call it after
``M5.begin()``; ``m5ui.init()`` also calls ``M5.begin()`` internally.

.. code-block:: python

    import M5

    M5.begin()
    M5.Display.setBrightness(128)  # 0-255

Images and JPEG
^^^^^^^^^^^^^^^

JPEG images are supported through both drawing paths:

* **M5UI / LVGL**: ``m5ui.M5Image`` decodes JPG (as well as PNG and BMP) with
  LVGL, whose JPEG decoder is enabled in this firmware. Pass an absolute VFS
  path without the ``S:`` prefix. ``set_scale()`` scales the widget; it does
  not re-encode or resize the file on disk.
* **Graphics-only**: ``M5.Lcd.drawJpg()`` decodes a JPEG path or buffer
  directly, and ``M5.Lcd.drawImage()`` selects the decoder from the file
  extension or the JPEG/PNG/BMP header.

Do not call ``M5.Lcd.drawJpg()`` from a program whose UI is drawn by M5UI:
both write the same panel. Store images under ``/flash/res/img`` or a mounted
``/sd`` card; see `Resource Files and Paths
<../quick-reference/resource-files.html>`_ for path rules.

.. code-block:: python

    import m5ui
    from m5ui import M5Image

    m5ui.init()
    # Do not add the LVGL "S:" prefix; M5Image adds it.
    image = M5Image("/flash/res/img/photo.jpg", x=0, y=0)
    image.set_scale(0.5, 0.5)  # optional; 1.0 = original size

.. code-block:: python

    import M5

    M5.begin()
    M5.Lcd.drawJpg("/flash/res/img/photo.jpg", 0, 0)

Touch
^^^^^

The touch controller is detected at boot. Both variants are exposed through
the same ``M5.Touch`` API, so no board-specific code is required:

.. list-table::
    :header-rows: 1
    :widths: 20 16 34 30

    * - Controller
      - I2C address
      - Driver
      - Maximum touch points
    * - CST820
      - 0x15
      - CST816S-compatible
      - 1
    * - CST9217
      - 0x5A
      - CST9217
      - 2

* ``M5.Touch.getCount()`` returns 1 while a finger is present on CST820
  units, and up to 2 on CST9217 units.
* ``M5.Touch.getX()`` and ``M5.Touch.getY()`` return panel coordinates and
  follow ``M5.Display.setRotation()``.
* ``M5.Touch.getDetail(0)`` reports click, hold, and release state.

Call ``M5.update()`` in the main loop before reading touch. The touch
interrupt is GPIO13 and the shared I2C pins are GPIO47/GPIO48, as listed in
the pin table above. See `Touch <../hardware/touch.html>`_ for the full API.

.. code-block:: python

    import M5

    M5.begin()
    while True:
        M5.update()
        if M5.Touch.getCount():
            print(M5.Touch.getX(), M5.Touch.getY())

IMU
^^^

The built-in BMI270 is on the internal I2C bus at address 0x68 and is read
through ``M5.Imu``. The StopWatch has no magnetometer, so ``getMag()`` does
not report magnetic data. Call ``M5.update()`` in the main loop before
reading.

* ``M5.Imu.getAccel()`` returns ``(x, y, z)`` in g (standard gravity), not
  m/s². At rest the vector magnitude is about 1.0 g, and an axis changes sign
  when the board is turned over.
* ``M5.Imu.getGyro()`` returns angular velocity in degrees per second.
* The firmware applies no StopWatch-specific axis remap, so axis order and
  signs follow the BMI270 orientation on the PCB. Confirm them by holding the
  watch in a known orientation and printing the values before hard-coding
  gesture directions.

.. code-block:: python

    import M5

    M5.begin()
    while True:
        M5.update()
        ax, ay, az = M5.Imu.getAccel()
        gx, gy, gz = M5.Imu.getGyro()
        print("accel(g):", ax, ay, az, "gyro(dps):", gx, gy, gz)

Resources and Firmware Contents
-------------------------------

The current build includes ``m5ui`` / LVGL, ``unit``, ``chain`` and
``usb.device``. See `Board Capabilities <../quick-reference/board-capabilities.html>`_
for firmware-version conditions. Example WAV files are not guaranteed to be
preinstalled. Upload them or make a new recording in a prepared directory;
see `Resource Files and Paths <../quick-reference/resource-files.html>`_.

UiFlow2 Example
---------------

RTC Clock
^^^^^^^^^

Open the |stopwatch_rtc_example.m5f2| project in UiFlow2.

This example displays a digital clock (HH:MM:SS) on the round screen, reading time from the built-in RTC. Press **BtnA** to cycle through hour, minute, and second adjustment modes (the active field is highlighted in red). Press **BtnB** to increment the selected field. After adjusting seconds, press **BtnA** again to write the new time to the RTC.

UiFlow2 Code Block:

    |stopwatch_rtc_example.png|

Example output:

    None

Power Management
^^^^^^^^^^^^^^^^

Open the |stopwatch_power_example.m5f2| project in UiFlow2.

This example monitors USB, battery, and Grove port voltages, and shows charging status (battery text turns green while charging). Press **BtnA** to toggle Grove external output (5V OUT). Press **BtnB** to toggle battery charging.

UiFlow2 Code Block:

    |stopwatch_power_example.png|

Example output:

    None

Audio Recording and Playback
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Open the |stopwatch_aduio_example.m5f2| project in UiFlow2.

This example demonstrates audio recording and playback. Press **BtnA** to start a 5-second recording (countdown shown on screen). Press **BtnB** to play back the recorded file when not recording. The UI shows **Idle**, **Recording...**, or **Playing...** status.

UiFlow2 Code Block:

    |stopwatch_aduio_example.png|

Example output:

    None

MicroPython Example
-------------------

RTC Clock
^^^^^^^^^

This example displays a digital clock (HH:MM:SS) on the round screen, reading time from the built-in RTC. Press **BtnA** to cycle through hour, minute, and second adjustment modes (the active field is highlighted in red). Press **BtnB** to increment the selected field. After adjusting seconds, press **BtnA** again to write the new time to the RTC.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stopwatch/stopwatch_rtc_example.py
        :language: python
        :linenos:

Example output:

    None

Power Management
^^^^^^^^^^^^^^^^

This example monitors USB, battery, and Grove port voltages, and shows charging status (battery text turns green while charging). Press **BtnA** to toggle Grove external output (5V OUT). Press **BtnB** to toggle battery charging.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stopwatch/stopwatch_power_example.py
        :language: python
        :linenos:

Example output:

    None

Audio Recording and Playback
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This example demonstrates audio recording and playback. Press **BtnA** to start a 5-second recording (countdown shown on screen). Press **BtnB** to play back the recorded file when not recording. The UI shows **Idle**, **Recording...**, or **Playing...** status.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stopwatch/stopwatch_aduio_example.py
        :language: python
        :linenos:

Example output:

    None
