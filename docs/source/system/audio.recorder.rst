.. currentmodule:: audio

class Recorder
==============

.. include:: ../refs/system.audio.recorder.ref

The recorder can record audio from the microphone and encode the audio into wav or amr format.


class audio.Recorder
--------------------

Constructors
------------

.. class:: audio.Recorder(sample=8000, bits=16, stereo=False)

    Create a Recorder object.

    :param int sample: The sample rate of the audio data. The range is 8000-96000.
    :param int bits: The bits of the audio data. Only ``16`` is supported.
    :param bool stereo: Whether to record stereo.

    UIFLOW2:

        |init.png|


Methods
-------

.. method:: Recorder.record(uri: str, time: int, sync=True)

    Record audio from the microphone to a file.

    :param str uri: The uri of the audio file. e.g. "file://flash/test.amr", "file://sd/test.wav".
        The suffix selects the format; ``.wav`` and ``.amr`` are supported.
    :param int time: The duration of the recording, The unit is seconds.
    :param bool sync: Whether to record synchronously.

    With ``sync=True`` the call blocks for ``time`` seconds. With
    ``sync=False`` the call returns immediately: if ``time`` is greater than
    ``0``, recording stops after ``time`` seconds; if ``time`` is ``0``,
    recording continues until :meth:`Recorder.stop` is called. There is no
    completion callback, so poll :meth:`Recorder.is_recording` to detect that
    recording has stopped.

    :return: ``True`` if the recording pipeline started, ``False`` otherwise.
    :rtype: bool

    UIFLOW2:

        |record_local_file.png|

        |record_sdcard_file.png|

.. method:: Recorder.create_pcm_buf(time) -> bytearray

    Create a buffer to store the audio data. The audio data is in PCM format.

    The length of the data buffer is :math:`sample * bits / 8 * channels * time`,
    where ``channels`` is 1 for mono and 2 for stereo.

    :param int time: The duration of the recording, The unit is seconds.

    :return: The buffer to store the audio data.
    :rtype: bytearray

    UIFLOW2:

        |create_pcm_buf.png|


.. method:: Recorder.record_into(buf, sync=True)

    Record raw audio from the microphone into a buffer.

    The sample rate, bit depth and channel count come from the constructor or
    :meth:`Recorder.config`, and recording continues until ``buf`` is full.

    :param bytearray buf: A writable buffer for PCM data. Use
        :meth:`Recorder.create_pcm_buf` to allocate a suitable buffer.
    :param bool sync: Whether to record synchronously. With ``False``,
        the call returns immediately. Keep a reference to ``buf`` and do
        not overwrite or resize it until :meth:`Recorder.is_recording`
        returns ``False``.

    :return: ``True`` if the recording pipeline started, ``False`` otherwise.
    :rtype: bool

    UIFLOW2:

        |record_into.png|


.. method:: Recorder.pause()

    Pause the Recorder.

    UIFLOW2:

        |pause.png|


.. method:: Recorder.resume()

    Resume the Recorder.

    UIFLOW2:

        |resume.png|


.. method:: Recorder.stop()

    Stop the Recorder.

    UIFLOW2:

        |stop.png|


.. method:: Recorder.rms() -> float

    Get the root mean square of the audio data.

    This method first stops any recording in progress, then captures a short
    sample to measure.

    :return: The root mean square of the audio data. The unit is dB.
    :rtype: float

    UIFLOW2:

        |rms.png|


.. method:: Recorder.volume() -> int

    Get the volume of the audio data.

    This method first stops any recording in progress, then captures a short
    sample to measure.

    :return: The volume of the audio data. The range is 0-100.
    :rtype: int

    UIFLOW2:

        |volume.png|


.. method:: Recorder.is_recording() -> bool

    Check whether the recording pipeline exists.

    ``is_running()`` is an alias for this method. Pausing a recording
    keeps the pipeline in place, so the result can still be ``True``
    while recording is paused.

    :return: ``True`` if the recording pipeline exists, ``False`` otherwise.
    :rtype: bool

    UIFLOW2:

        |is_recording.png|


.. method:: Recorder.config(sample=8000, bits=16, stereo=False)

    Configure the Recorder for the following recordings.

    :param int sample: The sample rate of the audio data. The range is 8000-96000.
    :param int bits: The bits of the audio data. Only ``16`` is supported.
    :param bool stereo: Whether to record stereo.

    The new settings apply to later :meth:`Recorder.record` and
    :meth:`Recorder.record_into` calls. A recording that is already running
    keeps its current settings.

    :return: ``None``

    UIFLOW2:

        |config.png|
