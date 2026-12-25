
# UltrasoundIO Unit

UNIT SONIC IO is a GPIO interface ultrasonic range sensor. This module features an RCWL-9620 ultrasonic distance measurement chip with a 16mm probe, which the ranging accuracy can reach 2cm-450cm (accuracy up to ±2%). This sensor determines the distance to a target by measuring time lapses between the transmitting and receiving of the pulse signal, users can directly obtain the distance value through IO control mode. It is ideal to apply in robotics obstacle avoidance, fluid level detection, and other applications that require you to perform measurements.

Support the following products:

UltrasoundIOUnit

Micropython Example:

```python
import os, sys, io
import M5
from M5 import *
from hardware import *
from unit import UltrasoundIOUnit

title1 = None
label0 = None
i2c0 = None
sonic_io_0 = None

def setup():
    global title1, label0, i2c0, sonic_io_0

    M5.begin()
    Widgets.fillScreen(0x222222)
    title1 = Widgets.Title(
        "UltrasoundUnit CoreS3 Example", 3, 0xFFFFFF, 0x0000FF, Widgets.FONTS.DejaVu18
    )
    label0 = Widgets.Label("label0", 2, 116, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.DejaVu18)

    i2c0 = I2C(0, scl=Pin(1), sda=Pin(2), freq=100000)
    # CoreS3 Port B: ECHO = GPIO8 (white wire), TRIG = GPIO9 (yellow wire).
    sonic_io_0 = UltrasoundIOUnit(port=(8, 9))

def loop():
    global title1, label0, i2c0, sonic_io_0
    M5.update()
    label0.setText(str((str("Distance:") + str((sonic_io_0.get_target_distance(1))))))

if __name__ == "__main__":
    try:
        setup()
        while True:
            loop()
    except (Exception, KeyboardInterrupt) as e:
        try:
            from utility import print_error_msg

            print_error_msg(e)
        except ImportError:
            print("please update to latest firmware")
```

## class UltrasoundIOUnit

## Constructors

### `class UltrasoundIOUnit(port, echo_timeout_us=1000000)`

- Pass `port` as `(echo, trigger)`. The first pin is the ECHO input and the second is the TRIG output.
- `echo_timeout_us` defaults to 1,000,000 µs. It applies separately to waiting for ECHO to go high and waiting for it to go low.

## Methods

### `UltrasoundIOUnit.tx_pulse_rx_echo()`

Send a 10 µs trigger pulse and measure the high pulse on ECHO with `machine.time_pulse_us()`.

- A successful measurement returns the pulse width in microseconds.
- A timeout returns `-2` if ECHO never goes high or `-1` if ECHO stays high.
- If `machine.time_pulse_us()` raises an exception, this method returns `None`.

### `UltrasoundIOUnit.get_target_distance(mode=1)`

The method calls `tx_pulse_rx_echo()`, waits 50 ms, then converts the pulse width to a distance.

- Mode `1` (default) returns millimeters. Mode `2` returns centimeters. Other modes return `None`.
- Both timeout codes produce `-1` mm in mode `1` or `-0.1` cm in mode `2`. Treat a negative distance as a timeout.
- If `tx_pulse_rx_echo()` returns `None` after an exception, modes `1` and `2` raise `TypeError`.
