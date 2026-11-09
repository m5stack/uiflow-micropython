# M5Stack StamP4X Hub

## Overview

- MCU: ESP32-P4NRW32X, chip revision 3.0 or later (`esp_chip_info_t.revision >= 300`)
- Flash: 16 MB
- PSRAM: 32 MB
- Board ID: `157` (`board_M5StamP4XHub`), UiFlow board type `stamp4x_hub`
- Registry name: `stamp4x-hub`

## Build

```bash
cd m5stack
make submodules
make patch
make littlefs
make mpy-cross
make BOARD=M5STACK_StamP4X_Hub pack_all
```

Artifacts are written to `build-M5STACK_StamP4X_Hub/`.

## Display

- 720 x 1280 MIPI-DSI panel, 2 data lanes, DSI bus 0, PHY LDO channel 3 at 2.5 V.
- The panel controller is selected at runtime from the touch firmware version:
  version `1` uses ST7121 (900 Mbps/lane), any other version uses ST7123 (1040 Mbps/lane).
- Touch: ST7123 touch controller at I2C address `0x55` on the internal I2C bus.
- Shared `LCD_RST` / `TP_RST`: GPIO3 (also Grove15 signal A). Touch interrupt: GPIO2.
- Backlight: M5PM1 GPIO3 -> PWM channel 0, 5 kHz, 12-bit; brightness range 0-255.
- M5GFX releases the shared reset line and reads the touch firmware version while
  constructing the display. If that read fails the board is treated as having no
  display and the boot log prints
  `M5StamP4XHub touch firmware version read failed; no display`.

## Buttons

- No runtime button mapping is configured in M5Unified for this board; interaction is touch-only.
- BOOT and RESET are board-level controls; their GPIO mapping and active levels still
  need to be confirmed from the hardware schematic.

## Audio

- No codec, microphone, I2S/PDM path or PA control is enabled by the current board support.

## Power / Backlight

- PMIC: M5PM1 at I2C address `0x6E` on the internal I2C bus.
- IO expander: M5IOE1 at `0x4F`, used to switch the 5 V rails of Grove0-11, 13 and 14.
- Current sense: INA226 at `0x40` (5 mOhm shunt on the Grove 5 V rail). Exposed to
  MicroPython as `M5.Power.Ina226`: `isEnabled()`, `getBusVoltage()` / `getShuntVoltage()`
  in V, `getShuntCurrent()` in A, `getPower()` in W, and `readShuntCurrent()` (returns
  `None` on an I2C failure).
- The RGB LED is driven through the PM1.
- `board.cpp` skips its AXP-style `power_init()` for this board; PM1, IOE1 and INA226 are
  brought up by M5Unified's Power/board class during `M5.begin()`.
- `board_init()` starts M5Unified with `output_power = false`, so the Grove and USB-A 5 V
  outputs stay off until explicitly enabled.

## Ethernet

- PHY: IP101GRI RMII, PHY address `1`, reset GPIO52.
- RMII pins: `MDC GPIO31`, `MDIO GPIO36`, `REF_CLK GPIO32`, `TX_EN GPIO33`, `TXD0 GPIO41`,
  `TXD1 GPIO35`, `CRS_DV GPIO28`, `RXD0 GPIO29`, `RXD1 GPIO30`.
- When Ethernet is selected, both the startup menu and the restart after a
  download use the same IP101GRI wiring and DHCP or static IPv4 settings.
  The headless menu reports connection status over the serial console.

## Other Hardware

- Wi-Fi/BLE coprocessor: ESP32-C6 through ESP-Hosted.
- ESP-Hosted bus: SDIO slot `1`, 4-bit, 40 MHz.
- ESP-Hosted pins: `CMD GPIO44`, `CLK GPIO43`, `D0 GPIO45`, `D1 GPIO46`, `D2 GPIO47`,
  `D3 GPIO48`, coprocessor reset `GPIO42` active high.
- USB-C: full-speed OTG device (CDC REPL and `machine.USBDevice`).
- USB-A: the high-speed USB Host controller supports HID. The driver uses
  M5.Power.setUsbOutput to control USB-A power on the Hub.
- Internal I2C: `SDA GPIO0`, `SCL GPIO1`, shared by PM1, IOE1, INA226, touch and Grove13.

## Grove power

Channels 0 through 15 follow the labels on the Hub. Channel 12 shares the
PM1 charge-enable pin. Channel 15 uses PM1 GPIO2. Invalid channel numbers
raise `ValueError`. A write returns `False` if the board cannot switch the
output. The getter reports the requested switch state. Use the INA226 for
measurements of the shared Grove rail.

```python
import M5

M5.begin()
if M5.getBoard() == M5.BOARD.M5StamP4XHub:
    print("Grove 0 enabled", M5.Power.getGroveOutput(0))
    if M5.Power.Ina226.isEnabled():
        current = M5.Power.Ina226.readShuntCurrent()
        if current is not None:
            print("Grove current (A)", current)
```

To turn off a channel, check the return value of
`M5.Power.setGroveOutput(0, False)` before assuming the write succeeded.
