# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call, patch


LIBS = Path(__file__).resolve().parents[2] / "m5stack" / "libs"


class AudioModuleTest(unittest.TestCase):
    def make_audio(self, firmware, mode=1, offset=False):
        self.bus = Mock()
        self.bus.readfrom_mem.return_value = bytes([firmware])
        stubs = {
            "M5": Mock(),
            "driver": Mock(),
            "m5audio2": Mock(),
            "machine": Mock(),
            "module.mbus": SimpleNamespace(i2c1=self.bus),
            "time": Mock(),
        }
        with patch.object(sys, "path", [str(LIBS), *sys.path]), patch.dict(sys.modules, stubs):
            from module.audio import AudioModule

            audio = AudioModule(0, work_mode=mode, offset=offset)
        self.bus.readfrom_mem.assert_called_once_with(0x33, 0xFE, 1)
        return audio

    def test_v10_uses_only_shared_mic(self):
        audio = self.make_audio(1)
        for enabled in (True, False):
            audio.set_hp_mic(enabled)
            self.bus.writeto_mem.assert_called_with(0x33, 0, bytes([enabled]))
            self.bus.readfrom_mem.return_value = bytes([enabled])
            self.assertIs(audio.get_hp_mic(), enabled)
            self.bus.readfrom_mem.assert_called_with(0x33, 0, 1)
        audio.deinit()
        for access in self.bus.method_calls:
            self.assertNotEqual(access[1][1], 0x11)

    def test_v11_relay_order_and_line_input_restore(self):
        for mode, offset, initial in ((0, False, 0), (0, True, 1), (1, False, 1)):
            with self.subTest(mode=mode, offset=offset):
                audio = self.make_audio(2, mode, offset)
                writes = self.bus.writeto_mem
                restore = [call(0x33, 0x11, b"\x00"), call(0x33, 0, bytes([initial]))]
                self.assertEqual(writes.call_args_list[-2:], restore)
                writes.reset_mock()
                audio.set_hp_mic(True)
                self.assertEqual(
                    writes.call_args_list,
                    [call(0x33, 0, b"\x00"), call(0x33, 0x11, b"\x01")],
                )
                writes.reset_mock()
                audio.set_hp_mic(False)
                self.assertEqual(writes.call_args_list, restore)

    def test_v11_readback_and_shutdown(self):
        audio = self.make_audio(2)
        for enabled in (True, False):
            self.bus.readfrom_mem.return_value = bytes([enabled])
            self.assertIs(audio.get_hp_mic(), enabled)
            self.bus.readfrom_mem.assert_called_with(0x33, 0x11, 1)
        audio.set_hp_mic(True)
        self.bus.writeto_mem.reset_mock()
        audio.deinit()
        self.bus.writeto_mem.assert_any_call(0x33, 0x11, b"\x00")

    def test_expander_rejects_codec_and_invalid_addresses(self):
        audio = self.make_audio(2)
        self.bus.writeto_mem.reset_mock()
        for address in (0x07, 0x10, 0x78):
            with self.assertRaises(ValueError):
                audio.exp.set_i2c_address(address)
        self.bus.writeto_mem.assert_not_called()


if __name__ == "__main__":
    unittest.main()
