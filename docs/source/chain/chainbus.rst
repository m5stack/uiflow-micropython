Chain BUS
=========

.. include:: ../refs/chain.bus.ref

Chain BUS is a communication bus module that allows multiple devices to connect and communicate with each other in the M5Chain series devices.

Enumeration and Hotplug
-----------------------

``get_device_num()`` sends a fresh enumeration request. Its default is one
attempt with a 300 ms response timeout; explicitly increase ``timeout_ms`` and
``retries`` for a long chain or a slow peripheral. A timeout returns zero.
Queued replies from an earlier enumeration are discarded before a new request.

Registering a connection or disconnection handler enables background checks.
A module's enumeration request triggers an early check, with a one-second
fallback polling interval. The UART thread schedules the query on the VM and
continues receiving bytes. Two missed polls are required before reporting that
the entire chain disconnected; a valid smaller count is applied immediately.
These intervals do not include module boot time or time spent in user callbacks.

Connection callbacks receive ``(device_id, device_type)`` and disconnection
callbacks receive ``(device_id,)``. An unavailable type is reported as ``-1``.
No periodic queries are sent when both handlers are ``None``. ``deinit()`` stops
receiving and prevents an already queued hotplug check from querying the bus.

.. code-block:: python

    chainbus_0.set_device_connected_handler(lambda device: print("Connected", device))
    chainbus_0.set_device_disconnected_handler(lambda device: print("Disconnected", device))

**API**
-------

ChainBUS
^^^^^^^^

.. autoclass:: chain.chain.ChainBus
    :members:
    :member-order: bysource
    :exclude-members: register_device
