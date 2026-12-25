# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import sys
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch


LIBS = Path(__file__).resolve().parents[2] / "m5stack" / "libs"


class ASRUARTTest(unittest.TestCase):
    def setUp(self):
        self.uart = Mock()
        stubs = {
            "machine": SimpleNamespace(UART=self.uart),
            "micropython": SimpleNamespace(schedule=Mock()),
            "module.mbus": ModuleType("module.mbus"),
        }
        with patch.object(sys, "path", [str(LIBS), *sys.path]), patch.dict(sys.modules, stubs):
            from unit.asr import ASRUnit
            from module.asr import ASRModule

            self.unit = ASRUnit
            self.module = ASRModule

    def test_unit_default_on_nanoc6_grove(self):
        # UART2 on the ESP32-C6 is restricted to RX4/TX5.
        self.unit(port=(1, 2))
        self.uart.assert_called_once_with(1, tx=2, rx=1)
        self.uart.return_value.init.assert_called_once_with(115200, bits=8, parity=None, stop=1)

    def test_module_default(self):
        self.module(tx=27, rx=34)
        self.uart.assert_called_once_with(1, tx=27, rx=34)

    def test_unit_explicit_uart_on_cores3(self):
        self.unit(2, port=(1, 2))
        self.uart.assert_called_once_with(2, tx=2, rx=1)

    def test_module_explicit_uart_on_core2(self):
        self.module(2, tx=27, rx=34)
        self.uart.assert_called_once_with(2, tx=27, rx=34)


if __name__ == "__main__":
    unittest.main()
