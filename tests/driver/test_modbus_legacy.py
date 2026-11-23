# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

"""Host regression tests: python3 -m unittest discover -s tests/driver -v."""

from contextlib import contextmanager, ExitStack
import importlib
from pathlib import Path
import struct
import sys
import time
import types
import unittest
from unittest.mock import patch


LIBS = Path(__file__).resolve().parents[2] / "m5stack/libs"


class Clock:
    def __init__(self):
        self.now = 0

    def ticks_ms(self):
        return self.now % (1 << 30)

    def ticks_diff(self, end, start):
        return ((end - start + (1 << 29)) % (1 << 30)) - (1 << 29)

    def sleep_ms(self, duration):
        self.now += duration


class UART:
    latest = None

    def __init__(self, uart_id, **kwargs):
        UART.latest = self
        self.uart_id, self.kwargs = uart_id, kwargs
        self.response = b""
        self.rx = bytearray()
        self.writes = []
        self.flushes = 0
        self.closed = False
        self.clock = None
        self.gap = 0
        self.ready = 0

    def any(self):
        if self.clock is not None and self.clock.now < self.ready:
            return 0
        return len(self.rx)

    def read(self, count=None):
        if not self.any():
            return None
        count = len(self.rx) if count is None else count
        result = self.rx[:count]
        del self.rx[:count]
        if self.clock is not None:
            self.ready = self.clock.now + self.gap
        return bytes(result)

    def write(self, data):
        self.writes.append(bytes(data))
        if self.response is not None:
            self.rx.extend(self.response)
        return len(data)

    def flush(self):
        self.flushes += 1

    def readline(self):
        return self.read()

    def deinit(self):
        self.closed = True


class Pin:
    OUT = 1

    def __init__(self, number, mode):
        self.number = number
        self.values = []

    def __call__(self, value):
        self.values.append(value)


@contextmanager
def driver_imports():
    machine = types.ModuleType("machine")
    machine.UART, machine.Pin = UART, Pin
    paths = [str(LIBS / "modbus"), str(LIBS), *sys.path]
    with ExitStack() as stack:
        stack.enter_context(patch.object(sys, "path", paths))
        stack.enter_context(patch.dict(sys.path_importer_cache))
        stack.enter_context(patch.dict(sys.modules, {"machine": machine}))
        # Load fresh packages so the mocks never become attributes of a cached parent.
        for name in tuple(sys.modules):
            if name.partition(".")[0] in ("driver", "module", "modbus"):
                del sys.modules[name]
        yield


def frame(payload):
    # Independent protocol CRC for test vectors; no production helper is used.
    crc = 0xFFFF
    for value in payload:
        crc ^= value
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return bytes(payload) + struct.pack("<H", crc)


class LegacySerialTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with driver_imports():
            cls.serial = importlib.import_module("driver.modbus.master.uSerial").uSerial

    def setUp(self):
        self.clock = Clock()
        for name in ("ticks_ms", "ticks_diff", "sleep_ms"):
            context = patch.object(time, name, getattr(self.clock, name), create=True)
            context.start()
            self.addCleanup(context.stop)
        self.client = self.serial(2, 13, 7)
        self.uart = self.client._mdbus_uart
        self.uart.clock = self.clock

    def respond(self, payload):
        self.uart.response = frame(bytes.fromhex(payload))

    def test_driver_imports_restore_modules_and_path(self):
        with driver_imports():
            import machine
            import modbus

            before = sys.path[:]
            with driver_imports():
                importlib.import_module("driver.modbus.master.uSerial")
            from modbus import ModbusRTUMaster

            self.assertIs(ModbusRTUMaster, modbus.ModbusRTUMaster)
            self.assertIs(sys.modules["machine"], machine)
            self.assertEqual(sys.path, before)

    def test_constructor_and_legacy_bit_padding(self):
        self.assertEqual(self.uart.uart_id, 2)
        self.assertEqual(self.uart.kwargs["tx"], 13)
        self.assertEqual(self.uart.kwargs["timeout_char"], 10)
        self.respond("01 01 01 05")
        self.assertEqual(self.client.read_coils(1, 0, 3), [True, False, True] + [False] * 5)
        self.assertEqual(self.uart.writes[-1], bytes.fromhex("01 01 00 00 00 03 7c 0b"))

    def test_discrete_inputs(self):
        self.respond("01 02 01 80")
        self.assertEqual(self.client.read_discrete_inputs(1, 7, 8), [False] * 7 + [True])
        self.assertEqual(self.uart.writes[-1], frame(bytes.fromhex("01 02 00 07 00 08")))

    def test_register_signedness_and_keyword_arguments(self):
        self.respond("01 03 04 ff ff 80 00")
        self.assertEqual(
            self.client.read_holding_registers(slave_addr=1, starting_addr=0, register_qty=2),
            [-1, -32768],
        )
        self.respond("01 04 04 ff ff 80 00")
        self.assertEqual(self.client.read_input_registers(1, 0, 2, signed=False), [65535, 32768])

    def test_single_coil_on_and_off_are_success(self):
        for value in (0x0000, 0xFF00):
            with self.subTest(value=value):
                self.uart.response = frame(struct.pack(">BBHH", 1, 5, 2, value))
                self.assertIs(self.client.write_single_coil(1, 2, value), True)
                self.assertEqual(self.uart.writes[-1], self.uart.response)

    def test_single_register_boolean_result_and_signedness(self):
        self.respond("01 06 00 02 ff ff")
        self.assertIs(self.client.write_single_register(1, 2, -1), True)
        self.assertIs(self.client.write_single_register(1, 2, 65535, signed=False), True)
        self.assertIs(self.client.write_single_register(1, 3, -1), False)

    def test_multiple_coils_byte_counts(self):
        for count in (1, 8, 9, 16):
            with self.subTest(count=count):
                self.uart.response = frame(struct.pack(">BBHH", 1, 15, 4, count))
                self.assertIs(self.client.write_multiple_coils(1, 4, [True] * count), True)
                request = self.uart.writes[-1]
                self.assertEqual(request[6], (count + 7) // 8)
                self.assertEqual(len(request), 9 + (count + 7) // 8)

    def test_multiple_registers_and_mismatched_ack(self):
        self.respond("01 10 00 04 00 02")
        self.assertIs(self.client.write_multiple_registers(1, 4, [-1, -32768]), True)
        self.assertEqual(self.uart.writes[-1][7:11], bytes.fromhex("ff ff 80 00"))
        self.assertIs(
            self.client.write_multiple_registers(1, 4, [65535, 32768], signed=False),
            True,
        )
        self.respond("01 10 00 04 00 01")
        self.assertIs(self.client.write_multiple_registers(1, 4, [1, 2]), False)

    def test_all_timeout_results_are_none(self):
        operations = [
            ("read_coils", (1, 0, 1)),
            ("read_discrete_inputs", (1, 0, 1)),
            ("read_holding_registers", (1, 0, 1)),
            ("read_input_registers", (1, 0, 1)),
            ("write_single_coil", (1, 0, 0)),
            ("write_single_register", (1, 0, 0)),
            ("write_multiple_coils", (1, 0, [True])),
            ("write_multiple_registers", (1, 0, [1])),
        ]
        for name, args in operations:
            with self.subTest(operation=name):
                self.assertIsNone(getattr(self.client, name)(*args, timeout=3))

    def test_fragmented_reply_and_tick_rollover(self):
        self.clock.now = (1 << 30) - 3
        self.uart.gap = 2
        self.respond("01 03 02 00 2a")
        self.assertEqual(self.client.read_holding_registers(1, 0, 1, timeout=20), [42])

    def test_bad_crc_exception_and_wrong_slave(self):
        self.uart.response = bytes.fromhex("01 03 02 00 2a 00 00")
        with self.assertRaisesRegex(OSError, "CRC"):
            self.client.read_holding_registers(1, 0, 1)
        self.respond("01 83 02")
        with self.assertRaisesRegex(ValueError, "exception code: 2"):
            self.client.read_holding_registers(1, 0, 1)
        self.respond("02 03 02 00 2a")
        with self.assertRaisesRegex(ValueError, "slave address"):
            self.client.read_holding_registers(1, 0, 1)

    def test_wrong_function_length_and_partial_reply(self):
        self.respond("01 04 02 00 2a")
        with self.assertRaisesRegex(ValueError, "function code"):
            self.client.read_holding_registers(1, 0, 1)
        self.respond("01 03 04 00 2a 00 2b")
        with self.assertRaisesRegex(ValueError, "byte count"):
            self.client.read_holding_registers(1, 0, 1)
        self.uart.response = b"\x01"
        with self.assertRaisesRegex(OSError, "incomplete"):
            self.client.read_holding_registers(1, 0, 1, timeout=3)

    def test_direction_pin_and_close(self):
        client = self.serial(2, 13, 7, ctrl_pin=25)
        client._mdbus_uart.response = frame(bytes.fromhex("01 06 00 00 00 01"))
        self.assertIs(client.write_single_register(1, 0, 1), True)
        self.assertEqual(client._ctrlPin.values, [1, 0])
        client.close()
        self.assertTrue(client._mdbus_uart.closed)

    def test_direction_returns_to_receive_on_write_error(self):
        client = self.serial(2, 13, 7, ctrl_pin=25)
        with patch.object(client._mdbus_uart, "write", side_effect=OSError("UART failed")):
            with self.assertRaises(OSError):
                client.write_single_register(1, 0, 1)
        self.assertEqual(client._ctrlPin.values, [1, 0])

    def test_incomplete_uart_write_raises_instead_of_timing_out(self):
        for pin in (None, 25):
            for written in (None, 0, 1, 7):
                with self.subTest(pin=pin, written=written):
                    client = self.serial(2, 13, 7, ctrl_pin=pin)
                    uart = client._mdbus_uart
                    with patch.object(uart, "write", return_value=written) as write:
                        with self.assertRaisesRegex(OSError, "incomplete UART write"):
                            client.write_single_register(1, 0, 1, timeout=3)
                    write.assert_called_once_with(frame(bytes.fromhex("01 06 00 00 00 01")))
                    self.assertEqual(uart.flushes, 1 if written else 0)
                    if pin is not None:
                        self.assertEqual(client._ctrlPin.values, [1, 0])

    def test_direction_returns_to_receive_on_flush_error(self):
        client = self.serial(2, 13, 7, ctrl_pin=25)
        with patch.object(client._mdbus_uart, "flush", side_effect=OSError("flush failed")):
            with self.assertRaisesRegex(OSError, "flush failed"):
                client.write_single_register(1, 0, 1)
        self.assertEqual(client._ctrlPin.values, [1, 0])

    def test_invalid_quantities_do_not_transmit(self):
        for method, args in [
            (self.client.read_coils, (1, 0, 0)),
            (self.client.read_discrete_inputs, (1, 0, 2001)),
            (self.client.read_holding_registers, (1, 0, 126)),
            (self.client.read_input_registers, (1, 0, 0)),
            (self.client.write_single_coil, (1, 0, 1)),
            (self.client.write_multiple_coils, (1, 0, [])),
            (self.client.write_multiple_registers, (1, 0, [1] * 124)),
        ]:
            with self.subTest(method=method.__name__):
                with self.assertRaises(ValueError):
                    method(*args)
        self.assertEqual(self.uart.writes, [])

    def test_iot_catm_uart_passthrough_uses_same_uart(self):
        m5 = types.ModuleType("M5")
        m5.BOARD = types.SimpleNamespace(
            M5Stack=1, M5StackCore2=2, M5StackCoreS3=3, M5Tough=4, M5Tab5=5, M5Tab5X=6
        )
        m5.getBoard = lambda: m5.BOARD.M5StackCoreS3
        sim = types.ModuleType("driver.simcom.sim7080")
        sim.SIM7080 = type("SIM7080", (), {})
        with driver_imports(), patch.dict(sys.modules, {"M5": m5, "driver.simcom.sim7080": sim}):
            module = importlib.import_module("module.iot_base_catm")
            client = module.IotBaseCatmModule.__new__(module.IotBaseCatmModule)
            client.rs485_init(baudrate=19200, parity=0)
            uart = client._mdbus_uart
            uart.response = None
            self.assertEqual((uart.kwargs["tx"], uart.kwargs["rx"]), (13, 7))
            self.assertEqual(uart.kwargs["parity"], 0)
            client.write(b"raw")
            self.assertEqual(uart.writes, [b"raw"])
            uart.rx.extend(b"reply\n")
            self.assertEqual(client.any(), 6)
            self.assertEqual(client.read(2), b"re")
            self.assertEqual(client.readline(), b"ply\n")
            uart.rx.extend(b"tail")
            self.assertEqual(client.read(), b"tail")


if __name__ == "__main__":
    unittest.main()
