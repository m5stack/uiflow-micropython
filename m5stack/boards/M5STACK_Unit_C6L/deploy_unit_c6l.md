Program your board using the esptool.py program, found
[here](https://github.com/espressif/esptool).

To put the Unit C6L into 'update mode', hold the button while connecting the USB
cable. It can be released after the connection is made.

If you are putting MicroPython on your board for the first time then you should
first erase the entire flash using:

```bash
esptool.py --chip esp32c6 --port /dev/ttyUSB0 erase_flash
```

## Upgrading from an 8 MB layout

The 16 MB firmware uses `partitions_16mb.csv`. The user filesystem
moves from `0x651000` to `0x820000`. Back up the files under `/flash`
before flashing the new partition table.

From the `m5stack` directory, build the complete image and write it at `0x0`.

```bash
make BOARD=M5STACK_Unit_C6L pack_all
esptool.py --chip esp32c6 --port /dev/ttyUSB0 --baud 460800 write_flash -z 0x0 "build-M5STACK_Unit_C6L/uiflow-$(git rev-parse --short HEAD).bin"
```

Restore your files to `/flash` after the first boot.

For later updates using the same 16 MB layout, `make BOARD=M5STACK_Unit_C6L pack`
builds a merged image that preserves `/flash`.
