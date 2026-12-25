# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

"""Host-side Unit LCD Plus I2C protocol checks. Run with CPython."""

import sys
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


class FakeI2C:
    def __init__(self):
        self.calls = []
        self.response = b""
        self.write_count = None
        self.addresses = [0x3E]

    def scan(self):
        self.calls.append(("scan",))
        return self.addresses

    def readfrom_mem(self, address, command, length):
        self.calls.append(("read", address, command, length))
        if isinstance(self.response, OSError):
            raise self.response
        return self.response

    def writeto(self, address, data):
        self.calls.append(("write", address, data))
        return len(data) if self.write_count is None else self.write_count


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "m5stack/libs"))
machine = types.ModuleType("machine")
machine.I2C = FakeI2C
m5 = types.ModuleType("M5")
m5.addDisplay = Mock()
with patch.dict(sys.modules, {"M5": m5, "machine": machine}):
    from unit import _attrs
    from unit.lcd_plus import LCDPlusUnit


class LCDPlusUnitTests(unittest.TestCase):
    def setUp(self):
        m5.addDisplay.reset_mock(side_effect=True)
        self.i2c = FakeI2C()
        self.lcd = LCDPlusUnit(self.i2c)
        self.init_calls = self.i2c.calls[:]
        self.i2c.calls.clear()

    def test_display_and_export(self):
        self.assertEqual(_attrs["LCDPlusUnit"], "lcd_plus")
        m5.addDisplay.assert_called_once_with(self.i2c, 0x3E, {"unit_lcd": True})
        self.assertIs(self.lcd.display, m5.addDisplay.return_value)
        self.assertEqual(self.init_calls, [("scan",), ("write", 0x3E, b"\x3a\x00")])

    def test_custom_address_is_shared(self):
        for address in (0x08, 0x77):
            with self.subTest(address=address):
                self.i2c.addresses = [address]
                lcd = LCDPlusUnit(self.i2c, address)
                m5.addDisplay.assert_called_with(self.i2c, address, {"unit_lcd": True})
                self.i2c.response = b"\x01\xf4"
                self.assertEqual(lcd.get_long_press_ms(), 500)
                self.assertEqual(
                    self.i2c.calls[-2:],
                    [("write", address, b"\x3a\x00"), ("read", address, 0xB4, 2)],
                )

    def test_invalid_constructor_arguments_do_not_access_hardware(self):
        m5.addDisplay.reset_mock()
        with self.assertRaises(TypeError):
            LCDPlusUnit(object())
        for address, error in ((True, TypeError), (0x07, ValueError), (0x78, ValueError)):
            with self.subTest(address=address), self.assertRaises(error):
                LCDPlusUnit(self.i2c, address)
        m5.addDisplay.assert_not_called()
        self.assertEqual(self.i2c.calls, [])

    def test_missing_address_does_not_initialize_display(self):
        m5.addDisplay.reset_mock()
        self.i2c.addresses = [0x3E]
        with self.assertRaisesRegex(ValueError, "0x3f.*not found"):
            LCDPlusUnit(self.i2c, 0x3F)
        self.assertEqual(self.i2c.calls, [("scan",)])
        m5.addDisplay.assert_not_called()

    def test_scan_failure_propagates_before_display_setup(self):
        m5.addDisplay.reset_mock()
        with patch.object(self.i2c, "scan", side_effect=OSError("I2C timeout")):
            with self.assertRaisesRegex(OSError, "I2C timeout"):
                LCDPlusUnit(self.i2c)
        self.assertEqual(self.i2c.calls, [])
        m5.addDisplay.assert_not_called()

    def test_display_initialization_error_propagates(self):
        m5.addDisplay.side_effect = OSError("display unavailable")
        with self.assertRaisesRegex(OSError, "display unavailable"):
            LCDPlusUnit(self.i2c)

    def test_color_byte_order_write_error_propagates(self):
        self.i2c.write_count = 1
        with self.assertRaisesRegex(OSError, "incomplete"):
            LCDPlusUnit(self.i2c)

    def test_encoder_snapshot(self):
        self.i2c.response = b"\x87\x40\xff\xff\xff\xfe\xff\xff"
        self.assertEqual(
            self.lcd.read_encoder_state(),
            {
                "position": -2,
                "button_pressed": True,
                "button_long_pressed": True,
                "pending_count": 64,
                "dropped_count": 65535,
                "overflow": True,
            },
        )
        self.assertEqual(self.i2c.calls, [("read", 0x3E, 0xB0, 8)])

    def test_get_encoder_position_reads_one_signed_count(self):
        self.i2c.response = b"\x87\x40\xff\xff\xff\xfe\xff\xff"
        self.assertEqual(self.lcd.get_encoder_position(), -2)
        self.assertEqual(self.i2c.calls, [("read", 0x3E, 0xB0, 8)])

    def test_empty_event_is_identified_by_type(self):
        self.i2c.response = b"\x00\x00\xff\xff\x00\x00\x00\x00\x00\x08"
        self.assertIsNone(self.lcd.peek_event())
        self.assertIsNone(self.lcd.read_event())
        self.assertEqual(self.i2c.calls, [("read", 0x3E, 0xB1, 10)] * 2)

    def test_peek_and_explicit_ack_at_sequence_wrap(self):
        self.i2c.response = b"\x01\x04\xff\xff\xff\xff\xff\xff\xff\xf6"
        expected = {
            "type": LCDPlusUnit.EVENT_ROTATE,
            "flags": 4,
            "sequence": 65535,
            "delta": -1,
            "position": -10,
        }
        self.assertEqual(self.lcd.peek_event(), expected)
        self.assertEqual(self.lcd.peek_event(), expected)
        self.assertEqual(self.i2c.calls, [("read", 0x3E, 0xB1, 10)] * 2)
        self.assertIsNone(self.lcd.acknowledge_event(65535))
        self.assertEqual(self.i2c.calls[-1], ("write", 0x3E, b"\xb2\xff\xff"))

        self.i2c.response = b"\x02\x05\x00\x00\x00\x00\xff\xff\xff\xf6"
        event = self.lcd.peek_event()
        self.assertEqual((event["type"], event["sequence"]), (LCDPlusUnit.EVENT_PRESS, 0))
        self.assertIsNone(self.lcd.acknowledge_event(event["sequence"]))
        self.assertEqual(self.i2c.calls[-1], ("write", 0x3E, b"\xb2\x00\x00"))

    def test_read_event_returns_action_and_acknowledges_sequence(self):
        self.i2c.response = b"\x01\x04\xff\xff\xff\xff\xff\xff\xff\xf6"
        self.assertEqual(
            self.lcd.read_event(),
            {"type": LCDPlusUnit.EVENT_ROTATE, "delta": -1, "position": -10},
        )
        self.i2c.response = b"\x06\x04\x00\x00\x00\x00\xff\xff\xff\xf6"
        self.assertEqual(
            self.lcd.read_event(),
            {"type": LCDPlusUnit.EVENT_DOUBLE_CLICK, "delta": 0, "position": -10},
        )
        self.assertEqual(
            self.i2c.calls,
            [
                ("read", 0x3E, 0xB1, 10),
                ("write", 0x3E, b"\xb2\xff\xff"),
                ("read", 0x3E, 0xB1, 10),
                ("write", 0x3E, b"\xb2\x00\x00"),
            ],
        )

    def test_read_event_raises_if_acknowledgment_is_incomplete(self):
        self.i2c.response = b"\x04\x04\x00\x09\x00\x00\x00\x00\x00\x00"
        self.i2c.write_count = 2
        with self.assertRaisesRegex(OSError, "incomplete"):
            self.lcd.read_event()
        self.assertEqual(
            self.i2c.calls, [("read", 0x3E, 0xB1, 10), ("write", 0x3E, b"\xb2\x00\x09")]
        )

    def test_signed_position_boundary_frames(self):
        self.assertIsNone(self.lcd.set_encoder_position(-2147483648))
        self.assertIsNone(self.lcd.set_encoder_position(2147483647))
        self.assertEqual(
            self.i2c.calls,
            [("write", 0x3E, b"\xb3\x80\x00\x00\x00"), ("write", 0x3E, b"\xb3\x7f\xff\xff\xff")],
        )

    def test_long_press_range_and_readback(self):
        self.i2c.response = b"\x01\xf4"
        self.assertEqual(self.lcd.get_long_press_ms(), 500)
        self.assertIsNone(self.lcd.set_long_press_ms(500))
        self.i2c.response = b"\x13\x88"
        self.assertIsNone(self.lcd.set_long_press_ms(5000))
        self.assertEqual(
            self.i2c.calls,
            [
                ("read", 0x3E, 0xB4, 2),
                ("write", 0x3E, b"\xb5\x01\xf4"),
                ("read", 0x3E, 0xB4, 2),
                ("write", 0x3E, b"\xb5\x13\x88"),
                ("read", 0x3E, 0xB4, 2),
            ],
        )

    def test_invalid_arguments_do_not_send_commands(self):
        for method, args in (
            (self.lcd.acknowledge_event, (-1, 65536)),
            (self.lcd.set_encoder_position, (-2147483649, 2147483648)),
            (self.lcd.set_long_press_ms, (499, 5001)),
        ):
            for value, error in (
                (False, TypeError),
                (1.0, TypeError),
                (args[0], ValueError),
                (args[1], ValueError),
            ):
                with self.subTest(method=method.__name__, value=value), self.assertRaises(error):
                    method(value)
        self.assertEqual(self.i2c.calls, [])

    def test_read_failure_never_sends_ack(self):
        self.i2c.response = b"\x01"
        with self.assertRaisesRegex(OSError, "incomplete"):
            self.lcd.read_event()
        self.i2c.response = OSError("I2C timeout")
        with self.assertRaisesRegex(OSError, "I2C timeout"):
            self.lcd.read_encoder_state()
        self.assertEqual(self.i2c.calls, [("read", 0x3E, 0xB1, 10), ("read", 0x3E, 0xB0, 8)])

    def test_incomplete_write_skips_readback(self):
        self.i2c.write_count = 2
        with self.assertRaisesRegex(OSError, "incomplete"):
            self.lcd.set_long_press_ms(1000)
        self.assertEqual(self.i2c.calls, [("write", 0x3E, b"\xb5\x03\xe8")])

    def test_wrong_readback_raises(self):
        self.i2c.response = b"\x01\xf4"
        with self.assertRaisesRegex(OSError, "verification failed"):
            self.lcd.set_long_press_ms(1000)


if __name__ == "__main__":
    unittest.main()
