Atomic Speaker Base
===================

.. sku: A098

.. include:: ../refs/base.speaker.ref

The following products are supported:

    |Atomic Speaker Base|

Below is the detailed support for Speaker on the host:

.. table::
    :widths: auto
    :align: center

    +-----------------+---------+---------+
    |Controller       | NS4168  | SDCard  |
    +=================+=========+=========+
    | Atom Echo       | |O|     | |O|     |
    +-----------------+---------+---------+
    | Atom Lite       | |S|     | |S|     |
    +-----------------+---------+---------+
    | Atom Matrix     | |O|     | |S|     |
    +-----------------+---------+---------+
    | AtomS3          | |O|     | |S|     |
    +-----------------+---------+---------+
    | AtomS3 Lite     | |S|     | |S|     |
    +-----------------+---------+---------+
    | AtomS3R         | |S|     | |S|     |
    +-----------------+---------+---------+
    | AtomS3R-CAM     | |S|     | |S|     |
    +-----------------+---------+---------+
    | AtomS3R-Ext     | |S|     | |S|     |
    +-----------------+---------+---------+

.. |S| unicode:: U+2705
.. |O| unicode:: U+2B55

|S|: Supported.

|O|: Optional, It conflicts with some internal resource of the host.

Before running either example, download
:download:`66.wav <../../../examples/module/audio/66.wav>`. Save a copy
as ``/flash/res/audio/66.wav`` on the board and another as ``/sd/66.wav``
in the root directory of the microSD card. Insert the card before
powering on the board.

Micropython Example:

    .. literalinclude:: ../../../examples/base/speaker/atoms3_speaker_example.py
        :language: python
        :linenos:


UIFLOW2 Example:

    |example.png|


.. only:: builder_html

    |atoms3_speaker_example.m5f2|


class SpeakerBase
------------------

Constructors
------------

.. class:: SpeakerBase(_id, sck, ws, sd)

    Create an SpeakerBase object.

    :param int _id: The I2S port number.
    :param int sck: The I2S SCK pin.
    :param int ws: The I2S WS pin.
    :param int sd: The I2S DI pin.

    UIFLOW2:

        |SpeakerBase.png|

    Micropython::

        from base import SpeakerBase

        # atoms3 lite / atoms3 / atoms3r / atoms3r-cam / atoms3-ext
        spk = SpeakerBase(1, 5, 39, 38)

        # atom lite / atom matrix / atom echo
        spk = SpeakerBase(1, 22, 21, 25)

    SpeakerBase class inherits M5.Speaker class, See :ref:`hardware.Speaker.Methods <hardware.Speaker.Methods>` for more details.


SDCard
------

The examples mount the card using ``hardware.SDCard``, then play the
WAV file from flash first and the copy on the card second. See
:doc:`../hardware/sdcard` for the mounting function, interface selection
and built-in microSD pin assignments.
