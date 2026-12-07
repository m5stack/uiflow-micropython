#########
StackChan
#########

.. include:: ../refs/controllers.stackchan.ref

Support the following products:

    |StackChan|

Supported Components
--------------------

StackChan supports the following components:

* `M5UI <../m5ui/index.html>`_: The ``m5ui`` LVGL component library.
* `Module <../module/index.html>`_: The ``module`` package for expansion modules.
* `Unit <../unit/index.html>`_: The ``unit`` package containing Unit drivers.
* `USB <../advanced/usb/device/index.html>`_: The ``usb.device`` package for HID devices.
* `M5Camera <../advanced/camera.html>`_: The frozen ``m5camera.py`` camera helper.
* `Chain <../chain/index.html>`_: The ``chain`` package for Chain devices.

Supported Display Fonts
-----------------------

The StackChan firmware includes the following Montserrat fonts for LVGL and M5UI:
``lv.font_montserrat_12``, ``lv.font_montserrat_14``, ``lv.font_montserrat_16``,
``lv.font_montserrat_18``, ``lv.font_montserrat_24``, ``lv.font_montserrat_40``,
``lv.font_montserrat_44``, and ``lv.font_montserrat_48``.

For ``M5.Lcd.FONTS``, the firmware also provides ``AlibabaPuHuiTiCN24``,
``AlibabaSansJA24``, and ``AlibabaSansKR24`` for Chinese, Japanese, and Korean
text respectively.

Board Features
--------------

StackChan is built around the M5Stack CoreS3 controller board, so the CoreS3
peripherals are available in addition to the robot-specific hardware:

* `Display <../hardware/display.html>`_: 2.0-inch, 320 x 240 color LCD
  (ILI9342C/ILI9342E).
* `Touch <../hardware/touch.html>`_: Capacitive touch screen (FT5x06) and a
  three-zone head touch panel (Si12T).
* Power and reset buttons; the power button is available as ``M5.BtnPWR``.
* `IMU <../hardware/imu.html>`_: BMI270 accelerometer and gyroscope
  (``Imu.getAccel()`` and ``Imu.getGyro()``) and BMM150 magnetometer
  (``Imu.getMag()``).
* `ALS <../hardware/als.html>`_: LTR-553ALS-WA ambient light sensor.
* `Camera <../advanced/camera.html>`_: GC0308 camera.
* `Speaker <../hardware/speaker.html>`_ playback (AW88298, 1 W) and dual
  `microphone <../hardware/mic.html>`_ recording (ES7210).
* BM8563 real-time clock.
* `Power <../system/power.html>`_: AXP2101 battery, charging, and output power
  management.
* microSD card access through ``hardware.SDCard``.
* Both head servos support angle control, torque control and zero calibration.
  Only the X axis supports PWM via ``set_servo_x_pwm()``.
* Two RGB strips with 12 LEDs in total, INA226 battery voltage/current/power
  monitoring, and M5IOE1 I/O expansion.
* `Onboard NFC <../hardware/nfc.html>`__ (ST25R3916) for detecting, reading and writing tags.
* `Infrared <../hardware/ir.html>`_ transmit and receive.
* Grove (PORT.A, PORT.B, PORT.C) and M-BUS expansion interfaces.

microSD card
------------

Insert the card with StackChan powered off. After startup, mount the card
explicitly with ``hardware.SDCard``. StackChan shares the SPI bus between
the display and the card, so use the slot and pins shown below.

.. code-block:: python

    import os
    from hardware import SDCard

    SDCard(slot=3, sck=36, miso=35, mosi=37, cs=4)
    print(os.listdir("/sd"))

On success, ``hardware.SDCard`` mounts the card at ``/sd`` and returns
``None``. The last line lists the directory to check that the card is readable.

If the card is missing, or if initialization or mounting fails, the call
can raise ``OSError``. Check the card and the SPI pin settings first.

Before changing cards, close all open files on the card and unmount it.

.. code-block:: python

    import os

    os.umount("/sd")

If unmounting fails, leave the card in place and resolve the error.
After a successful unmount, power off StackChan, change the card and mount
it again after startup. StackChan does not handle hot swaps automatically.

.. note::

    Each call to ``hardware.SDCard`` first tries to unmount ``/sd``.
    If nothing is mounted there, it may print ``[Errno 22] EINVAL``,
    skip deinitializing the previous interface and still try to mount
    the card. This message alone does not mean the new mount failed.

.. warning::

    Formatting erases all data on the card. Back up your files first.
    If formatting is necessary, use a computer to create a FAT filesystem.

UiFlow2 Example
---------------

Servo zero calibration
^^^^^^^^^^^^^^^^^^^^^^

.. NOTE::
   Mechanical assembly varies between units. After flashing new firmware, calibrate the servo zero reference manually.

Open the |stackchan_servo_zero_calibrate.m5f2| project in UiFlow2.

#. Run the program.
#. Move the head by hand: on **X**, align the display with the base orientation; on **Y**, set the display perpendicular to the base.
#. Tap **Save** button.

UiFlow2 Code Block:

    |stackchan_servo_zero_calibrate.png|

Example output:

    None

Servo angle read
^^^^^^^^^^^^^^^^

Open the |stackchan_servo_read_example.m5f2| project in UiFlow2.

This example demonstrates reading X and Y servo angles in degrees with torque disabled so the head can move freely.

.. NOTE::
   **Torque on** holds the last target and resists moving by hand. **Torque off** lets you pose the head freely while readings update—handy for checking calibration.

UiFlow2 Code Block:

    |stackchan_servo_read_example.png|

Example output:

    None

Servo control
^^^^^^^^^^^^^

Open the |stackchan_servo_control_example.m5f2| project in UiFlow2.

This example demonstrates moving the servos to commanded positions and driving the X servo in PWM mode using ``set_servo_angle`` and ``set_servo_x_pwm``.

UiFlow2 Code Block:

    |stackchan_servo_control_example.png|

Example output:

    None

Face tracking
^^^^^^^^^^^^^

Open the |stackchan_face_tracking_example.m5f2| project in UiFlow2.

This demo implements face tracking.

UiFlow2 Code Block:

    |stackchan_face_tracking_example.png|

Example output:

    None

Servo power info
^^^^^^^^^^^^^^^^

Open the |stackchan_servo_power_example.m5f2| project in UiFlow2.

This example demonstrates read and display servo power information.

UiFlow2 Code Block:

    |stackchan_servo_power_example.png|

Example output:

    None

Touch & RGB
^^^^^^^^^^^

Open the |stackchan_tp_rgb_example.m5f2| project in UiFlow2.

This example demonstrates mapping touch zones to RGB strip colours (three logical touch points on two strips).

UiFlow2 Code Block:

    |stackchan_tp_rgb_example.png|

Example output:

    None

.. _stackchan-nfc:

NFC
^^^

Open the |stackchan_nfc_detect_example.m5f2| project in UiFlow2.

This example uses the `onboard NFC <../hardware/nfc.html>`__ reader to detect a tag
and display its UID and type on the screen.

UiFlow2 Code Block:

    |stackchan_nfc_detect_example.png|

Example output:

    None

Infrared (IR)
^^^^^^^^^^^^^

Open the |stackchan_ir_tx_rx_example.m5f2| project in UiFlow2.

This example demonstrates infrared transmit and receive in NEC style.

UiFlow2 Code Block:

    |stackchan_ir_tx_rx_example.png|

Example output:

    None

MicroPython Example 
-------------------

Servo zero calibration
^^^^^^^^^^^^^^^^^^^^^^

.. NOTE::
   Mechanical assembly varies between units. After flashing new firmware, calibrate the servo zero reference manually.

#. Run the program.
#. Move the head by hand: on **X**, align the display with the base orientation; on **Y**, set the display perpendicular to the base.
#. Tap **Save** button.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stackchan/stackchan_servo_zero_calibrate.py
        :language: python
        :linenos:

Example output:

    None

Servo angle read
^^^^^^^^^^^^^^^^

This example demonstrates reading X and Y servo angles in degrees with torque disabled so the head can move freely.

.. NOTE::
   **Torque on** holds the last target and resists moving by hand. **Torque off** lets you pose the head freely while readings update—handy for checking calibration.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stackchan/stackchan_servo_read_example.py
        :language: python
        :linenos:

Example output:

    None

Servo control
^^^^^^^^^^^^^

This example demonstrates moving the servos to commanded positions and driving the X servo in PWM mode using ``set_servo_angle`` and ``set_servo_x_pwm``.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stackchan/stackchan_servo_control_example.py
        :language: python
        :linenos:

Example output:

    None

Face tracking
^^^^^^^^^^^^^

This example implements face tracking.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stackchan/stackchan_face_tracking_example.py
        :language: python
        :linenos:

Example output:

    None

Servo power info
^^^^^^^^^^^^^^^^

This example demonstrates read and display servo power information.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stackchan/stackchan_servo_power_example.py
        :language: python
        :linenos:

Example output:

    None

Touch & RGB
^^^^^^^^^^^

This example demonstrates mapping touch zones to RGB strip colours (three logical touch points on two strips).

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stackchan/stackchan_tp_rgb_example.py
        :language: python
        :linenos:

Example output:

    None

NFC
^^^

This example uses the `onboard NFC <../hardware/nfc.html>`__ reader to detect a tag
and display its UID and type on the screen.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stackchan/stackchan_nfc_detect_example.py
        :language: python
        :linenos:

Example output:

    None

Infrared (IR)
^^^^^^^^^^^^^

This example demonstrates infrared transmit and receive in NEC style.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/controllers/stackchan/stackchan_ir_tx_rx_example.py
        :language: python
        :linenos:

Example output:

    None

**API**
-------

StackChan
^^^^^^^^^

.. class:: hardware.stackchan.StackChan

    The StackChan driver controls the SCS servos over UART, RGB LEDs and servo power through the M5IOE1, the Si12T touch sensor, the INA226 battery monitor and the onboard ST25R3916 NFC reader.

    The class is a **singleton**; always construct with the same ``i2c`` and ``uart`` ids.

    :param int i2c: ``I2C`` peripheral id.
    :param int uart: ``UART`` id for the 1 Mbaud servo bus.

    After initialization, ``sc.nfc`` is a ``driver.nfc.NFCReader`` instance. Call ``sc.nfc.detect()`` to detect a tag. See `onboard NFC <../hardware/nfc.html>`__ for an example. Use ``sc.touch``, ``sc.i2c`` and ``sc.servo`` to access the touch sensor, the I2C bus and the low-level servo driver (``Scscl``).

    Module constants include ``SERVO_ID_X`` (``1``), ``SERVO_ID_Y`` (``2``) and related limits—also available as class attributes on ``StackChan``.

    UiFlow2 Code Block:

        |stackchan_api_init.png|

    MicroPython Code Block:

        .. code-block:: python

            from hardware.stackchan import StackChan, SERVO_ID_X, SERVO_ID_Y

            sc = StackChan(i2c=1, uart=1)

    .. method:: set_servo_zero()

        Save logical **zero** for both axes into NVS (namespace ``servo``, keys ``zero_pos_1`` / ``zero_pos_2``).

        UiFlow2 Code Block:

            |stackchan_api_set_servo_zero.png|

        MicroPython Code Block:

            .. code-block:: python

                sc.set_servo_zero()

    .. method:: set_servo_power(enable=True, settle_ms=None)

        Switch the shared power supply for both servos on or off through the I/O expander.

        :param bool enable: Power on or off.
        :param int settle_ms: Wait time after switching power, in milliseconds. With ``None``,
            the wait is 1000 ms at power-on and 200 ms at power-off.

        UiFlow2 Code Block:

            |stackchan_api_set_servo_power.png|

        MicroPython Code Block:

            .. code-block:: python

                sc.set_servo_power(True)

    .. method:: set_servo_torque(servo_id, enable=True)

        Enable or disable torque on one servo.

        :param int servo_id: ``SERVO_ID_X`` or ``SERVO_ID_Y``.
        :param bool enable: Torque on or off.

        UiFlow2 Code Block:

            |stackchan_api_set_servo_torque.png|

        MicroPython Code Block:

            .. code-block:: python

                sc.set_servo_torque(SERVO_ID_X, True)

    .. method:: set_servo_angle(servo_id, angle_deg, time_ms=10, speed=0)

        Move the given servo to ``angle_deg`` (degrees). Use about **-135°~135°** for the X axis (``SERVO_ID_X`` / pan) and **0°~90°** for the Y axis (``SERVO_ID_Y`` / tilt).

        :param int servo_id: ``SERVO_ID_X`` or ``SERVO_ID_Y``.
        :param float angle_deg: Target angle in degrees (**-135~135** for X, **0~90** for Y).
        :param int time_ms: Move time (ms) passed to the controller; ``0`` means the time parameter does not take effect.
        :param int speed: User speed **0~100** (mapped to the bus); ``0`` means the speed parameter does not take effect.

        UiFlow2 Code Block:

            |stackchan_api_set_servo_angle_time.png|

            |stackchan_api_set_servo_angle_speed.png|

        MicroPython Code Block:

            .. code-block:: python

                sc.set_servo_angle(SERVO_ID_X, 0.0, 500, 0)
                sc.set_servo_angle(SERVO_ID_X, 0.0, 0, 50)

    .. method:: get_servo_angle(servo_id)

        Read the servo angle in degrees.

        :param int servo_id: ``SERVO_ID_X`` or ``SERVO_ID_Y``.
        :returns: Angle in degrees, or ``None`` if the read failed.

        UiFlow2 Code Block:

            |stackchan_api_get_servo_angle.png|

        MicroPython Code Block:

            .. code-block:: python

                deg = sc.get_servo_angle(SERVO_ID_X)

    .. method:: set_servo_x_pwm(pwm_out)

        Run the **X** servo in PWM mode for continuous rotation. User range is **-100~100**; the sign selects rotation direction, and the magnitude sets drive strength.

        :param int pwm_out: The driver clamps the value to the range -100 to 100. The sign selects the direction. Use ``0`` to stop output.

        UiFlow2 Code Block:

            |stackchan_api_set_servo_x_pwm.png|

        MicroPython Code Block:

            .. code-block:: python

                sc.set_servo_x_pwm(50)

    .. method:: set_rgb_color(*args)

        Set RGB LEDs on the strip.

        - One argument: fill all LEDs with ``color``.
        - Two arguments: ``strip`` (``0`` or ``1``) and ``color`` for that logical strip.
        - Three arguments: ``strip``, ``index``, ``color`` for a single LED (strip ``1`` index order matches the driver).

        :returns: ``True`` on success where applicable.

        UiFlow2 Code Block:

            |stackchan_api_set_rgb_color_all.png|

            |stackchan_api_set_rgb_color_strip.png|

            |stackchan_api_set_rgb_color.png|

        MicroPython Code Block:

            .. code-block:: python

                sc.set_rgb_color(0x00FF00)
                sc.set_rgb_color(0, 0x0000FF)
                sc.set_rgb_color(0, 0, 0xFF0000)

    .. method:: get_rgb_color(strip, index)

        Get RGB color of a single LED.

        :param int strip: ``0`` or ``1``.
        :param int index: ``0~5`` per logical strip.
        :returns: ``tuple`` ``(r, g, b)``.

        UiFlow2 Code Block:

            |stackchan_api_get_rgb_color.png|

        MicroPython Code Block:

            .. code-block:: python

                r, g, b = sc.get_rgb_color(0, 0)

    .. method:: get_touch(index=None)

        Read touch state (three logical slots).

        :param int index: With ``None``, return a list of levels for all three touch zones. Use ``0``, ``1`` or ``2`` to read a single zone.
        :returns: Touch levels range from ``OUTPUT_NONE`` to ``OUTPUT_HIGH``.
            If the read fails, each requested zone reports ``OUTPUT_NONE``.

        UiFlow2 Code Block:

            |stackchan_api_get_touch_all.png|

            |stackchan_api_get_touch.png|

        MicroPython Code Block:

            .. code-block:: python

                tp = sc.get_touch()
                one = sc.get_touch(0)

    .. method:: get_battery_voltage()

        Bus voltage from the INA226 (volts).

        :returns: The bus voltage in volts as a ``float``.
        :raises OSError: If the I2C read fails.

        UiFlow2 Code Block:

            |stackchan_api_get_battery_voltage.png|

        MicroPython Code Block:

            .. code-block:: python

                v = sc.get_battery_voltage()

    .. method:: get_battery_current()

        Current from the INA226 (A).

        :returns: The current in amperes as a ``float``.
        :raises OSError: If the I2C read fails.

        UiFlow2 Code Block:

            |stackchan_api_get_battery_current.png|

        MicroPython Code Block:

            .. code-block:: python

                a = sc.get_battery_current()

    .. method:: get_battery_power()

        Power from the INA226 (W).

        :returns: The power in watts as a ``float``.
        :raises OSError: If the I2C read fails.

        UiFlow2 Code Block:

            |stackchan_api_get_battery_power.png|

        MicroPython Code Block:

            .. code-block:: python

                p = sc.get_battery_power()
