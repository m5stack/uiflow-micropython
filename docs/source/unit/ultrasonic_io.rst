UltrasoundIO Unit
=================

.. sku: U098-B2
.. include:: ../refs/unit.ultrasonic_io.ref

UNIT SONIC IO is a GPIO interface ultrasonic range sensor. This module features an RCWL-9620 ultrasonic distance measurement chip with a 16mm probe, which the ranging accuracy can reach 2cm-450cm (accuracy up to ±2%). This sensor determines the distance to a target by measuring time lapses between the transmitting and receiving of the pulse signal, users can directly obtain the distance value through IO control mode.

Support the following products:

    |UltrasoundIOUnit|

Micropython Example
-------------------

    .. literalinclude:: ../../../examples/unit/ultrasonicio/ultrasonicio_cores3_example.py
        :language: python
        :linenos:


UIFLOW2 Example
---------------

    |example.png|

.. only:: builder_html

    |ultrasonicio_cores3_example.m5f2|

class UltrasoundIOUnit
----------------------

Constructors
------------

.. class:: UltrasoundIOUnit(port, echo_timeout_us=1000000)

    Initialize the ultrasonic unit with the specified port and echo timeout.

    :param tuple port: A two-item tuple in ``(echo, trigger)`` order: ``port[0]`` is ECHO (input) and ``port[1]`` is TRIG (output).
    :param int echo_timeout_us: Echo timeout in microseconds. The default is ``1000000``.

    UIFLOW2:

        |init.png|


Methods
-------

.. method:: UltrasoundIOUnit.tx_pulse_rx_echo()

    Send a 10 us trigger pulse and measure the echo pulse width with
    ``machine.time_pulse_us()``. The call blocks until the echo completes or
    ``echo_timeout_us`` expires.

    :returns: Echo pulse duration in microseconds, or ``None`` on timeout/error.
    :rtype: int | None

.. method:: UltrasoundIOUnit.get_target_distance(mode=1)

    Calculate the distance to the target from the echo response time. This
    method calls ``tx_pulse_rx_echo()`` and then sleeps for 50 ms, so it
    blocks for at least 50 ms plus the echo wait time.

    :param int mode: Distance unit: ``1`` for millimeters (default) or ``2`` for centimeters.
    :returns: Distance in the requested unit, or ``None`` for unsupported ``mode`` values.
    :rtype: int | float | None

    .. note::

        If ``tx_pulse_rx_echo()`` times out and returns ``None``, the current
        driver does not check the return value and this method raises
        ``TypeError``.

    UIFLOW2:

        |get_target_distance.png|
