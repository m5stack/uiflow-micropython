Board Port Pins
===============

These are the default Port A pin assignments in M5Unified. Some boards
use the default mapping for their chip. Check the board pinout to confirm
which pins are exposed and available for output.

M5Stack, Fire, Paper DIY, and ToughC5 share these pins with the internal
I2C bus. Using a shared pin for LED data can disrupt other devices on
that bus.

.. list-table::
    :header-rows: 1
    :widths: 55 20 25

    * - Board
      - SCL
      - SDA
    * - CoreS3, CoreS3 SE, StackChan
      - 1
      - 2
    * - Core2, Tough
      - 33
      - 32
    * - M5Stack, Fire
      - 22
      - 21
    * - AtomS3, AtomS3R, AtomS3 Lite, AtomS3U
      - 1
      - 2
    * - Atom Lite, Atom Matrix, AtomU, Atom PSRAM
      - 32
      - 26
    * - StampS3, Capsule
      - 15
      - 13
    * - StampS3 Mini
      - 1
      - 2
    * - StampPico
      - 33
      - 32
    * - Cardputer, Cardputer ADV
      - 1
      - 2
    * - StamPLC
      - 1
      - 2
    * - StickC, StickC Plus, StickC Plus2
      - 33
      - 32
    * - StickS3
      - 10
      - 9
    * - Dial, DinMeter, AirQ
      - 15
      - 13
    * - PaperColor
      - 5
      - 4
    * - PaperS3
      - 1
      - 2
    * - Paper DIY
      - 42
      - 41
    * - StopWatch
      - 11
      - 10
    * - ChainCaptain
      - 6
      - 7
    * - Tab5, Tab5X, Unit PoE P4
      - 54
      - 53
    * - CoreP4X
      - 16
      - 18
    * - ToughC5
      - 3
      - 2
    * - PowerHub
      - 16
      - 15
