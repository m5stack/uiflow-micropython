Atomic TFCard Base
=====================

.. sku: A135/K044

.. include:: ../refs/base.tfcard.ref

``AtomicTFCardBase`` mounts a microSD card in the Atomic TFCard Base
at ``/sd``.

Support the following products:

    ================== =====================
    |Atom TFCard|      |Atomic TFCard Base|
    ================== =====================


UiFlow2 Example
---------------

TFCard mount
^^^^^^^^^^^^^^^^^

To use the version shown here, download
:download:`atoms3r_tfcard_example.m5f2 <../../../examples/base/tfcard/atoms3r_tfcard_example.m5f2>`
and import it into UiFlow2.

The example lists ``/sd`` and checks for an entry named ``sdcard_test``.
If a file or directory with that name already exists, the example
prints a message and skips the test. Otherwise, it creates the
directory, checks its type and removes the new empty directory after
one second.

.. warning::

    Before running an older project, check that both the create and
    remove blocks are inside the branch for a missing directory. An
    older example may remove an existing empty ``/sd/sdcard_test``
    directory.

You can also open |atoms3r_tfcard_example.m5f2| in UiFlow2.
The online project may differ from the download above.

UiFlow2 Code Block:

    |example.png|

Example output:

    The list of entries in ``/sd``, followed by the test results or a
    message that the name is already in use.

MicroPython Example
-------------------

TFCard mount
^^^^^^^^^^^^^^^^^^

The example lists ``/sd`` and checks for an entry named ``sdcard_test``.
If a file or directory with that name already exists, the example
prints a message and skips the test. Otherwise, it creates the
directory, checks its type and removes the new empty directory after
one second.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/base/tfcard/atoms3r_tfcard_example.py
        :language: python
        :linenos:

Example output:

    The list of entries in ``/sd``, followed by the test results or a
    message that the name is already in use.

**API**
-------

AtomicTFCardBase
^^^^^^^^^^^^^^^^

.. function:: AtomicTFCardBase(slot=1, width=1, cd=None, wp=None, sck=None, miso=None, mosi=None, cs=None, freq=20000000)

    This function is an alias of :func:`hardware.SDCard <SDCard>`.
    It mounts the card and returns ``None``. Use ``open()`` to read and
    write files and ``os`` for directory operations. See
    :doc:`../hardware/sdcard` for pin selection and how to change cards.

    :param int slot: Which of the available interfaces to use. The default value is 1.
    :param int width: The bus width for the SD/MMC interface. The default value is 1.
    :param int cd: The card-detect pin to use. The default value is None.
    :param int wp: The write-protect pin to use. The default value is None.
    :param int sck: The SPI clock pin to use. The default value is None.
    :param int miso: The SPI miso pin to use. The default value is None.
    :param int mosi: The SPI mosi pin to use. The default value is None.
    :param int cs: The SPI chip select pin to use. The default value is None.
    :param int freq: The SD/MMC interface frequency in Hz. The default value is 20000000.

    :return: None

    UiFlow2 Code Block:

        |init.png|

    Mount a card on AtomS3R with the same SPI settings as the example
    above.

    MicroPython Code Block:

        .. code-block:: python

            from base import AtomicTFCardBase
            import os

            AtomicTFCardBase(slot=3, width=1, sck=7, miso=8, mosi=6, freq=1000000)
            print(os.listdir("/sd"))
