# Chain BUS

Chain BUS is a communication bus module that allows multiple devices to connect and communicate with each other in the M5Chain series devices.

## Enumeration and Hotplug

`get_device_num()` sends a fresh enumeration request. Its default is one
attempt with a 300 ms response timeout; explicitly increase `timeout_ms` and
`retries` for a long chain or a slow peripheral. A timeout returns zero.
Queued replies from an earlier enumeration are discarded before a new request.

Registering a connection or disconnection handler enables background checks.
A module's enumeration request triggers an early check, with a one-second
fallback polling interval. The UART thread schedules the query on the VM and
continues receiving bytes. Two missed polls are required before reporting that
the entire chain disconnected; a valid smaller count is applied immediately.
These intervals do not include module boot time or time spent in user callbacks.

Connection callbacks receive `(device_id, device_type)` and disconnection
callbacks receive `(device_id,)`. An unavailable type is reported as `-1`.
No periodic queries are sent when both handlers are `None`. `deinit()` stops
receiving and prevents an already queued hotplug check from querying the bus.

```python
chainbus_0.set_device_connected_handler(lambda device: print("Connected", device))
chainbus_0.set_device_disconnected_handler(lambda device: print("Disconnected", device))
```
## **API**

#### ChainBUS

## `ChainBus`
Create a Chain bus instance.

- Parameter `id` (`int`): UART ID.
- Parameter `tx` (`int`): TX pin.
- Parameter `rx` (`int`): RX pin.
- Parameter `verbose` (`bool`): Enable verbose mode. Default is False.

```python
from chain import ChainBus

chainbus_0 = ChainBus(2, 32, 33, verbose=True)
```

### `register_device`
Register a Chain device.

- Parameter `device` (`ChainDevice`): Chain device instance.

### `register_event`

### `send`
Send custom command to device.

- Parameter `device_id` (`int`): Device ID.
- Parameter `cmd` (`int`): Command.
- Parameter `payload` (`bytes`): Data.
- Parameter `timeout_ms` (`int`): receive timeout in milliseconds.

- Returns: Response data.
- Return type: bytes

```python
chainbus_0.send(1, 0x20, bytes((0x00, 0x01, 0xFF, 0x00, 0x00)), 3000)
```

### `get_device_num`
Get connected device number.

- Parameter `timeout_ms` (`int`): Timeout per attempt, in milliseconds (default 300).
- Parameter `retries` (`int`): Number of attempts (default 1). Increase for long chains.
- Returns: Number of connected devices.
- Return type: int

```python
num = chainbus_0.get_device_num()
```

### `set_device_connected_handler`
Set new device connection handler callback.

- Parameter `handler` (`function`): Called with `(device_id, device_type)`; None disables it.

### `set_device_disconnected_handler`
Set device disconnection handler callback.

- Parameter `handler` (`function`): Called with `(device_id,)`; None disables it.

### `deinit`
Deinitialize the Chain bus.
