:mod:`ntptime` -- NTP time synchronization
==========================================

.. module:: ntptime
    :synopsis: NTP time synchronization

.. _system.ntptime:

The ``ntptime`` module gets UTC time from an NTP server over UDP. Standard
UiFlow2 firmware includes the module from ``micropython-lib``.

.. note::

    The standard CoreP4X image uses a separate manifest that omits
    ``ntptime``. On this image, ``import ntptime`` raises ``ImportError``
    unless you install the module separately.

Connect to a network before calling :func:`ntptime.settime`. It sets the RTC
to UTC. Use :func:`time.timezone` to select a local offset for the current
session or :meth:`RTC.timezone` to save it across restarts. Read local time
with :func:`time.localtime`.

Configuration
-------------

Set ``host`` and ``timeout`` on the module before making a query.

.. code-block:: python

    import ntptime

    ntptime.host = "pool.ntp.org"
    ntptime.timeout = 2

The timeout applies to UDP socket operations. Wi-Fi connection and
DNS lookup are separate steps with their own timing.

.. warning::

    Use a trusted time server. The module reads the transmit timestamp
    without fully validating the reply. A malformed reply can set the
    clock to an incorrect date even when no exception is raised.

MicroPython Example
-------------------

Replace the Wi-Fi credentials with your own. The example reuses an
existing connection. When offline, it checks ``wlan.status()``. If the
status is ``network.STAT_CONNECTING``, it waits without calling
``connect()`` again. For any other offline status it calls ``connect()``
once. It waits up to 15 seconds for Wi-Fi before skipping this sync
attempt.

.. code-block:: python

    import network
    import ntptime
    import time


    def sync_clock():
        try:
            wlan = network.WLAN(network.STA_IF)
            if not wlan.active():
                wlan.active(True)
            if not wlan.isconnected():
                if wlan.status() != network.STAT_CONNECTING:
                    wlan.connect("your-wlan", "your-password")
                start = time.ticks_ms()
                while not wlan.isconnected():
                    if time.ticks_diff(time.ticks_ms(), start) >= 15000:
                        print("Wi-Fi timeout. Skipping NTP sync.")
                        return
                    time.sleep_ms(100)
        except (OSError, RuntimeError) as error:
            print("Wi-Fi error:", error)
            return

        ntptime.host = "pool.ntp.org"
        ntptime.timeout = 2
        try:
            ntptime.settime()
        except OSError as error:
            print("NTP query failed:", error)
        except ValueError as error:
            print("Invalid NTP reply:", error)
        else:
            time.timezone("GMT+8")
            print(time.localtime())


    sync_clock()

By default the Wi-Fi driver keeps trying to reconnect in the background.
The 15-second limit only ends the wait in this example. It leaves the
interface active and preserves the configured retry count. If Wi-Fi
connects later, call ``sync_clock()`` again to synchronize the clock.

API
---

.. function:: time()

    Query the NTP server and return the current UTC time as an integer number
    of seconds since the MicroPython epoch (1970-01-01 on ESP32).

    :return: Seconds since the Epoch.
    :rtype: int
    :raises OSError: If DNS lookup or a UDP socket operation fails or times out.
    :raises ValueError: If the reply is too short to unpack the transmit timestamp.

.. function:: settime()

    Query the server and write UTC time to ``machine.RTC()``. The configured
    local offset does not affect the value written to the clock.

    :return: ``None``.
    :rtype: None
    :raises OSError: If DNS lookup or a UDP socket operation fails or times out.
    :raises ValueError: If the reply is too short to unpack the transmit timestamp.

.. data:: host
    :type: str

    NTP server host name. The default is ``"pool.ntp.org"``.

.. data:: timeout
    :type: int

    UDP socket timeout in seconds. The default is ``1`` second.
