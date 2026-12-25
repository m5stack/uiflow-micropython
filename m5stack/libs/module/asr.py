# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT
from unit.asr import ASRUnit


class ASRModule(ASRUnit):
    """Voice recognition hardware module.

    The UART is fixed at 115200 baud, 8 data bits, no parity, and 1 stop bit.

    :param int id: UART peripheral ID (0, 1, or 2). Defaults to 1.
    :param int tx: TX GPIO pin number.
    :param int rx: RX GPIO pin number.
    :param bool verbose: Enable verbose output. Default is False.

    UiFlow2 Code Block:

        |init.png|

    MicroPython Code Block:

        .. code-block:: python

            from module import ASRModule

            # Core2 uses UART2 with RX on GPIO34 and TX on GPIO27.
            asr = ASRModule(id=2, tx=27, rx=34)
    """

    def __init__(self, id=1, tx=-1, rx=-1, verbose: bool = False):
        super().__init__(id, port=(rx, tx), verbose=verbose)
