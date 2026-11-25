"""Exercise the Ethernet-only boot path used after a UiFlow2 download."""

import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest import mock


class Network(types.ModuleType):
    def __getattr__(self, name):
        return name


class PoEBootTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
