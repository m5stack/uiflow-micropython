# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT
from unit.asr import ASRUnit


class ASRModule(ASRUnit):
    """Voice recognition hardware module.

    The UART is fixed at 115200 baud, 8 data bits, no parity, and 1 stop bit.

    :param int id: UART peripheral ID (0, 1, or 2). Default is 2; this is not a Grove port name.
    :param int tx: TX GPIO pin number.
    :param int rx: RX GPIO pin number.
    :param bool verbose: Enable verbose output. Default is False.

    UiFlow2 Code Block:

        |init.png|

    MicroPython Code Block:

        .. code-block:: python

            from module import ASRModule

            # UART2, RX on pin 1, TX on pin 2
            asr = ASRModule(id=2, tx=2, rx=1)
    """

    def __init__(self, id=2, tx=-1, rx=-1, verbose: bool = False):
        super().__init__(id, port=(rx, tx), verbose=verbose)
