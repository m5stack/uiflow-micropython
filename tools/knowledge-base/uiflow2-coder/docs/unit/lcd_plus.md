# LCD Plus Unit

Unit LCD Plus (U242) is a 135 × 240 color LCD with a push-button rotary encoder.
The display and encoder share the same I2C bus.

Support the following products:

    LCDPlusUnit

## MicroPython Example

#### Read the Encoder and Button

This example uses `Widgets.Label` to display the encoder position, event delta
and event type on Unit LCD Plus.

```python
import os, sys, io
import M5
from M5 import *
from unit import LCDPlusUnit
from hardware import Pin
from hardware import I2C

label0 = None
title0 = None
label1 = None
label2 = None
i2c0 = None
lcdplus_0 = None

position = None
delta = None
type2 = None

def get_lcdplus_0_event(arg):
    global label0, title0, label1, label2, i2c0, lcdplus_0, position, delta, type2
    if arg is not None:
        position = arg.get("position", 0)
        delta = arg.get("delta", 0)
        type2 = arg.get("type", 0)
        label0.setText(str((str("pos:") + str(position))))
        label1.setText(str((str("delta:") + str(delta))))
        label2.setText(str((str("type:") + str(type2))))

def setup():
    global label0, title0, label1, label2, i2c0, lcdplus_0, position, delta, type2

    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0x222222)

    i2c0 = I2C(0, scl=Pin(1), sda=Pin(2), freq=400000)
    lcdplus_0 = LCDPlusUnit(i2c0, 0x3E)
    lcdplus_0_dis = lcdplus_0.display
    Widgets.fillScreen(0x000000, lcdplus_0_dis)
    label0 = Widgets.Label(
        "label0", 1, 54, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.Montserrat18, lcdplus_0_dis
    )
    title0 = Widgets.Title(
        "LCD Plus", 3, 0xFFFFFF, 0x0000FF, Widgets.FONTS.Montserrat18, lcdplus_0_dis
    )
    label1 = Widgets.Label(
        "label1", 2, 106, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.Montserrat18, lcdplus_0_dis
    )
    label2 = Widgets.Label(
        "label2", 1, 159, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.Montserrat18, lcdplus_0_dis
    )

def loop():
    global label0, title0, label1, label2, i2c0, lcdplus_0, position, delta, type2
    M5.update()
    get_lcdplus_0_event(lcdplus_0.read_event())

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

Example output:

    The Unit displays the encoder position (`pos`), the event delta
    (`delta`) and the event type (`type`).

## API

#### LCDPlusUnit

## `LCDPlusUnit`
Initialize Unit LCD Plus.

Call `M5.begin()` before creating the Unit. Initialization resets the
encoder position to zero, clears pending events and restores the
500 ms long-press time.

- Parameter `i2c`: Hardware I2C bus connected to the Unit. Use up to 400 kHz.
- Type of `i2c`: machine.I2C
- Parameter `address` (`int`): 7-bit I2C address, from 0x08 to 0x77. Defaults to 0x3E.

```python
import M5
from hardware import I2C, Pin
from unit import LCDPlusUnit

M5.begin()
i2c0 = I2C(0, scl=Pin(1), sda=Pin(2), freq=100000)
lcd_0 = LCDPlusUnit(i2c0, 0x3E)
```

### `display`
Get the `Display <hardware.Display>` object for Unit LCD Plus.

Use `lcd_0.display` as the target for Widgets. The screen uses RGB565
and Widgets accepts colors in `0xRRGGBB` format.

- Return type: Display

```python
from M5 import Widgets

Widgets.fillScreen(0x222222, lcd_0.display)
label0 = Widgets.Label(
    "LCD", 48, 109, 1.0, 0xFFFFFF, 0x222222,
    Widgets.FONTS.DejaVu18, parent=lcd_0.display
)
```

### `get_encoder_position`
Get the current rotary encoder position.

- Returns: Signed 32-bit count from -2147483648 to 2147483647. Each detent changes the position by two counts.
- Return type: int

```python
position = lcd_0.get_encoder_position()
```

### `set_encoder_position`
Set the encoder position.

Setting the position clears unread events and overflow statistics
and cancels any pending single click.

- Parameter `position` (`int`): New count, from -2147483648 to 2147483647.

```python
lcd_0.set_encoder_position(0)
```

### `read_event`
Read the next encoder or button event.

Each call consumes one event in the order it occurred. Save the
result before checking the event type.

- Returns: An event dictionary or `None` if there are no events. `type` is an `EVENT_*` constant, `delta` is the change in the count (zero for button events) and `position` is the count at the time of the event.
- Return type: dict or None

```python
event = lcd_0.read_event()
if event is not None and event["type"] == LCDPlusUnit.EVENT_SINGLE_CLICK:
    lcd_0.set_encoder_position(0)
```

### `get_long_press_ms`
Get the configured long-press threshold.

- Returns: Threshold in milliseconds, from 500 to 5000. The startup value is 500 ms.
- Return type: int

```python
hold_ms = lcd_0.get_long_press_ms()
```

### `set_long_press_ms`
Set the long-press time.

The driver reads back the setting to verify it. The new time applies
from the next press until the Unit resets.

- Parameter `ms` (`int`): Threshold in milliseconds, from 500 to 5000.

```python
lcd_0.set_long_press_ms(1000)
```

### `read_encoder_state`
Read a snapshot of the encoder state.

- Returns: A dictionary with `position` (signed 32-bit edge count, two counts per detent), `button_pressed` and `button_long_pressed` (bool), `pending_count` (0 to 64), `dropped_count` (0 to 65535) and `overflow` (bool).
- Return type: dict

```python
state = lcd_0.read_encoder_state()
print(state["position"], state["button_pressed"])
```

### `peek_event`
Read the next encoder or button event and leave it in the queue.

- Returns: `None` when the queue is empty. Otherwise, a dictionary with `type` (an event constant), `flags` (8-bit mask for pressed, long-pressed, event pending and overflow in bits 0, 1, 2 and 7), `sequence` (0 to 65535), `delta` (signed edge count, zero for button events) and `position` (signed 32-bit edge count).
- Return type: dict or None

```python
event = lcd_0.peek_event()
if event is not None:
    print(event["type"], event["sequence"])
```

### `acknowledge_event`
Acknowledge the event after processing it.

The Unit removes the event only when the sequence matches the queue head.

- Parameter `sequence` (`int`): Sequence returned by `peek_event()`, from 0 to 65535.
- Returns: None.

```python
event = lcd_0.peek_event()
if event is not None:
    lcd_0.acknowledge_event(event["sequence"])
```
