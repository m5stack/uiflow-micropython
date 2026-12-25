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
    :param int echo_timeout_us: Timeout in microseconds for each phase of the echo measurement. The default is ``1000000``.

    UIFLOW2:

        |init.png|


Methods
-------

.. method:: UltrasoundIOUnit.tx_pulse_rx_echo()

    Send a 10 µs trigger pulse and measure the high pulse on ECHO with
    ``machine.time_pulse_us()``. The driver applies ``echo_timeout_us`` separately
    when waiting for ECHO to go high and when waiting for it to go low.

    :returns: The pulse width in microseconds on success. A timeout returns
              ``-2`` if ECHO never goes high or ``-1`` if ECHO stays high.
              If ``machine.time_pulse_us()`` raises an exception, this method
              returns ``None``.
    :rtype: int | None

.. method:: UltrasoundIOUnit.get_target_distance(mode=1)

    Calculate the distance to the target from the echo response time. This
    method calls ``tx_pulse_rx_echo()`` and then sleeps for 50 ms, so it
    blocks for at least 50 ms plus the echo wait time.

    :param int mode: Distance unit: ``1`` for millimeters (default) or ``2`` for centimeters.
    :returns: The distance in the requested unit, or ``None`` for an unsupported ``mode``.
    :rtype: int | float | None
    :raises TypeError: If ``tx_pulse_rx_echo()`` returns ``None`` after an exception
                       and ``mode`` is ``1`` or ``2``.

    .. note::

        The driver converts both timeout codes (``-2`` and ``-1``) to ``-1`` mm
        in mode ``1`` or ``-0.1`` cm in mode ``2``. Treat a negative distance as
        a timeout.

    UIFLOW2:

        |get_target_distance.png|
