"""Exercise the production Chain parser and hotplug path with a virtual UART/clock."""

import importlib.util
from pathlib import Path
import struct
import sys
import types
import unittest

ROOT = Path(__file__).resolve().parents[2]
for name in ("machine", "micropython", "m5utils"):
    sys.modules.setdefault(name, types.ModuleType(name))
spec = importlib.util.spec_from_file_location(
    "chain_hotplug", ROOT / "m5stack/libs/chain/chain.py"
)
chain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chain)


def frame(device, command, payload=b""):
    return (
        b"\xaa\x55"
        + struct.pack("<HBB", len(payload) + 3, device, command)
        + payload
        + bytes(((device + command + sum(payload)) & 255, 0x55, 0xAA))
    )


class Clock:
    def __init__(self):
        self.now = 0

    def ticks_ms(self):
        return self.now % (1 << 30)

    @staticmethod
    def ticks_diff(a, b):
        return (a - b + (1 << 29)) % (1 << 30) - (1 << 29)

    def sleep_ms(self, amount):
        self.now += amount


class Uart:
    def __init__(self):
        self.writes = []
        self.reply = None

    def write(self, packet):
        self.writes.append(bytes(packet))
        if self.reply:
            self.reply(packet)


class HotplugTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        chain.time = self.clock
        self.scheduled = []
        chain.micropython.schedule = lambda fn, arg: self.scheduled.append((fn, arg))
        self.uart = Uart()
        self.link = chain.ChainLinkLayer(self.uart)
        self.bus = chain.ChainBus.__new__(chain.ChainBus)
        self.bus.chainll = self.link
        self.bus._running = True
        self.bus.device_num = 0
        self.bus._device_scan_pending = False
        self.bus._last_device_scan = 0
        self.bus._disconnect_misses = 0
        self.bus.new_device_handler = None
        self.bus.disconnect_device_handler = None

    def reply_count(self, count):
        def reply(packet):
            payload = bytes((count,)) if packet[5] == 0xFE else b"\x0f\x00"
            self.link._decode_packet(frame(packet[4], packet[5], payload))

        self.uart.reply = reply

    def drain_scheduler(self):
        while self.scheduled:
            fn, arg = self.scheduled.pop(0)
            fn(arg)

    def test_empty_bus_returns_within_320ms_and_clears_old_count(self):
        self.link._device_num = 4
        self.assertEqual(self.link.get_device_num(), 0)
        self.assertLessEqual(self.clock.now, 320)
        self.assertEqual(self.link._device_num, 0)
        self.assertEqual(len(self.uart.writes), 1)

    def test_explicit_long_chain_timeout_and_retries_are_honored(self):
        self.assertEqual(self.link.get_device_num(timeout_ms=500, retries=2), 0)
        self.assertEqual(len(self.uart.writes), 2)
        self.assertGreaterEqual(self.clock.now, 1000)

    def test_stale_enumeration_cannot_hide_a_topology_change(self):
        self.link._decode_packet(frame(0xFF, 0xFE, b"\x05"))
        self.link._decode_packet(frame(0xFF, 0xFE, b"\x04"))
        self.reply_count(2)
        self.assertEqual(self.link.get_device_num(), 2)
        self.assertEqual(self.link._packet_queue, [])

    def test_latest_packet_returns_payload_in_both_apis(self):
        for name in ("receive_packet", "_receive_packet"):
            self.link._decode_packet(frame(1, 0x31, b"old"))
            self.link._decode_packet(frame(1, 0x31, b"new"))
            state, payload = getattr(self.link, name)(1, 0x31, remove_repeated=True)
            self.assertTrue(state)
            self.assertEqual(payload, b"new")
            self.assertEqual(self.link._packet_queue, [])

    def test_module_request_schedules_query_without_blocking_receiver(self):
        connected = []
        self.bus.set_device_connected_handler(connected.append)
        self.clock.now = 200
        self.link._decode_packet(frame(0xFF, 0xFC))
        self.bus._schedule_device_scan()
        self.bus._schedule_device_scan()
        self.assertEqual(len(self.scheduled), 1)
        self.assertEqual(self.uart.writes, [])
        self.reply_count(2)
        self.drain_scheduler()
        self.assertEqual(connected, [(1, 15), (2, 15)])
        self.assertFalse(self.bus._device_scan_pending)
        self.bus._device_connect_task(None)
        self.assertEqual(connected, [(1, 15), (2, 15)])

    def test_no_background_queries_without_handlers(self):
        self.clock.now = 5000
        self.link._enumeration_requested = True
        self.bus._schedule_device_scan()
        self.assertEqual(self.scheduled, [])
        self.assertEqual(self.uart.writes, [])

    def test_full_scheduler_retries_without_losing_request(self):
        self.bus.set_device_connected_handler(lambda _: None)
        self.link._enumeration_requested = True
        self.clock.now = 200

        def full(fn, arg):
            raise RuntimeError("schedule queue full")

        chain.micropython.schedule = full
        self.bus._schedule_device_scan()
        self.assertFalse(self.bus._device_scan_pending)
        self.assertTrue(self.link._enumeration_requested)
        chain.micropython.schedule = lambda fn, arg: self.scheduled.append((fn, arg))
        self.bus._schedule_device_scan()
        self.assertEqual(len(self.scheduled), 1)

    def test_two_missed_polls_confirm_all_devices_disconnected(self):
        disconnected = []
        self.bus.device_num = 2
        self.bus.set_device_disconnected_handler(disconnected.append)
        self.bus._device_connect_task(None)
        self.assertEqual(disconnected, [])
        self.bus._device_connect_task(None)
        self.assertEqual(disconnected, [(1,), (2,)])
        self.assertEqual(self.bus.device_num, 0)

    def test_valid_shorter_chain_does_not_wait_for_second_poll(self):
        disconnected = []
        self.bus.device_num = 3
        self.bus.set_device_disconnected_handler(disconnected.append)
        self.reply_count(1)
        self.bus._device_connect_task(None)
        self.assertEqual(disconnected, [(2,), (3,)])

    def test_queued_scan_is_inert_after_deinit(self):
        self.bus.set_device_connected_handler(lambda _: self.fail("callback after deinit"))
        self.bus.deinit()
        self.bus._device_connect_task(None)
        self.assertEqual(self.uart.writes, [])

    def test_tick_wrap_and_active_query_do_not_duplicate_scans(self):
        self.bus.set_device_connected_handler(lambda _: None)
        self.bus._last_device_scan = (1 << 30) - 500
        self.clock.now = (1 << 30) + 600
        self.link._enumerating = True
        self.bus._schedule_device_scan()
        self.assertEqual(self.scheduled, [])
        self.link._enumerating = False
        self.bus._schedule_device_scan()
        self.assertEqual(len(self.scheduled), 1)

    def test_all_events_in_one_uart_read_are_dispatched(self):
        # The second frame must still be processed when the next read is empty.
        payload = frame(1, 0x31, b"a") + frame(1, 0x31, b"b")
        incoming = [payload]
        self.uart.any = lambda: len(incoming[0]) if incoming else 0
        self.uart.read = lambda: incoming.pop(0)
        self.bus.uart = self.uart
        device = type("Device", (), {"device_id": 1})()
        seen = []
        self.bus._event = {device: {0x31: {None: seen.append}}}

        def sleep(amount):
            self.clock.now += amount
            if self.clock.now >= 20:
                self.bus._running = False

        self.clock.sleep_ms = sleep
        self.bus._recv_task()
        self.drain_scheduler()
        self.assertEqual(seen, [b"a", b"b"])


if __name__ == "__main__":
    unittest.main()
