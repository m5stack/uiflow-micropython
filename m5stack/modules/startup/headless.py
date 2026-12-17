# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

# StampS3 startup script
import M5
import time
import network
import machine
import binascii
from startup import Startup
from hardware import RGB

try:
    import M5Things
except ImportError:
    M5Things = None


class NullRGB:
    def fill_color(self, color: int) -> None:
        pass

    def set_color(self, index: int, color: int) -> None:
        pass

    def set_brightness(self, brightness: int) -> None:
        pass


class StampStatusLED:
    OFF = 1
    ON = 0

    def __init__(self, pin: int) -> None:
        self._value = self.OFF
        self._pin = machine.Pin(pin, machine.Pin.OUT, value=self._value)
        self._timer = machine.Timer(0)

    def _toggle(self, timer) -> None:
        self._value ^= 1
        self._pin.value(self._value)

    def blink(self, period_ms: int) -> None:
        self._timer.deinit()
        self._value = self.OFF
        self._pin.value(self._value)
        self._timer.init(
            period=period_ms,
            mode=machine.Timer.PERIODIC,
            callback=self._toggle,
        )

    def on(self) -> None:
        self._timer.deinit()
        self._value = self.ON
        self._pin.value(self._value)


STATUS_LED_PINS = {
    M5.BOARD.M5StampS3Mini: 0,
    M5.BOARD.M5StampC6: 9,
}


def create_hub_lan():
    from driver.ip101gri import IP101GRI

    return IP101GRI(
        mdc_pin=31,
        mdio_pin=36,
        power_pin=52,
        ref_clk_pin=32,
        tx_en_pin=33,
        txd0_pin=41,
        txd1_pin=35,
        crs_dv_pin=28,
        rxd0_pin=29,
        rxd1_pin=30,
    )


# Headless startup menu
class Headless_Startup:
    COLOR_RED = 0xFF0000  # Connection timed out
    COLOR_BLUE = 0x0000FF  # Waiting for a connection
    COLOR_GREEN = 0x00FF00  # Network and any enabled service are ready
    COLOR_WHITE = 0xFFFFFF

    def __init__(self) -> None:
        self._is_wifi = True
        self._board = M5.getBoard()
        led_pin = STATUS_LED_PINS.get(self._board)
        self._wifi_led = StampStatusLED(led_pin) if led_pin is not None else None
        no_rgb_boards = [
            M5.BOARD.M5AtomS3R_CAM,
            M5.BOARD.M5AtomEchoS3R,
            M5.BOARD.M5StampS3Mini,
        ]
        has_rgb = self._board not in no_rgb_boards
        rgb = RGB() if has_rgb else None
        self.rgb = rgb if rgb is not None else NullRGB()
        if self._board is not M5.BOARD.M5PowerHub:
            self.rgb.set_brightness(50)
            self.rgb.fill_color(self.COLOR_BLUE)
        else:
            self.rgb.set_brightness(30)
            self.rgb.fill_color(self.COLOR_WHITE)
            self.rgb.set_color(5, self.COLOR_BLUE)

    def _set_status_color(self, color: int) -> None:
        if self._board is not M5.BOARD.M5PowerHub:
            self.rgb.set_brightness(100)
            self.rgb.fill_color(color)
        else:
            self.rgb.set_color(5, color)

    def show_hits(self, hits: str) -> None:
        pass

    def show_msg(self, msg: str) -> None:
        pass

    def show_ssid(self, ssid: str) -> None:
        pass

    def show_access_code(self, access_code: str) -> None:
        pass

    def show_connecting(self, frame: int) -> None:
        pass

    def show_mac(self) -> None:
        mac = binascii.hexlify(machine.unique_id()).decode("utf-8").upper()
        print("MAC: " + mac[0:6] + "_" + mac[6:])

    def show_error(self, ssid: str, error: str) -> None:
        if self._is_wifi:
            print("SSID: " + ssid)
        print("Notice: " + error)

    def startup(
        self,
        net_mode: str = "WIFI",
        ssid: str = "",
        pswd: str = "",
        protocol: str = "",
        ip: str = "",
        netmask: str = "",
        gateway: str = "",
        dns: str = "",
        timeout: int = 60,
    ) -> None:
        self.show_mac()
        self._is_wifi = net_mode == "WIFI"
        lan_if = None
        if net_mode == "ETH":
            if self._board != M5.BOARD.M5StamP4XHub:
                self.show_error("", "Ethernet is unavailable on this board")
                return
            lan_if = create_hub_lan()

        self._net_if = Startup(network_type=net_mode)
        if self._net_if.connect_network(
            ssid=ssid,
            pswd=pswd,
            lan_if=lan_if,
            protocol=protocol,
            ip=ip,
            netmask=netmask,
            gateway=gateway,
            dns=dns,
        ):
            if self._wifi_led is not None:
                self._wifi_led.blink(500)
            print("Connecting to " + (ssid if self._is_wifi else "Ethernet") + " ", end="")
            start = time.ticks_ms()
            success = False
            animation_frame = 0
            while time.ticks_diff(time.ticks_ms(), start) < timeout * 1000:
                status = self._net_if.connect_status()
                if status == self._net_if.network_got_ip():
                    if self._wifi_led is not None:
                        self._wifi_led.on()
                    access_code = M5Things.accesscode() if M5Things is not None else ""
                    if M5Things is None or access_code:
                        print(" ")
                        print("Local IP: " + self._net_if.local_ip())
                        if access_code:
                            print("=======================")
                            print("Nickname: " + M5Things.nick_name())
                            print("Access Code: " + access_code)
                            print("=======================")
                        self._set_status_color(self.COLOR_GREEN)
                        if access_code:
                            self.show_access_code(access_code)
                        success = True
                        break
                print(".", end="")
                for _ in range(2):
                    self.show_connecting(animation_frame)
                    animation_frame += 1
                    time.sleep_ms(500)

            if not success:
                print(" ")
                self._set_status_color(self.COLOR_RED)
                self.show_error(ssid, "TIMEOUT")
                status = self._net_if.connect_status()
                describe = (
                    self._net_if.wifi_status_str if self._is_wifi else self._net_if.eth_status_str
                )
                message = f"[NET]: {describe(status)}"
                if M5Things is not None:
                    message += f" | [MQTT]: {self._net_if.m5things_status_str(M5Things.status())}"
                print(message)
        else:
            if self._wifi_led is not None:
                self._wifi_led.blink(1000)
            self._set_status_color(self.COLOR_BLUE)
            self.show_error("Not Found", "Please use M5Burner setup :)")
