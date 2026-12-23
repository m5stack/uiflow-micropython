# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

"""Run with python3 tests/software/test_umqtt_keepalive.py."""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


LIBS = Path(__file__).resolve().parents[2] / "m5stack/libs"
with patch.dict(sys.modules, micropython=Mock()), patch.object(
    sys, "path", [str(LIBS)] + sys.path
):
    import umqtt


class KeepaliveTest(unittest.TestCase):
    def _patch(self, *args):
        patcher = patch.object(*args)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def setUp(self):
        self.now = 0
        clock = Mock()
        clock.ticks_ms = lambda: self.now % 65536
        clock.ticks_diff = lambda a, b: (a - b + 32768) % 65536 - 32768
        self._patch(umqtt, "time", clock)
        network = self._patch(umqtt.simple, "socket")
        network.getaddrinfo.return_value = [(None, ("broker", 1883))]
        self.sock = network.socket.return_value
        self.sock.write.return_value = 2
        self.sock.read.return_value = b"\x20\x02\x00\x00"
        self.client = umqtt.MQTTClient("test", "broker", keepalive=20)
        self.client.connect()
        self.sock.read.return_value = None
        self.sock.write.reset_mock()

    def test_receive_only_and_tick_wrap(self):
        self.now = 60000
        self.client.ping()
        self.sock.write.reset_mock()
        for self.now in (65000, 69999):
            self.client.check_msg()
        self.sock.write.assert_not_called()
        for self.now in (70000, 70001, 79999):
            self.client.check_msg()
        self.sock.write.assert_called_once_with(b"\xc0\x00")

    def test_disabled_and_no_attempts(self):
        self.now = 21000
        self.client.check_msg(attempts=0)
        self.client.keepalive = 0
        self.client.check_msg()
        self.sock.write.assert_not_called()

    def test_outgoing_traffic_postpones_ping(self):
        self.now = 9000
        self.client.publish("topic", b"test")
        self.sock.write.reset_mock()
        self.now = 10000
        self.client.check_msg()
        self.sock.write.assert_not_called()
        self.now = 18000
        self.assertTrue(self.client.isconnected())
        self.now = 19000
        self.client.check_msg()
        self.sock.write.assert_called_once_with(b"\xc0\x00")

    def test_subscription_changes_postpone_ping(self):
        self.now = 9000
        self.sock.read.side_effect = [b"\x90", b"\x03\x00\x01\x00", None]
        self.client.subscribe("topic", Mock())
        self.sock.write.reset_mock()
        self.now = 10000
        self.client.check_msg()
        self.sock.write.assert_not_called()

        self.now = 18000
        self.sock.read.side_effect = [b"\xb0", b"\x02\x00\x02", None, None]
        self.client.unsubscribe("topic")
        self.sock.write.reset_mock()
        self.now = 19000
        self.client.check_msg()
        self.sock.write.assert_not_called()
        self.now = 28000
        self.client.check_msg()
        self.sock.write.assert_called_once_with(b"\xc0\x00")

    def test_failed_ping_reconnects_and_resets_deadline(self):
        def fail_once(*args):
            self.sock.write.side_effect = None
            raise OSError("connection lost")

        self.sock.write.side_effect = fail_once
        self._check_reconnect()

    def test_short_ping_write_reconnects(self):
        self.sock.write.side_effect = lambda data, *args: 1 if data == b"\xc0\x00" else len(data)
        self._check_reconnect()

    def _check_reconnect(self):
        self.now = 10000
        self.sock.read.side_effect = [b"\x20\x02\x01\x00", None, None]
        self.client.check_msg()
        self.assertEqual(self.sock.connect.call_count, 2)
        self.sock.write.reset_mock()
        self.now += 1
        self.client.check_msg()
        self.sock.write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
