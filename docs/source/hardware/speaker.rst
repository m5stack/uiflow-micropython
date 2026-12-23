.. _hardware.Speaker:

Speaker
=======

.. include:: ../refs/system.ref
.. include:: ../refs/hardware.speaker.ref


The Speaker is used to control the built-in speaker inside the host device.
Below is the detailed support for Speaker on the host:

.. table::
    :widths: auto
    :align: center

    +-----------------+---------+---------+---------+
    |Controller       | NS4168  | AW88298 | Buzzer  |
    +=================+=========+=========+=========+
    | AirQ            |         |         | |S|     |
    +-----------------+---------+---------+---------+
    | Atom Echo       | |S|     |         |         |
    +-----------------+---------+---------+---------+
    | Atom Lite       |         |         |         |
    +-----------------+---------+---------+---------+
    | Atom Martrix    |         |         |         |
    +-----------------+---------+---------+---------+
    | AtomS3          |         |         |         |
    +-----------------+---------+---------+---------+
    | AtomS3 Lite     |         |         |         |
    +-----------------+---------+---------+---------+
    | AtomS3U         |         |         |         |
    +-----------------+---------+---------+---------+
    | AtomU           |         |         |         |
    +-----------------+---------+---------+---------+
    | Basic           |         |         |         |
    +-----------------+---------+---------+---------+
    | Capsule         |         |         | |S|     |
    +-----------------+---------+---------+---------+
    | Cardputer       | |S|     |         |         |
    +-----------------+---------+---------+---------+
    | Core2           | |S|     |         |         |
    +-----------------+---------+---------+---------+
    | CoreInk         | |S|     |         |         |
    +-----------------+---------+---------+---------+
    | CoreS3          |         | |S|     |         |
    +-----------------+---------+---------+---------+
    | Dial            |         |         | |S|     |
    +-----------------+---------+---------+---------+
    | DinMeter        |         |         | |S|     |
    +-----------------+---------+---------+---------+
    | Fire            |         |         |         |
    +-----------------+---------+---------+---------+
    | Paper           |         |         |         |
    +-----------------+---------+---------+---------+
    | Stamp PICO      |         |         |         |
    +-----------------+---------+---------+---------+
    | StampS3         |         |         |         |
    +-----------------+---------+---------+---------+
    | Station         |         |         |         |
    +-----------------+---------+---------+---------+
    | StickC          |         |         | |S|     |
    +-----------------+---------+---------+---------+
    | StickC PLUS     |         |         | |S|     |
    +-----------------+---------+---------+---------+
    | StickC PLUS2    |         |         | |S|     |
    +-----------------+---------+---------+---------+
    | TOUGH           | |S|     |         |         |
    +-----------------+---------+---------+---------+

Additional controller support:

.. list-table::
    :header-rows: 1

    * - Controller
      - Speaker path
    * - StopWatch
      - ES8311 codec and AW8737A amplifier; ``M5.Speaker``.
    * - StickS3
      - ES8311 codec and AW8737A amplifier; ``M5.Speaker``.

Upload ``poweron_2_5s.wav`` to
``/flash/res/audio/`` before running the example, or change its path to an
existing compatible WAV. See
`Resource Files and Paths <../quick-reference/resource-files.html>`_.

.. |S| unicode:: U+2714


Micropython Example:

    .. literalinclude:: ../../../examples/hardware/speaker/cores3_speaker_example.py
        :language: python
        :linenos:


UIFLOW2 Example:

    |example.png|


.. only:: builder_html

    |cores3_speaker_example.m5f2|

    :download:`poweron_2_5s.wav <../../../examples/hardware/speaker/poweron_2_5s.wav>`

.. _speaker-pcm-playback:

PCM Playback
------------

Use ``M5.Speaker.tone()`` to generate a single tone, ``M5.Speaker.playWav()``
to play a complete WAV file buffered in memory, or ``M5.Speaker.playRaw()``
to play PCM samples without a file header. ``M5.Speaker.playWavFile()``
takes the path to a WAV file on the device.

Use a board with PCM playback, such as CoreS3, Core2, Cardputer,
Cardputer Adv, or StickS3. See :meth:`Speaker.playRaw` for a 440 Hz
example using a signed 16-bit buffer.


class Speaker
-------------

.. important::

    Methods of the Speaker Class heavily rely on ``M5.begin()`` |M5.begin.png| and ``M5.update()`` |M5.update.png|.

    All calls to methods of Speaker objects should be placed after ``M5.begin()`` |M5.begin.png|, and ``M5.update()`` |M5.update.png| should be called in the main loop.

.. note::

    Speaker is registered in the ``M5`` module, **not** in the ``hardware``
    module. Use ``from M5 import *`` to make ``Speaker`` available. Do not
    write ``from hardware import Speaker``.

.. note::

    The built-in PWM buzzers on CoreMatrix and ToughC5 support one tone at
    a time through ``tone()``. They cannot play PCM or WAV audio. The mixing
    and queue descriptions below apply to devices with PCM playback.

.. _hardware.Speaker.Methods:

Methods
-------

.. method:: Speaker.config([cfg])
            Speaker.config('param')
            Speaker.config(param=value)

    Get or set the parameters of the Speaker object.

    UIFLOW2:

        Read property:

            ==================  ===========  ===========
            Parameter           Type         Description
            ==================  ===========  ===========
            pin_data_out        (integer)    Serial data line of I2S, representing audio data in binary complement.
            pin_bck             (integer)    Serial clock line of I2S, corresponding to each bit of digital audio data.
            pin_ws              (integer)    Frame clock of I2S, used to switch left and right channel data.
            sample_rate         (integer)    Target sampling rate of output audio.
            stereo              (boolean)    Use stereo output.
            buzzer              (boolean)    Use single GPIO buzzer.
            use_dac             (boolean)    Use DAC speaker.
            dac_zero_level      (integer)    Zero level reference value when using DAC.
            magnification       (integer)    Multiplier of the input value.
            dma_buf_len         (integer)    DMA buffer length of I2S.
            dma_buf_count       (integer)    Number of DMA buffers of I2S.
            task_priority       (integer)    Priority of background tasks.
            task_pinned_core    (integer)    CPU used by background tasks.
            i2s_port            (integer)    I2S port.
            ==================  ===========  ===========

            Python::

                Speaker.config("sample_rate")

            |get_config.png|
            |get_config1.png|

        Set property:

            Python::

                Speaker.config(sample_rate=44100)

            |set_config.png|
            |set_config1.png|


.. method:: Speaker.begin() -> bool

    Start the Speaker function. Returns True if successful.

    UIFLOW2:

        |begin.png|


.. method:: Speaker.end() -> None

    Disable the Speaker.

    UIFLOW2:

        |end.png|


.. method:: Speaker.isRunning() -> bool

    Check if the Speaker is running. Returns a boolean value.

    UIFLOW2:

        |isRunning.png|


.. method:: Speaker.isEnabled() -> bool

    Check if the Speaker is enabled. Returns a boolean value.

    UIFLOW2:

        |isEnabled.png|


.. method:: Speaker.isPlaying([channel]) -> bool|int

    Check if the Speaker is playing sound. Without ``channel``, returns a
    boolean value.

    With a virtual channel number (0 to 7), the result is an integer.
    For PCM playback, ``0`` means idle, ``1`` means one slot is occupied,
    and ``2`` means both slots are occupied. On CoreMatrix and ToughC5,
    the built-in buzzer reports only ``0`` (idle) or ``1`` (playing).

    UIFLOW2:

        |isPlaying.png|


.. method:: Speaker.getPlayingChannels() -> int

    Get the number of channels currently playing.

    UIFLOW2:

        |getPlayingChannels.png|


.. method:: Speaker.setVolume(volume: int) -> None

    Set the master volume level for audio output. ``volume`` accepts volume levels from 0 to 255.

    The 0~255 range is not checked or clamped: the underlying volume is an
    unsigned 8-bit value. For example, ``setVolume(300)`` stores 44,
    and ``setVolume(-1)`` stores 255. Validate the range before calling;
    this differs from ``setVolumePercentage()``, which clamps its ratio.

    UIFLOW2:

        |setVolume.png|


.. method:: Speaker.getVolume() -> int

    Get the master volume level for audio output. Returns volume levels from 0 to 255.

    UIFLOW2:

        |getVolume.png|


.. method:: Speaker.setVolumePercentage(percentage: float) -> None

    Set the master volume level for audio output as a ratio from 0.0 to 1.0. For example, 0.5 means 50% and 1.0 means 100%. Values outside this range are clamped.

    UIFLOW2:

        |setVolumePercentage.png|


.. method:: Speaker.getVolumePercentage() -> float

    Get the master volume level for audio output as a ratio from 0.0 to 1.0, using the same units as ``setVolumePercentage``. For example, 0.5 means 50%.

    UIFLOW2:

        |getVolumePercentage.png|


.. method:: Speaker.setAllChannelVolume(volume: int) -> None

    Set the volume level for all virtual channels. ``volume`` accepts volume levels from 0 to 255.

    UIFLOW2:

        |setAllChannelVolume.png|


.. method:: Speaker.setChannelVolume(channel: int, volume: int) -> None

    Set the volume level for a specific virtual channel.

    Parameters:

        - ``volume`` accepts volume levels from 0 to 255.
        - ``channel`` is the channel to play, ranging from 0 to 7.

    UIFLOW2:

        |setChannelVolume.png|


.. method:: Speaker.getChannelVolume(channel) -> int

    Get the volume level for a specific virtual channel. ``channel`` ranges from 0 to 7.

    UIFLOW2:

        |getChannelVolume.png|


.. method:: Speaker.stop([channel]) -> None

    Stop sound output. If ``channel`` is not specified, stop sound output for
    all channels. ``channel`` accepts values from 0 to 7.

    UIFLOW2:

        |stop.png|


.. method:: Speaker.tone(frequency: int, duration: int, channel: int = 0, stop_current_sound: bool = True) -> None

    Play a simple tone.

    Parameters:

        - ``frequency`` is the frequency of the tone in Hz.
        - ``duration`` is the duration of the tone in milliseconds.
        - ``channel`` selects a virtual channel (0 to 7). The default is ``0``.
        - ``stop_current_sound`` defaults to ``True``, so a new tone interrupts
          the current sound on that channel. On devices with PCM playback,
          set it to ``False`` to queue the tone instead.

    UIFLOW2:

        |tone.png|


.. method:: Speaker.playRaw(raw: bytes | bytearray | array, rate: int = 44100, stereo: bool = False, repeat: int = 1, channel: int = -1, stop_current_sound: bool = False) -> bool

    Play raw PCM data. ``playRaw`` interprets the buffer as signed 16-bit
    little-endian PCM. It does not parse a WAV header.

    .. note::

        For unsigned 8-bit PCM, use a WAV file with ``playWav`` or
        ``playWavFile``. Convert 24-bit PCM to signed 16-bit PCM first.

    Mono samples are stored consecutively. With ``stereo=True``, samples are
    interleaved left/right (L, R, L, R, ...), so each frame is four bytes.
    The buffer length should be a multiple of 2 bytes for mono and 4 bytes
    for stereo.

    The audio task reads directly from ``raw`` without copying it. Keep the
    buffer alive and unchanged until playback has finished or the channel
    has stopped.

    Call ``M5.begin()`` before using the speaker. ``playRaw`` starts the
    speaker if necessary, so calling ``Speaker.begin()`` is optional.

    Parameters:

        - ``raw`` holds the PCM samples, for example an ``array("h")``.
        - ``rate`` is the input sample rate in Hz. Use a positive value.
          The default is ``44100``. The speaker resamples the data to its
          configured output rate.
        - ``stereo`` defaults to ``False`` for mono. Set it to ``True`` for
          interleaved left and right samples.
        - ``repeat`` sets the total number of plays. The default is ``1``.
          Use ``0`` to loop indefinitely.
        - ``channel`` selects one of eight virtual channels (0 to 7), which
          are mixed into the output. It does not select the left or right
          speaker. The default, ``-1``, selects a free channel. If none is
          free, the call returns ``False``.
        - ``stop_current_sound`` defaults to ``False``. On a specified
          channel, the new sound queues after the current one and the call
          may wait for a free slot. Set it to ``True`` to replace the
          current sound on that channel.

    .. note::

        When a sound loops indefinitely (``repeat=0``), a queued sound
        cannot start while the loop continues, even if ``playRaw`` returned
        ``True``. To replace the loop, specify the same channel and pass
        ``stop_current_sound=True``.

    Returns:

        ``True`` if the request was accepted, ``False`` otherwise.

    MicroPython Example:

    .. code-block:: python

        import math
        import M5
        from array import array

        M5.begin()

        sample_rate = 16000
        # 440 Hz, 100 ms of signed 16-bit mono PCM.
        samples = array("h", [
            int(12000 * math.sin(2 * math.pi * 440 * i / sample_rate))
            for i in range(sample_rate // 10)
        ])
        if M5.Speaker.playRaw(
            raw=samples,
            rate=sample_rate,
            stereo=False,
            repeat=1,
            channel=-1,
            stop_current_sound=False,
        ):
            while M5.Speaker.isPlaying():
                M5.update()
        else:
            print("Playback request failed")

    UIFLOW2:

        |playRaw.png|


.. method:: Speaker.playWav(wav_data: bytes | bytearray, repeat: int = 1, ch: int = 0, stop_current_sound: bool = True) -> None

    Play a complete WAV file from memory, including its header. Use
    ``playRaw`` for headerless PCM.

    Parameters:

        - ``wav_data`` contains the complete WAV file. Keep the buffer alive
          and unchanged until playback has finished or the channel has stopped.
        - ``repeat`` sets the total number of plays. The default is ``1``.
          Use ``0`` to loop indefinitely.
        - ``ch`` selects a virtual channel (0 to 7). The default is ``0``.
        - ``stop_current_sound`` defaults to ``True``. Set it to ``False``
          to queue the sound instead of interrupting playback on that channel.

    UIFLOW2:

        |playWav.png|

.. method:: Speaker.playWavFile(path: str, repeat: int = 1, ch: int = 0, stop_current_sound: bool = True) -> None

    Play an existing WAV file from the filesystem. The method does not
    download the file.

    Parameters:

        - ``path`` is the path to the local WAV file.
        - The current firmware accepts ``repeat``, ``ch`` and
          ``stop_current_sound`` but ignores all three. It streams the file
          once on virtual channel ``0`` without interrupting the current sound.

    To control repetition, the channel or interruption, load the complete
    WAV file into memory and use ``playWav()``.

    UIFLOW2:

        |playWavFile.png|
