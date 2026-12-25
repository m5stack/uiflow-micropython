# SPDX-FileCopyrightText: 2025 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT
from driver import es8388
from module import mbus
import m5audio2
import machine
import M5
import time


class _Expander:
    REG_MICROPHONE_STATUS = 0x00
    """Microphone/LINE Input Configuration Register (R/W)"""

    REG_HEADPHONE_MODE = 0x10
    """Headphone Mode Configuration Register (R/W)"""

    REG_HP_MIC_EN = 0x11
    """Headphone Microphone Enable Register (R/W, firmware 0x02 and later)"""

    REG_HEADPHONE_INSERT_STATUS = 0x20
    """Headphone Insertion Detection Register (Read-Only)
    """

    REG_RGB_BRIGHTNESS = 0x30
    """RGB LED Brightness Control Register (R/W)
    """

    REG_RGB_LED = 0x40
    """RGB LED Color Control Register (R/W)
    """

    REG_FLASH_WRITE = 0xF0
    """Configuration Save Register (Write-Only)
    """

    REG_FIRMWARE_VERSION = 0xFE
    """Firmware Version Register (Read-Only)"""

    REG_I2C_ADDRESS = 0xFF
    """I2C Address Register (R/W)"""

    AUDIO_MIC_CLOSE = 0
    """Disable MIC/LINE input (value: 0)"""

    AUDIO_MIC_OPEN = 1
    """Enable MIC/LINE input (value: 1, default)"""

    AUDIO_HPMODE_NATIONAL = 0
    """National Standard audio mode (value: 0, default)"""

    AUDIO_HPMODE_AMERICAN = 1
    """American Standard audio mode (value: 1)"""

    AUDIO_HP_MIC_OFF = 0
    """Disable the headphone microphone path (value: 0, firmware 0x02 and later)"""

    AUDIO_HP_MIC_ON = 1
    """Enable the headphone microphone path (value: 1, firmware 0x02 and later)"""

    def __init__(self, i2c, address=0x33):
        self._i2c = i2c
        self._address = address

    def set_mic_status(self, status: int):
        self.write_register(self.REG_MICROPHONE_STATUS, status)

    def set_hp_mode(self, mode: int):
        self.write_register(self.REG_HEADPHONE_MODE, mode)

    def set_hp_mic_status(self, status: int):
        self.write_register(self.REG_HP_MIC_EN, status)

    def get_hp_mic_status(self):
        return self.read_register(self.REG_HP_MIC_EN)

    def set_color(self, num: int, color: int):
        num = 2 if num > 2 else num
        self._i2c.writeto_mem(self._address, self.REG_RGB_LED + num * 3, color.to_bytes(3, "big"))

    def fill_color(self, color: int):
        self._i2c.writeto_mem(self._address, self.REG_RGB_LED, color.to_bytes(3, "big") * 3)

    def set_brightness(self, br: int):
        br = 100 if br > 100 else br
        self.write_register(self.REG_RGB_BRIGHTNESS, br)

    def set_flash_write_back(self):
        self.write_register(self.REG_FLASH_WRITE, 1)

    def set_i2c_address(self, address: int):
        if address >= 0x08 and address <= 0x77 and address != 0x10:
            if address != self._address:
                time.sleep_ms(2)
                self.write_register(self.REG_I2C_ADDRESS, address)
                self._address = address
                time.sleep_ms(200)
        else:
            raise ValueError("I2C address error, range:0x08~0x77 excluding 0x10")

    def get_mic_status(self):
        return self.read_register(self.REG_MICROPHONE_STATUS)

    def get_hp_mode(self):
        return self.read_register(self.REG_HEADPHONE_MODE)

    def get_hp_insert_status(self):
        return self.read_register(self.REG_HEADPHONE_INSERT_STATUS)

    def get_firmware_version(self) -> int:
        return self.read_register(self.REG_FIRMWARE_VERSION)

    def get_i2c_address(self):
        return self.read_register(self.REG_I2C_ADDRESS)

    def write_register(self, reg: int, data: int) -> None:
        self._i2c.writeto_mem(self._address, reg, bytes([data]))

    def read_register(self, reg: int) -> int:
        return self._i2c.readfrom_mem(self._address, reg, 1)[0]


class AudioModule:
    """Initialize the audio module.

    :param i2s_port: I2S port number.
    :param sample_rate: Sample rate (default is 16000).
    :param i2s_sck: I2S clock pin.
    :param i2s_ws: I2S word select pin.
    :param i2s_di: I2S data input pin.
    :param i2s_do: I2S data output pin.
    :param i2s_mclk: I2S master clock pin.
    :param int work_mode: Use MODE_LINE (0) for line input or MODE_HEADPHONE (1, default) for a headset.
    :param offset: Generally speaking, when using line in, offset is False; if the input is connected to an ADC microphone, offset is True. (Only valid in line in mode).
    :param int mux: TRRS wiring. MUX_NATIONAL is 0 (default) and MUX_AMERICAN is 1. The v1.1 protocol reverses the names but keeps the same physical routing.

    Firmware 0x02 (Module-Audio v1.1) adds a headset microphone relay on
    register 0x11. The default input path is LINE/MIC, matching v1.0;
    call set_hp_mic(True) to use a headset microphone (confirm insertion
    via register 0x20 first), and set_hp_mic(False) to switch back.

    Call deinit() before creating another AudioModule instance; the I2S
    channels are released only by deinit(), not by garbage collection.

    UiFlow2 Code Block:

        |init.png|

    MicroPython Code Block:

        .. code-block:: python

            from module import AudioModule

            audio_0 = AudioModule(0, 16000, i2s_sck=7, i2s_ws=6, i2s_di=14, i2s_do=13, i2s_mclk=0, work_mode=AudioModule.MODE_HEADPHONE, offset=False, mux=AudioModule.MUX_NATIONAL)
    """

    MUX_NATIONAL = _Expander.AUDIO_HPMODE_NATIONAL
    """Value 0 (v1.0 National/OMTP, v1.1 American/CTIA); routing is unchanged."""

    MUX_AMERICAN = _Expander.AUDIO_HPMODE_AMERICAN
    """Value 1 (v1.0 American/CTIA, v1.1 National/OMTP); routing is unchanged."""

    MODE_LINE = 0
    """Line in mode"""

    MODE_HEADPHONE = 1
    """Headphone mode"""

    MONO = 1
    """Mono"""

    STEREO = 2
    """Stereo"""

    def __init__(
        self,
        i2s_port,
        sample_rate=16000,
        i2s_sck=19,
        i2s_ws=27,
        i2s_di=34,
        i2s_do=2,
        i2s_mclk=0,
        work_mode=MODE_HEADPHONE,
        offset=1,
        mux=MUX_NATIONAL,
    ):
        self._i2c = mbus.i2c1
        self.exp = _Expander(self._i2c)
        self.es = es8388.ES8388(self._i2c)
        self._fw_version = self.exp.get_firmware_version()
        self._line_mic_status = (
            self.exp.AUDIO_MIC_OPEN
            if (work_mode == self.MODE_HEADPHONE or offset)
            else self.exp.AUDIO_MIC_CLOSE
        )
        self.exp.fill_color(0x000000)
        if work_mode == self.MODE_HEADPHONE:
            self.exp.set_hp_mode(mux)
        if self._fw_version >= 2:
            self.exp.set_hp_mic_status(self.exp.AUDIO_HP_MIC_OFF)
        self.exp.set_mic_status(self._line_mic_status)
        self.es.init()
        self.es.set_adc_volume(100)
        self.es.set_dac_volume(60)
        self.es.set_mix_source_select(self.es.MIX_SEL_ADC, self.es.MIX_SEL_ADC)
        self.es.set_bits_per_sample(self.es.WORK_MODE_ADC, self.es.BIT_LENGTH_16BITS)
        # self.es.set_sample_rate(self.es.SAMPLE_RATE_16000HZ)

        M5.Speaker.end()
        M5.Mic.end()
        time.sleep(0.2)

        self.spk = m5audio2.Player(
            i2s_port,
            sck=machine.Pin(i2s_sck),
            ws=machine.Pin(i2s_ws),
            sd=machine.Pin(i2s_do),
            mck=machine.Pin(i2s_mclk),
            rate=sample_rate,
            bits=16,
            channel=2,
        )

        self.mic = m5audio2.Recorder(
            i2s_port,
            sck=machine.Pin(i2s_sck),
            ws=machine.Pin(i2s_ws),
            sd=machine.Pin(i2s_di),
            mck=machine.Pin(i2s_mclk),
            rate=sample_rate,
            bits=16,
            channel=2,
        )

    def play_wav_file(self, file: str) -> None:
        """Play a WAV file.

        :param str file: The path of the WAV file to play.
        :return: None

        UiFlow2 Code Block:

            |play_wav_file.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.play_wav_file("/flash/res/audio/test.wav")
        """
        if self.mic.is_running():
            self.mic.deinit()
        self.spk.play_wav_file(file)

    def tone(self, freq: int, duration: int) -> None:
        """Play simple tone sound.

        :param int freq: Frequency of the tone in Hz.
        :param int duration: Duration of the tone in milliseconds.
        :return: None

        UiFlow2 Code Block:

            |tone.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.tone(2000, 50)
        """
        if self.mic.is_running():
            self.mic.deinit()
        self.spk.tone(freq, duration)

    def play_wav(self, buf: bytes, duration: int = -1) -> None:
        """Start playing a WAV buffer in the background.

        :param bytes buf: The WAV buffer to play.
        :param int duration: Maximum playback time in milliseconds. The default of -1 plays the entire WAV buffer once.
        :return: None

        UiFlow2 Code Block:

            |play_wav.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.play_wav(wav_buffer, duration=1000)
        """
        if self.mic.is_running():
            self.mic.deinit()
        self.spk.play_wav(buf, duration=duration)

    def play_raw(
        self, buf: bytes, rate: int = 16000, bits: int = 16, channel: int = 2, duration: int = -1
    ) -> None:
        """Start playing a PCM buffer in the background.

        :param bytes buf: The PCM buffer to play.
        :param int rate: Sample rate (default is 16000).
        :param int bits: Bit depth (default is 16).
        :param int channel: Number of channels (default is 2).
        :param int duration: Maximum playback time in milliseconds. The default of -1 plays the entire PCM buffer once.
        :return: None

        UiFlow2 Code Block:

            |play_raw.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.play_raw(pcm_buffer, rate=16000, bits=16, channel=2, duration=1000)
        """
        if self.mic.is_running():
            self.mic.deinit()
        self.spk.play_raw(buf, rate=rate, bits=bits, channel=channel, duration=duration)

    def pause(self) -> None:
        """Pause the playback.

        UiFlow2 Code Block:

            |pause.png|

        MicroPython Code Block:

            .. code-block:: python

                audio.tone(2000, 100)
                time.sleep(0.05)
                audio_0.pause()
                time.sleep(0.05)
                audio_0.resume()
        """
        self.spk.pause()

    def resume(self):
        """Resume the playback.

        UiFlow2 Code Block:

            |resume.png|

        MicroPython Code Block:

            .. code-block:: python

                audio.tone(2000, 100)
                time.sleep(0.05)
                audio_0.pause()
                time.sleep(0.05)
                audio_0.resume()
        """
        self.spk.resume()

    def stop(self):
        """Stop the playback.

        UiFlow2 Code Block:

            |stop.png|

        MicroPython Code Block:

            .. code-block:: python

                audio.tone(2000, 100)
                time.sleep(0.05)
                audio_0.stop()
        """
        self.spk.stop()

    def get_volume(self) -> int:
        """Get the speaker volume level.

        :return: The volume level (0-100).

        UiFlow2 Code Block:

            |get_volume.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.get_volume()
        """
        return self.es.get_dac_volume()

    def set_volume(self, volume):
        """Set the speaker volume level.

        :param int volume: The volume level (0-100).

        UiFlow2 Code Block:

            |set_volume.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.set_volume(50)
        """
        self.es.set_dac_volume(volume)

    def set_hp_mic(self, enable: bool):
        """Switch the headset microphone path.

        On firmware 0x02 and later this closes the LINE/MIC path before
        enabling the headset microphone relay, and restores the LINE/MIC
        state when disabled. The firmware does not check whether a headset
        is inserted; confirm register 0x20 first. On firmware 0x01 it only
        switches the shared MIC/LINE path.

        :param bool enable: True enables the headset microphone; False disables the headset microphone path.
        :returns: None

        UiFlow2 Code Block:

            |set_hp_mic.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.set_hp_mic(True)
        """
        if self._fw_version >= 2:
            if enable:
                self.exp.set_mic_status(self.exp.AUDIO_MIC_CLOSE)
                self.exp.set_hp_mic_status(self.exp.AUDIO_HP_MIC_ON)
            else:
                self.exp.set_hp_mic_status(self.exp.AUDIO_HP_MIC_OFF)
                self.exp.set_mic_status(self._line_mic_status)
        else:
            self.exp.set_mic_status(
                self.exp.AUDIO_MIC_OPEN if enable else self.exp.AUDIO_MIC_CLOSE
            )

    def get_hp_mic(self) -> bool:
        """Get the headset microphone state.

        On firmware 0x01 this reports the shared MIC/LINE state.

        :returns: True when the headset microphone path is enabled.
        :rtype: bool

        MicroPython Code Block:

            .. code-block:: python

                audio_0.get_hp_mic()
        """
        if self._fw_version >= 2:
            return self.exp.get_hp_mic_status() == self.exp.AUDIO_HP_MIC_ON
        return self.exp.get_mic_status() == self.exp.AUDIO_MIC_OPEN

    def record_wav_file(
        self, path: str, rate: int = 16000, bits: int = 16, channel: int = 2, duration: int = 3000
    ):
        """Record audio to a WAV file.

        :param str path: The path to save the WAV file.
        :param int rate: Sample rate (default is 16000).
        :param int bits: Bit depth (default is 16).
        :param int channel: Number of channels (default is 2).
        :param int duration: Duration of the recording in milliseconds (default is 3000).

        UiFlow2 Code Block:

            |record_wav_file.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.record_wav_file("/flash/res/audio/test.wav", rate=16000, bits=16, channel=2, duration=3000)
        """
        self.spk.deinit()
        self.mic.record_wav_file(path, rate=rate, bits=bits, channel=channel, duration=duration)

    def record(self, rate=16000, bits=16, channel=2, duration=3000):
        """Record audio to a PCM buffer.

        :param int rate: Sample rate (default is 16000).
        :param int bits: Bit depth (default is 16).
        :param int channel: Number of channels (default is 2).
        :param int duration: Duration of the recording in milliseconds (default is 3000).

        UiFlow2 Code Block:

            |record.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.record(rate=16000, bits=16, channel=2, duration=3000)
        """
        self.spk.deinit()
        return self.mic.record(rate=rate, bits=bits, channel=channel, duration=duration)

    @property
    def pcm_buffer(self) -> bytes:
        """Get the PCM buffer.

        :return: The PCM buffer.

        UiFlow2 Code Block:

            |pcm_buffer.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.pcm_buffer
        """
        return self.mic.pcm_buffer

    def set_color(self, num: int, color: int):
        """Set the RGB LED color.

        :param int num: The LED number (0-2).
        :param int color: The color value (0xRRGGBB).

        UiFlow2 Code Block:

            |set_color.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.set_color(0, 0xFF0000)
        """
        self.exp.set_color(num, color)

    def fill_color(self, color: int):
        """Fill all RGB LEDs with the same color.

        :param int color: The color value (0xRRGGBB).

        UiFlow2 Code Block:

            |fill_color.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.fill_color(0xFF0000)
        """
        self.exp.fill_color(color)

    def set_brightness(self, br: int):
        """Set the RGB LED brightness.

        :param int br: The brightness level (0-100).

        UiFlow2 Code Block:

            |set_brightness.png|

        MicroPython Code Block:

            .. code-block:: python

                audio_0.set_brightness(50)
        """
        self.exp.set_brightness(br)

    def deinit(self):
        """Deinitialize the audio module.

        :returns: None

        MicroPython Code Block:

            .. code-block:: python

                audio_0.deinit()
        """
        self.spk.deinit()
        self.mic.deinit(True)
        if self._fw_version >= 2:
            self.exp.set_hp_mic_status(self.exp.AUDIO_HP_MIC_OFF)
        self.exp.fill_color(0x000000)
