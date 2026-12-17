"""Exercise the Hub startup paths with the real IP101GRI driver and stub interfaces."""

import contextlib
import importlib.util
import io
from pathlib import Path
import sys
import types
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[2] / "m5stack"
ADDRESS = ("192.0.2.11", "255.255.255.0", "192.0.2.1", "192.0.2.1")


class Symbols:
    def __getattr__(self, name):
        return name


class HubBootTests(unittest.TestCase):
    def setUp(self):
        self.board = "M5StamP4XHub"
        self.settings = dict(
            net_mode="ETH",
            ssid0="local",
            protocol="DHCP",
            ip_addr=ADDRESS[0],
            netmask=ADDRESS[1],
            gateway=ADDRESS[2],
            dns=ADDRESS[3],
        )
        network = Symbols()
        network.LAN, network.WLAN = mock.Mock(), mock.Mock()
        self.lan, self.wlan = network.LAN, network.WLAN
        self.lan.return_value.status.return_value = network.ETH_GOT_IP
        self.wlan.return_value.status.return_value = network.STAT_GOT_IP
        for nic in (self.lan.return_value, self.wlan.return_value):
            nic.ifconfig.return_value = ADDRESS
        self.clock = 0
        clock = types.SimpleNamespace(
            ticks_ms=lambda: self.clock,
            ticks_diff=lambda a, b: a - b,
            sleep_ms=self.advance,
            timezone=lambda zone: None,
        )
        spec = importlib.util.spec_from_file_location(
            "startup", ROOT / "modules/startup/__init__.py"
        )
        self.startup = importlib.util.module_from_spec(spec)
        driver = types.ModuleType("driver")
        driver.__path__ = [str(ROOT / "libs/driver")]
        modules = {
            "startup": self.startup,
            "driver": driver,
            "network": network,
            "M5": types.SimpleNamespace(
                BOARD=Symbols(), getBoard=lambda: self.board, Lcd=mock.Mock()
            ),
            "machine": types.SimpleNamespace(Pin=lambda pin: pin, unique_id=lambda: bytes(6)),
            "hardware": types.SimpleNamespace(RGB=lambda: None),
            "M5Things": None,
            "esp32": types.SimpleNamespace(
                NVS=lambda _: types.SimpleNamespace(get_str=self.settings.get)
            ),
        }
        patch = mock.patch.dict(sys.modules, modules)
        patch.start()
        self.addCleanup(patch.stop)
        for name in ("startup.headless", "driver.ip101gri"):
            sys.modules.pop(name, None)
        spec.loader.exec_module(self.startup)
        from startup import headless

        self.headless = headless
        self.startup.time = headless.time = clock

    def advance(self, delay):
        self.clock += delay

    def boot(self, mode, timeout=1):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(self.startup.startup(mode, timeout), mode)
        return out.getvalue()

    def test_hub_menu_and_download_reboot(self):
        for mode in (1, 2):
            for protocol in ("DHCP", "STATIC"):
                with self.subTest(mode=mode, protocol=protocol):
                    self.lan.reset_mock()
                    self.settings["protocol"] = protocol
                    log = self.boot(mode)
                    self.lan.assert_called_once_with(
                        0,
                        phy_addr=1,
                        phy_type="PHY_IP101",
                        mdc=31,
                        mdio=36,
                        power=52,
                        ref_clk=32,
                        tx_en=33,
                        txd0=41,
                        txd1=35,
                        crs_dv=28,
                        rxd0=29,
                        rxd1=30,
                    )
                    nic = self.lan.return_value
                    nic.active.assert_called_with(True)
                    nic.config.assert_called_once_with(mac=bytes(6))
                    writes = [c for c in nic.ifconfig.call_args_list if c.args]
                    self.assertEqual(writes, [mock.call(ADDRESS)] if protocol == "STATIC" else [])
                    if mode == 1:
                        self.assertIn("Local IP: 192.0.2.11", log)
                        self.assertNotIn("Access Code:", log)
                    self.wlan.assert_not_called()

    def test_wifi_static_on_menu_and_reboot(self):
        self.settings.update(net_mode="WIFI", protocol="STATIC")
        for mode in (1, 2):
            with self.subTest(mode=mode):
                self.wlan.reset_mock()
                log = self.boot(mode)
                if mode == 1:
                    self.assertIn("Local IP: 192.0.2.11", log)
                self.wlan.return_value.ifconfig.assert_any_call(ADDRESS)
                self.wlan.return_value.connect.assert_called_once_with("local", None)
                self.lan.assert_not_called()

    def test_menu_waits_for_access_code_when_service_is_present(self):
        service = mock.Mock()
        service.accesscode.side_effect = ["", "test"]
        service.nick_name.return_value = "hub"
        with mock.patch.object(self.headless, "M5Things", service):
            log = self.boot(1, timeout=2)
        self.assertEqual(service.accesscode.call_count, 2)
        self.assertIn("Local IP: 192.0.2.11", log)
        self.assertIn("Nickname: hub", log)
        self.assertIn("Access Code: test", log)

    def test_service_timeout_still_reports_status(self):
        service = mock.Mock()
        service.accesscode.return_value = ""
        service.status.return_value = 1
        with mock.patch.object(self.headless, "M5Things", service):
            log = self.boot(1)
        self.assertIn("TIMEOUT", log)
        self.assertIn("[MQTT]: CONNECTING", log)
        self.assertNotIn("Access Code:", log)

    def test_other_stamp_does_not_use_hub_pins(self):
        self.board = "M5StampP4X"
        for mode in (1, 2):
            self.assertIn("Ethernet", self.boot(mode))
        self.lan.assert_not_called()

    def test_ethernet_timeout_including_zero(self):
        self.lan.return_value.status.return_value = "ETH_DISCONNECTED"
        for timeout in (0, 1):
            log = self.boot(1, timeout)
            self.assertIn("TIMEOUT", log)
            self.assertIn("[NET]: ETH_DISCONNECTED", log)
            self.assertNotIn("SSID:", log)
            self.assertNotIn("MQTT", log)

    def test_wifi_timeout_including_zero(self):
        self.settings["net_mode"] = "WIFI"
        self.wlan.return_value.status.return_value = "STAT_NO_AP_FOUND"
        for timeout in (0, 1):
            log = self.boot(1, timeout)
            self.assertIn("[NET]: STAT_NO_AP_FOUND", log)
            self.assertIn("SSID: local", log)

    def test_poep4_keeps_default_rmii_pins(self):
        self.board = "M5Unit_PoEP4"
        self.boot(2)
        self.lan.assert_called_once_with(
            0, phy_addr=1, phy_type="PHY_IP101", mdc=31, mdio=52, power=51
        )

    def test_corep4x_selects_its_own_route(self):
        self.board = 31
        create_lan = mock.Mock()
        create_lan.return_value.set_default_netif.return_value = 0
        sys.modules["startup.corep4x"] = types.SimpleNamespace(create_lan=create_lan)
        self.boot(2)
        create_lan.return_value.set_default_netif.assert_called_once_with()
        self.lan.assert_not_called()


if __name__ == "__main__":
    unittest.main()
