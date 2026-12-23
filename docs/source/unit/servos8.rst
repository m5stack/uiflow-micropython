8Servos Unit
============

.. sku: U165

.. include:: ../refs/unit.servos8.ref

This is the driver library for the 8Servos Unit. It is a 8-channel servo
controller that can control up to 8 servos. It can be used to control the
angles of the servos, set the pulse width, and set the mode of the servos.

Support the following products:

    |8Servos Unit|


UiFlow2 Example
---------------

servo control
^^^^^^^^^^^^^

Open the |cores3_servo_example.m5f2| project in UiFlow2.

This example controls the servo angle of the 8Servos Unit.

UiFlow2 Code Block:

    |example_servo.png|

Example output:

    None


rgb control
^^^^^^^^^^^

Open the |cores3_rgb_example.m5f2| project in UiFlow2.

This example controls the RGB LED of the 8Servos Unit.

UiFlow2 Code Block:

    |example_rgb.png|

Example output:

    None


MicroPython Example
-------------------

servo control
^^^^^^^^^^^^^

This example controls the servo angle of the 8Servos Unit.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/unit/8servos/cores3_servo_example.py
        :language: python
        :linenos:

Example output:

    None


rgb control
^^^^^^^^^^^

This example controls the RGB LED of the 8Servos Unit.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/unit/8servos/cores3_rgb_example.py
        :language: python
        :linenos:

Example output:

    None


Modes
-----

Each channel has its own mode. Call ``set_mode(mode, channel)`` with the
mode first and the channel second. Use the ``Servos8Unit`` mode constants
below; the driver does not validate the mode value passed to ``set_mode()``.

.. list-table::
    :header-rows: 1
    :widths: 8 34 58

    * - Value
      - Mode constant
      - Paired methods
    * - 0
      - ``Servos8Unit.DIGITAL_INPUT_MODE``
      - ``get_digital_input(channel)``
    * - 1
      - ``Servos8Unit.DIGITAL_OUTPUT_MODE``
      - ``set_output_value(value, channel)``
    * - 2
      - ``Servos8Unit.ADC_INPUT_MODE``
      - ``get_8bit_adc_raw(channel)``, ``get_12bit_adc_raw(channel)``
    * - 3
      - ``Servos8Unit.SERVO_CTL_MODE``
      - ``set_servo_angle(angle, channel)``, ``get_servo_angle(channel)``,
        ``set_servo_pulse(pulse, channel)``, ``get_servo_pulse(channel)``
    * - 4
      - ``Servos8Unit.RGB_LED_MODE``
      - ``set_rgb_led(rgb, channel)``, ``get_rgb_led(channel)``
    * - 5
      - ``Servos8Unit.PWM_DUTY_MODE``
      - ``set_pwm_dutycycle(duty, channel)``

Mode-specific methods check the channel mode before accessing the unit. If a
channel is not in the required mode, write methods silently do nothing and
read methods return ``None``. ``get_mode(channel)`` returns the current mode
for any channel, while ``get_input_current()``, ``get_device_spec()``, and
``set_i2c_address()`` are not tied to a channel mode.

Set the required mode before calling a mode-specific method:

.. code-block:: python

    servos8_0.set_mode(Servos8Unit.SERVO_CTL_MODE, 3)
    servos8_0.set_servo_angle(90, 3)

Use ``SERVO_CTL_MODE`` (3) with ``set_servo_angle()`` or ``set_servo_pulse()``
for servo position control. ``PWM_DUTY_MODE`` (5) is for raw PWM duty-cycle
output through ``set_pwm_dutycycle()``, not for servo-angle control.

.. note::

    Set the mode explicitly during initialization. The driver reads the mode
    from the unit and does not specify whether the unit retains its mode
    settings across a power cycle.


**API**
-------

Servos8Unit
^^^^^^^^^^^

.. autoclass:: unit.servos8.Servos8Unit
    :members:
