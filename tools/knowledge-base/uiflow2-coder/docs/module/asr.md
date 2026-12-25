
# ASR Module

This is the driver library of ASR Module.

Support the following products:

ASRModule

## MicroPython Example

#### ASR Example

This example shows how to use Module ASR to get the current command word, command number, and trigger an event when you say hello to do something you want to do.

```python
import os, sys, io
import M5
from M5 import *
import m5ui
import lvgl as lv
from module import ASRModule
import time

page0 = None
label0 = None
label1 = None
label2 = None
module_asr_0 = None

def module_asr_0_hello_event(args):
    global page0, label0, label1, label2, module_asr_0
    module_asr_0.send_message(0x5A)

def setup():
    global page0, label0, label1, label2, module_asr_0

    M5.begin()
    Widgets.setRotation(0)
    m5ui.init()
    page0 = m5ui.M5Page(bg_c=0xFFFFFF)
    label0 = m5ui.M5Label(
        "label0",
        x=1,
        y=69,
        text_c=0x000000,
        bg_c=0xFFFFFF,
        bg_opa=0,
        font=lv.font_montserrat_14,
        parent=page0,
    )
    label1 = m5ui.M5Label(
        "label1",
        x=1,
        y=103,
        text_c=0x000000,
        bg_c=0xFFFFFF,
        bg_opa=0,
        font=lv.font_montserrat_14,
        parent=page0,
    )
    label2 = m5ui.M5Label(
        "label2",
        x=1,
        y=138,
        text_c=0x000000,
        bg_c=0xFFFFFF,
        bg_opa=0,
        font=lv.font_montserrat_14,
        parent=page0,
    )

    page0.screen_load()
    module_asr_0 = ASRModule(2, tx=27, rx=34)
    module_asr_0.add_command_word(
        module_asr_0.search_command_num("hello"), "hello", module_asr_0_hello_event
    )

def loop():
    global page0, label0, label1, label2, module_asr_0
    M5.update()
    label0.set_text(str((str("Is Receive:") + str((module_asr_0.get_received_status())))))
    label1.set_text(str((str("Command Num:") + str((module_asr_0.get_current_command_num())))))
    label2.set_text(str((str("Command Word:") + str((module_asr_0.get_current_command_word())))))
    time.sleep(1)

if __name__ == "__main__":
    try:
        setup()
        while True:
            loop()
    except (Exception, KeyboardInterrupt) as e:
        try:
            m5ui.deinit()
            from utility import print_error_msg

            print_error_msg(e)
        except ImportError:
            print("please update to latest firmware")
```

## **API**

#### ASRModule

## `ASRModule`
Voice recognition hardware module.

The UART is fixed at 115200 baud, 8 data bits, no parity, and 1 stop bit.

- Parameter `id` (`int`): UART peripheral ID (0, 1, or 2). Defaults to 1.
- Parameter `tx` (`int`): TX GPIO pin number.
- Parameter `rx` (`int`): RX GPIO pin number.
- Parameter `verbose` (`bool`): Enable verbose output. Default is False.

```python
from module import ASRModule

# Core2 uses UART2 with RX on GPIO34 and TX on GPIO27.
asr = ASRModule(id=2, tx=27, rx=34)
```
