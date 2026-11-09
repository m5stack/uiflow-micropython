# SPDX-FileCopyrightText: 2025 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import network
import machine
import builtins


class IP101GRI:
    # power_pin - rst pin
    # Optional RMII pins are only passed to network.LAN when given,
    # otherwise the port defaults are used.
    def __new__(
        cls,
        mdc_pin,
        mdio_pin,
        power_pin,
        ref_clk_pin=None,
        tx_en_pin=None,
        txd0_pin=None,
        txd1_pin=None,
        crs_dv_pin=None,
        rxd0_pin=None,
        rxd1_pin=None,
        phy_addr=1,
    ):
        kwargs = {
            "phy_addr": phy_addr,
            "phy_type": network.PHY_IP101,
            "mdc": machine.Pin(mdc_pin),
            "mdio": machine.Pin(mdio_pin),
            "power": machine.Pin(power_pin),
        }
        optional = {
            "ref_clk": ref_clk_pin,
            "tx_en": tx_en_pin,
            "txd0": txd0_pin,
            "txd1": txd1_pin,
            "crs_dv": crs_dv_pin,
            "rxd0": rxd0_pin,
            "rxd1": rxd1_pin,
        }
        for key, pin in optional.items():
            if pin is not None:
                kwargs[key] = machine.Pin(pin)
        nic = network.LAN(0, **kwargs)
        mac = builtins.int.from_bytes(machine.unique_id(), "big")
        nic.config(mac=mac.to_bytes(6, "big"))
        nic.active(True)
        return nic
