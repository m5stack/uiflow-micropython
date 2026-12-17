"""Exercise Ethernet startup for both Unit PoE-P4 revisions."""

import contextlib
import importlib.util
import io
from pathlib import Path
import sys
import types
import unittest
from unittest import mock


class Network(types.ModuleType):
    def __getattr__(self, name):
        return name


class PoEBootTests(unittest.TestCase):
    def run_menu(self, state, service=None):
        path = Path(__file__).resolve().parents[2] / "m5stack/modules/startup/unit_poep4.py"
        spec = importlib.util.spec_from_file_location("startup.unit_poep4", path)
        menu = importlib.util.module_from_spec(spec)
        startup = types.ModuleType("startup")
        startup.Startup = mock.Mock()
        nic = startup.Startup.return_value
        nic.connect_status.return_value = state
        nic.local_ip.return_value = "192.0.2.11"
        modules = {
            "M5": types.ModuleType("M5"),
            "M5Things": service,
            "machine": types.SimpleNamespace(unique_id=lambda: bytes(6)),
            "network": Network("network"),
            "startup": startup,
            "driver": types.ModuleType("driver"),
            "driver.ip101gri": types.SimpleNamespace(IP101GRI=mock.Mock()),
        }
        with mock.patch.dict(sys.modules, modules), contextlib.redirect_stdout(
            io.StringIO()
        ) as log:
            spec.loader.exec_module(menu)
            menu.time = types.SimpleNamespace(ticks_ms=lambda: 0, ticks_diff=lambda a, b: a - b)
            panel = menu.Unit_PoEP4_Startup()
            panel._unit_poep4_rgb_show = mock.Mock()
            panel.startup(net_mode="ETH", timeout=0)
        return log.getvalue(), panel._unit_poep4_rgb_show

    def test_menu_needs_only_an_ip_without_service(self):
        log, led = self.run_menu("ETH_GOT_IP")
        self.assertIn("Local IP: 192.0.2.11", log)
        self.assertNotIn("Access Code:", log)
        led.assert_called_with("green")
        log, _ = self.run_menu("ETH_DISCONNECTED")
        self.assertIn("[NET] ETH: ETH_DISCONNECTED", log)
        self.assertNotIn("MQTT", log)

    def test_menu_keeps_service_status_and_access_code(self):
        service = mock.Mock()
        service.accesscode.return_value = ""
        service.status.return_value = 1
        log, led = self.run_menu("ETH_GOT_IP", service)
        self.assertIn("MQTT: CONNECTING", log)
        self.assertNotIn("Access Code:", log)
        led.assert_called_with("yellow")
        service.accesscode.return_value = "test"
        service.nick_name.return_value = "unit"
        log, led = self.run_menu("ETH_GOT_IP", service)
        self.assertIn("Nickname: unit", log)
        self.assertIn("Access Code: test", log)
        led.assert_called_with("green")

    def test_download_reboot_activates_ip101_on_both_revisions(self):
        root = Path(__file__).resolve().parents[2]
        spec = importlib.util.spec_from_file_location(
            "poe_startup", root / "m5stack/modules/startup/__init__.py"
        )
        startup = importlib.util.module_from_spec(spec)
        boards = types.SimpleNamespace(M5Unit_PoEP4=148, M5Unit_PoEP4X=158, M5StamPLC=21)
        ip101 = mock.Mock()
        modules = {
            "M5": types.SimpleNamespace(BOARD=boards),
            "esp32": types.ModuleType("esp32"),
            "network": Network("network"),
            "driver": types.ModuleType("driver"),
            "driver.ip101gri": types.SimpleNamespace(IP101GRI=ip101),
        }
        with mock.patch.dict(sys.modules, modules):
            spec.loader.exec_module(startup)
            for board in (boards.M5Unit_PoEP4, boards.M5Unit_PoEP4X):
                with self.subTest(board=board):
                    ip101.reset_mock()
                    startup._connect_network_only(board, "ETH", "", "")
                    ip101.assert_called_once_with(mdc_pin=31, mdio_pin=52, power_pin=51)
                    ip101.return_value.active.assert_called_once_with(True)
                    ip101.return_value.ifconfig.assert_not_called()

                    address = ("192.0.2.11", "255.255.255.0", "192.0.2.1", "192.0.2.53")
                    ip101.reset_mock()
                    startup._connect_network_only(board, "ETH", "", "", "STATIC", *address)
                    ip101.return_value.active.assert_called_once_with(True)
                    ip101.return_value.ifconfig.assert_called_once_with(address)


if __name__ == "__main__":
    unittest.main()
