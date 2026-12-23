# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import struct
from machine import I2C

from .lcd import LCDUnit


_SET_BYTESWAP = 0x3A
_READ_ENCODER_STATE = 0xB0
_PEEK_EVENT = 0xB1
_ACKNOWLEDGE_EVENT = 0xB2
_SET_ENCODER_POSITION = 0xB3
_READ_BUTTON_CONFIG = 0xB4
_SET_BUTTON_CONFIG = 0xB5


class LCDPlusUnit:
    """Initialize Unit LCD Plus.

    Call ``M5.begin()`` before creating the Unit. Initialization resets the
    encoder position to zero, clears pending events and restores the
    500 ms long-press time.

    :param i2c: Hardware I2C bus connected to the Unit. Use up to 400 kHz.
    :type i2c: machine.I2C
    :param int address: 7-bit I2C address, from 0x08 to 0x77. Defaults to 0x3E.

    UiFlow2 Code Block:

        |init.png|

    MicroPython Code Block:

        .. code-block:: python

            import M5
            from hardware import I2C, Pin
            from unit import LCDPlusUnit

            M5.begin()
            i2c0 = I2C(0, scl=Pin(1), sda=Pin(2), freq=100000)
            lcd_0 = LCDPlusUnit(i2c0, 0x3E)
    """

    #: The knob was turned.
    EVENT_ROTATE = 1
    #: The button was pressed.
    EVENT_PRESS = 2
    #: The button was released.
    EVENT_RELEASE = 3
    #: A single click was confirmed after the double-click window.
    EVENT_SINGLE_CLICK = 4
    #: The press reached the configured long-press threshold.
    EVENT_LONG_PRESS = 5
    #: A double click was confirmed.
    EVENT_DOUBLE_CLICK = 6

    def __init__(self, i2c: I2C, address: int = 0x3E) -> None:
        # LCDUnit passes the native I2C object to the display binding.
        if type(i2c) is not I2C:
            raise TypeError("i2c must be a hardware I2C instance")
        self._check_int(address, "address", 0x08, 0x77)
        self._i2c = i2c
        if address not in self._i2c.scan():
            raise ValueError(f"Unit LCD Plus ({hex(address)}) not found on the bus")
        self._address = address
        self._display = LCDUnit(i2c, address)
        # Match the display driver's high-byte-first color encoding.
        self._write(bytes((_SET_BYTESWAP, 0)))

    @property
    def display(self):
        """Get the :ref:`Display <hardware.Display>` object for Unit LCD Plus.

        Use ``lcd_0.display`` as the target for Widgets. The screen uses RGB565
        and Widgets accepts colors in ``0xRRGGBB`` format.

        :rtype: Display

        MicroPython Code Block:

            .. code-block:: python

                from M5 import Widgets

                Widgets.fillScreen(0x222222, lcd_0.display)
                label0 = Widgets.Label(
                    "LCD", 48, 109, 1.0, 0xFFFFFF, 0x222222,
                    Widgets.FONTS.DejaVu18, parent=lcd_0.display
                )
        """
        return self._display

    def get_encoder_position(self) -> int:
        """Get the current rotary encoder position.

        :returns: Signed 32-bit count from -2147483648 to 2147483647. Each detent changes the position by two counts.
        :rtype: int

        UiFlow2 Code Block:

            |get_encoder_position.png|

        MicroPython Code Block:

            .. code-block:: python

                position = lcd_0.get_encoder_position()
        """
        return self.read_encoder_state()["position"]

    def set_encoder_position(self, position: int) -> None:
        """Set the encoder position.

        Setting the position clears unread events and overflow statistics
        and cancels any pending single click.

        :param int position: New count, from -2147483648 to 2147483647.

        UiFlow2 Code Block:

            |set_encoder_position.png|

        MicroPython Code Block:

            .. code-block:: python

                lcd_0.set_encoder_position(0)
        """
        self._check_int(position, "position", -2147483648, 2147483647)
        self._write(struct.pack(">Bi", _SET_ENCODER_POSITION, position))

    def read_event(self) -> dict | None:
        """Read the next encoder or button event.

        Each call consumes one event in the order it occurred. Save the
        result before checking the event type.

        :returns: An event dictionary or ``None`` if there are no events. ``type`` is an ``EVENT_*`` constant, ``delta`` is the change in the count (zero for button events) and ``position`` is the count at the time of the event.
        :rtype: dict or None

        UiFlow2 Code Block:

            |read_event.png|

        MicroPython Code Block:

            .. code-block:: python

                event = lcd_0.read_event()
                if event is not None and event["type"] == LCDPlusUnit.EVENT_SINGLE_CLICK:
                    lcd_0.set_encoder_position(0)
        """
        event = self.peek_event()
        if event is None:
            return None
        self.acknowledge_event(event.pop("sequence"))
        del event["flags"]
        return event

    def get_long_press_ms(self) -> int:
        """Get the configured long-press threshold.

        :returns: Threshold in milliseconds, from 500 to 5000. The startup value is 500 ms.
        :rtype: int

        UiFlow2 Code Block:

            |get_long_press_ms.png|

        MicroPython Code Block:

            .. code-block:: python

                hold_ms = lcd_0.get_long_press_ms()
        """
        return struct.unpack(">H", self._read(_READ_BUTTON_CONFIG, 2))[0]

    def set_long_press_ms(self, ms: int) -> None:
        """Set the long-press time.

        The driver reads back the setting to verify it. The new time applies
        from the next press until the Unit resets.

        :param int ms: Threshold in milliseconds, from 500 to 5000.

        UiFlow2 Code Block:

            |set_long_press_ms.png|

        MicroPython Code Block:

            .. code-block:: python

                lcd_0.set_long_press_ms(1000)
        """
        self._check_int(ms, "ms", 500, 5000)
        self._write(struct.pack(">BH", _SET_BUTTON_CONFIG, ms))
        if self.get_long_press_ms() != ms:
            raise OSError("LCD Plus long-press threshold verification failed")

    def read_encoder_state(self) -> dict:
        """Read a snapshot of the encoder state.

        :returns: A dictionary with ``position`` (signed 32-bit edge count, two counts per detent), ``button_pressed`` and ``button_long_pressed`` (bool), ``pending_count`` (0 to 64), ``dropped_count`` (0 to 65535) and ``overflow`` (bool).
        :rtype: dict
        :raises OSError: The state could not be read.

        MicroPython Code Block:

            .. code-block:: python

                state = lcd_0.read_encoder_state()
                print(state["position"], state["button_pressed"])
        """
        flags, pending_count, position, dropped_count = struct.unpack(
            ">BBiH", self._read(_READ_ENCODER_STATE, 8)
        )
        return {
            "position": position,
            "button_pressed": bool(flags & 0x01),
            "button_long_pressed": bool(flags & 0x02),
            "pending_count": pending_count,
            "dropped_count": dropped_count,
            "overflow": bool(flags & 0x80),
        }

    def peek_event(self) -> dict | None:
        """Read the next encoder or button event and leave it in the queue.

        :returns: ``None`` when the queue is empty. Otherwise, a dictionary with ``type`` (an event constant), ``flags`` (8-bit mask for pressed, long-pressed, event pending and overflow in bits 0, 1, 2 and 7), ``sequence`` (0 to 65535), ``delta`` (signed edge count, zero for button events) and ``position`` (signed 32-bit edge count).
        :rtype: dict or None
        :raises OSError: The event could not be read.

        MicroPython Code Block:

            .. code-block:: python

                event = lcd_0.peek_event()
                if event is not None:
                    print(event["type"], event["sequence"])
        """
        event_type, flags, sequence, delta, position = struct.unpack(
            ">BBHhi", self._read(_PEEK_EVENT, 10)
        )
        if event_type == 0:
            return None
        return {
            "type": event_type,
            "flags": flags,
            "sequence": sequence,
            "delta": delta,
            "position": position,
        }

    def acknowledge_event(self, sequence: int) -> None:
        """Acknowledge the event after processing it.

        The Unit removes the event only when the sequence matches the queue head.

        :param int sequence: Sequence returned by ``peek_event()``, from 0 to 65535.
        :returns: None.
        :raises TypeError: The sequence is not an integer.
        :raises ValueError: The sequence is outside the supported range.
        :raises OSError: The command could not be sent.

        MicroPython Code Block:

            .. code-block:: python

                event = lcd_0.peek_event()
                if event is not None:
                    lcd_0.acknowledge_event(event["sequence"])
        """
        self._check_int(sequence, "sequence", 0, 65535)
        self._write(struct.pack(">BH", _ACKNOWLEDGE_EVENT, sequence))

    @staticmethod
    def _check_int(value, name, minimum, maximum):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if not minimum <= value <= maximum:
            raise ValueError(f"{name} must be between {minimum} and {maximum}")

    def _read(self, command, length):
        # Send the one-byte command and read its response with a repeated START.
        data = self._i2c.readfrom_mem(self._address, command, length)
        if len(data) != length:
            raise OSError("LCD Plus response was incomplete")
        return data

    def _write(self, data):
        if self._i2c.writeto(self._address, data) != len(data):
            raise OSError("LCD Plus command was incomplete")
