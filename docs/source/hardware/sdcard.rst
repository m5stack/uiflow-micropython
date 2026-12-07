SDCard
======

.. include:: ../refs/hardware.sdcard.ref

UiFlow2 does not automatically mount the built-in microSD card at boot.
Mount the card at ``/sd`` before accessing it. This mount is separate from
``/flash/res``. Use ``open()`` to read and write files and
:mod:`os <micropython:os>` to manage directories.

``hardware.SDCard`` configures the interface, mounts the card and returns
``None``. It does not detect the board or choose its pins. For SDMMC
connections that need custom ``cmd`` or ``data`` pins, use
:class:`machine.SDCard <micropython:machine.SDCard>` and mount the card
yourself. The wrapper does not accept these two arguments.

Built-in microSD slots
----------------------

The pin numbers below are GPIO numbers. ``slot`` is the argument to pass
to the driver. Use the table for your board's interface.

**SPI connections**

.. list-table::
    :header-rows: 1
    :widths: 31 10 10 10 10 10

    * - Controller
      - ``slot``
      - SCK
      - MOSI
      - MISO
      - CS
    * - Basic / Gray / Fire
      - 2
      - 18
      - 23
      - 19
      - 4
    * - Core2, Tough
      - 2
      - 18
      - 23
      - 38
      - 4
    * - Paper
      - 2
      - 14
      - 12
      - 13
      - 4
    * - CoreS3, CoreS3-SE, StackChan
      - 3
      - 36
      - 37
      - 35
      - 4
    * - StamPLC
      - 3
      - 7
      - 8
      - 9
      - 10
    * - PaperColor
      - 3
      - 15
      - 13
      - 14
      - 47
    * - PaperS3, PaperDIY
      - 3
      - 39
      - 38
      - 40
      - 47
    * - CoreP4X
      - 3
      - 10
      - 7
      - 8
      - 50
    * - ToughC5
      - 2
      - 9
      - 7
      - 8
      - 10
    * - CoreMatrix
      - 2
      - 25
      - 27
      - 26
      - 28

**SDMMC connections**

.. list-table::
    :header-rows: 1
    :widths: 28 9 10 8 8 7 7 7 7

    * - Controller
      - ``slot``
      - ``width``
      - CLK
      - CMD
      - D0
      - D1
      - D2
      - D3
    * - Tab5, Tab5X
      - 0
      - 4
      - 43
      - 44
      - 39
      - 40
      - 41
      - 42
    * - Cardputer, Cardputer-Adv
      - 1
      - 1
      - 40
      - 14
      - 39
      - —
      - —
      - —
    * - Capsule
      - 1
      - 1
      - 14
      - 12
      - 39
      - —
      - —
      - —
    * - PaperMono
      - 1
      - 4
      - 13
      - 12
      - 11
      - 10
      - 9
      - 8

For SDMMC, pass the clock pin as ``sck``. List the data pins in order
from D0, with exactly ``width`` entries. A dash marks a line unused in
the mode shown. A 1-bit connection uses only D0. For example, pass
``data=(39,)`` for Cardputer. For 4-bit mode, use
``data=(39, 40, 41, 42)`` on Tab5 and Tab5X or ``data=(11, 10, 9, 8)`` on
PaperMono. Do not pass SPI arguments ``miso``, ``mosi`` or ``cs`` in SDMMC mode.

Mounting a card
---------------

Insert the card with the board powered off. Start with ``/sd`` unmounted
and run only the example for your interface.

**SPI on CoreS3, CoreS3-SE or StackChan**

.. code-block:: python

    import os
    from hardware import SDCard

    SDCard(slot=3, sck=36, mosi=37, miso=35, cs=4)
    print(os.listdir("/sd"))

The directory listing confirms that the card is readable. The card
stays mounted after this example.

.. note::

    On each call, ``hardware.SDCard`` tries to unmount ``/sd`` and then
    deinitialize the interface it previously created. If unmounting
    fails, it skips deinitialization. It prints any error from these
    two steps and still attempts a new mount. On the first call you
    may see ``[Errno 22] EINVAL`` because nothing was mounted. Check
    whether the new mount succeeded before using the card.

**1-bit SDMMC on Cardputer or Cardputer-Adv**

Keep a reference to the card object. This example lists the root
directory, unmounts the card and then releases the interface.

.. code-block:: python

    import machine
    import os

    card = machine.SDCard(slot=1, width=1, sck=40, cmd=14, data=(39,))
    try:
        card.info()
        os.mount(card, "/sd")
    except OSError:
        card.deinit()
        raise

    try:
        print(os.listdir("/sd"))
    finally:
        os.umount("/sd")
        card.deinit()

Changing cards
--------------

Close all open files on the card and change to a directory outside
``/sd``. If the card is still mounted, as in the SPI example, unmount
it before removing it.

.. code-block:: python

    import os

    os.chdir("/flash")
    os.umount("/sd")

If unmounting fails, leave the card in place and resolve the error.
After a successful unmount, power off the board, change the card,
then mount the new card after startup.

**API**
-------

.. function:: SDCard(slot=1, width=1, cd=None, wp=None, sck=None, miso=None, mosi=None, cs=None, freq=20000000)

    Initialize the interface and mount the card at ``/sd``.

    :param int slot: Select the interface. On ESP32-S3 and ESP32-P4, ``0``
        and ``1`` select SDMMC. On ESP32, only ``1`` selects SDMMC.
        Use ``2`` or ``3`` for SPI. On ESP32-C5, ESP32-C6 and ESP32-C61
        with SD card support, only ``2`` is available. The default is ``1``.
    :param int width: SDMMC bus width in bits. Use ``1`` (default) or ``4``
        for the cards above. The driver accepts ``8`` only with ``slot=0``.
        SPI ignores this argument.
    :param int cd: The card-detect pin to use. The default value is None.
    :param int wp: The write-protect pin to use. The default value is None.
    :param int sck: SPI clock pin, or the SDMMC clock pin on chips that
        support remapping. The default is ``None``.
    :param int miso: The SPI miso pin. The default value is None.
    :param int mosi: The SPI mosi pin. The default value is None.
    :param int cs: The SPI chip-select pin. The default value is None.
    :param int freq: The interface frequency in Hz. The default value is
        20000000.

    :return: None

    :raises ValueError: The slot is out of range for the chip, the pin
        arguments do not match the selected interface, or a required SPI pin is
        missing.
    :raises OSError: The card cannot be initialized or mounted.

    UiFlow2 Code Block:

        |SDCard.png|
