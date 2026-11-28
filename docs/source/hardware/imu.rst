IMU
===

.. include:: ../refs/system.ref
.. include:: ../refs/hardware.imu.ref

IMU is used to control the built-in accelerometer and gyroscope inside the host
device. M5Unified detects the built-in IMU automatically during ``M5.begin()``.
Use ``M5.Imu.isEnabled()`` to check whether an IMU is present.

.. table::
    :widths: auto
    :align: center

    +-----------------+----------------------+--------------+
    | Controller      | Accelerometer + Gyro | Magnetometer |
    +=================+======================+==============+
    | Atom Matrix     | MPU6886 or BMI270    | None         |
    +-----------------+----------------------+--------------+
    | AtomS3          | MPU6886              | None         |
    +-----------------+----------------------+--------------+
    | AtomS3R         | BMI270               | BMM150       |
    +-----------------+----------------------+--------------+
    | AtomS3R CAM     | BMI270               | BMM150       |
    +-----------------+----------------------+--------------+
    | Capsule         | BMI270               | None         |
    +-----------------+----------------------+--------------+
    | Cardputer Adv   | BMI270               | None         |
    +-----------------+----------------------+--------------+
    | Chain Captain   | BMI270               | None         |
    +-----------------+----------------------+--------------+
    | Core2           | MPU6886              | None         |
    +-----------------+----------------------+--------------+
    | CoreMatrix      | BMI270               | None         |
    +-----------------+----------------------+--------------+
    | CoreP4X         | LSM6DS3TR-C          | None         |
    +-----------------+----------------------+--------------+
    | CoreS3          | BMI270               | BMM150       |
    +-----------------+----------------------+--------------+
    | StackChan       | BMI270               | BMM150       |
    +-----------------+----------------------+--------------+
    | StickC Plus     | MPU6886              | None         |
    +-----------------+----------------------+--------------+
    | StickC Plus2    | MPU6886              | None         |
    +-----------------+----------------------+--------------+
    | StickS3         | BMI270               | None         |
    +-----------------+----------------------+--------------+
    | StopWatch       | BMI270               | None         |
    +-----------------+----------------------+--------------+
    | Tab5            | BMI270               | None         |
    +-----------------+----------------------+--------------+
    | Tab5X           | BMI270               | None         |
    +-----------------+----------------------+--------------+

The driver probes these I2C addresses automatically: MPU6886/MPU6050/MPU9250 at
0x68, BMI270 at 0x69 with 0x68 as fallback, LSM6DS3TR-C at 0x6A with 0x6B as
fallback, and SH200Q at 0x6C. Magnetometers are BMM150 at 0x10 and AK8963 at
0x0C. On the AtomS3R series, BMM150 is connected through the BMI270 auxiliary
bus.

.. _imu-axis-directions:

Coordinate Axes
---------------

M5Unified aligns the sensor axes so that ``getAccel()``, ``getGyro()``, and
``getMag()`` use the same right-handed coordinate system. Positive angular
velocity follows the right-hand rule around each axis. Point your right
thumb along the positive axis. Your fingers curl in the direction of
positive rotation.

On controllers with a built-in display, use the display in its default
orientation as a reference. Changing the display rotation in software leaves
the IMU axes fixed relative to the hardware. For CoreS3, face the display
with the camera edge at the bottom.

* **+X** points toward the right edge of the display.
* **+Y** points toward the top edge of the display.
* **+Z** points out of the display toward the user.

Accelerometer readings include gravity. The following examples show
``M5.Imu.getAccel()`` readings for a stationary controller with a built-in
display.

* Display facing up and flat: approximately ``(0, 0, 1)`` g.
* Display facing down and flat: approximately ``(0, 0, -1)`` g.
* Display vertical with the top edge up: approximately ``(0, 1, 0)`` g.

On controllers without a display, point each face upward in turn. Hold the
controller still and read ``M5.Imu.getAccel()`` in each position. A component
close to ``+1 g`` means the positive direction of that axis points up.


Micropython Example:

    .. literalinclude:: ../../../examples/hardware/imu/imu_cores3_example.py
        :language: python
        :linenos:

UIFLOW2 Example:

    |example.png|

.. only:: builder_html

    |imu_cores3_example.m5f2|


class IMU
---------

.. important::

    Methods of the IMU Class heavily rely on ``M5.begin()`` |M5.begin.png| and ``M5.update()`` |M5.update.png|.

    All calls to methods of IMU objects should be placed after ``M5.begin()`` |M5.begin.png|, and ``M5.update()`` |M5.update.png| should be called in the main loop.


Methods
-------

.. method:: IMU.isEnabled() -> bool

    Return ``True`` if an IMU was detected during ``M5.begin()``.

.. method:: IMU.getType() -> int

    After ``M5.begin()``, call ``M5.Imu.getType()`` to get the integer code
    for the detected IMU. Compare the result with the :ref:`type constants
    <imu-type-codes>` under ``M5.Imu.IMU_TYPE``.

    For the LSM6DS3TR-C, ``getType()`` returns ``7``. This firmware has no
    named constant for that value.

    .. code-block:: python

        import M5

        M5.begin()
        imu_type = M5.Imu.getType()
        if imu_type == M5.Imu.IMU_TYPE.NULL:
            print("No IMU detected")
        elif imu_type == M5.Imu.IMU_TYPE.BMI270:
            print("BMI270")
        elif imu_type == 7:
            print("LSM6DS3TR-C")
        else:
            print("IMU type code", imu_type)

.. method:: IMU.getAccel() -> tuple[float, float, float]

    Get the tuple of x, y, and z acceleration values in g (standard gravity),
    not m/s². Multiply each value by 9.80665 for m/s².

    UIFLOW2:

        |getAccel.png|

        |getAccel2.png|

        |getAccel3.png|



.. method:: IMU.getGyro() -> tuple[float, float, float]

    Get the tuple of x, y, and z angular velocity values in degrees per second
    (dps).

    UIFLOW2:

        |getGyro.png|

        |getGyro2.png|

        |getGyro3.png|

.. method:: IMU.getMag() -> tuple[float, float, float]

    Get the tuple of x, y, and z values of the magnetometer.

    The scale depends on the sensor. For the BMM150, the driver applies
    the offsets and scales the readings by ``10 × 4912 / 32760``. Use a
    calibrated conversion for values in µT.

    Check the Magnetometer column in the support table above. On controllers
    without a magnetometer, the returned values do not represent a magnetic
    field. An all-zero reading cannot tell you whether a magnetometer is
    present. ``M5.Imu.isEnabled()`` only checks for an IMU.

    UIFLOW2:

        |getMag.png|

        |getMag2.png|

        |getMag3.png|


class IMU_TYPE
-------------------

.. _imu-type-codes:

Constants
---------

.. data:: IMU_TYPE.NULL
    :type: int
    :value: 0

    No IMU was detected.

.. data:: IMU_TYPE.UNKNOWN
    :type: int
    :value: 1

    The IMU model is unknown.

.. data:: IMU_TYPE.SH200Q
    :type: int
    :value: 2

.. data:: IMU_TYPE.MPU6050
    :type: int
    :value: 3

.. data:: IMU_TYPE.MPU6886
    :type: int
    :value: 4

.. data:: IMU_TYPE.MPU9250
    :type: int
    :value: 5

.. data:: IMU_TYPE.BMI270
    :type: int
    :value: 6
