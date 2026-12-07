
LLM Module
==========

.. include:: ../refs/module.llm.ref

The AX630C-based Module LLM communicates with ``LlmModule`` over UART. The
driver sends JSON commands and reads newline-delimited JSON replies.

.. note::

    The UART instance and pins depend on the host board. Pass ``uart_id``,
    ``tx``, and ``rx`` that match the port the module is connected to.

For the voice assistant preset, call ``begin_voice_assistant()`` directly. It
checks the connection for you. For manual setup, call ``check_connection()``
first so the driver can select the model and input format for your module
firmware.

MicroPython example

.. code-block:: python

    from module import LlmModule

    def on_keyword_detected():
        print("[Keyword] detected")

    def on_asr_data_input(data: str, finish: bool, index: int):
        print(f"[ASR data] {data}")

    def on_llm_data_input(data: str, finish: bool, index: int):
        print(f"[LLM data] {data}")

    module_llm = LlmModule()
    try:
        ready = module_llm.begin_voice_assistant()
    except (AttributeError, ValueError):
        raise RuntimeError("Check the Module LLM firmware version")
    if not ready:
        raise RuntimeError("Voice assistant setup failed")

    module_llm.set_voice_assistant_on_keyword_detected_callback(on_keyword_detected)
    module_llm.set_voice_assistant_on_asr_data_input_callback(on_asr_data_input)
    module_llm.set_voice_assistant_on_llm_data_input_callback(on_llm_data_input)

    while True:
        module_llm.update()

UIFLOW2 Example:

    |example.png|

.. only:: builder_html

    |llm_voice_assistant.m5f2|


Voice Assistant Workflow
------------------------

The preset checks the connection, queries the firmware version and requests a
reset. It then sets up audio, keyword spotting (KWS), automatic speech
recognition (ASR), the language model (LLM) and speech synthesis. Firmware v1.0
uses ``tts_setup()``. Later versions use ``melotts_setup()``.

Start polling with ``update()`` only after ``begin_voice_assistant()`` returns
``True``. Each call reads UART input, runs the registered callbacks and clears
the message list.

.. list-table::
    :widths: 60 40
    :header-rows: 1

    * - Callback
      - Called when
    * - ``set_voice_assistant_on_keyword_detected_callback()``
      - The wake-up keyword is detected.
    * - ``set_voice_assistant_on_asr_data_input_callback()``
      - ASR produces text.
    * - ``set_voice_assistant_on_llm_data_input_callback()``
      - The LLM produces text.

Each voice interaction follows these steps.

1. KWS waits for the wake-up keyword.
2. After the keyword, ASR starts. The speaker must start speaking within
   ``rule1`` seconds (the "wake-up no content timeout").
3. ASR ends after ``rule2`` seconds of silence (the "ASR no content timeout"),
   or after ``rule3`` seconds in total (the "ASR max recognition timeout").
4. The recognized text is passed to the LLM, and the LLM stream is passed to
   TTS. TTS output is handled by the module.
5. KWS starts listening again.

Say the wake word again for the next turn. Pausing ``update()`` pauses reads
and callbacks on the host. The module receives no stop command.

To end the tasks on the module, call ``sys_reset(True)`` and check for a return
value of ``0``. This resets all module tasks. To restart the preset, call
``begin_voice_assistant()`` again.

The preset uses the default ASR timings (``rule1=2.4``, ``rule2=1.2``,
``rule3=30.0``). To change how long the module waits after the wake word, how
much silence ends an utterance, or the maximum utterance length, configure ASR
manually with ``asr_setup()`` instead of using the preset.

This Python class does not store conversation history. Each ASR result is
forwarded to the current LLM work, and whether previous turns affect a new
answer depends on the module firmware. Call ``sys_reset()`` and set up the
pipeline again to clear the module-side state.


Manual Pipeline
---------------

Use a fresh ``LlmModule`` instance for manual operation. Resetting the module
leaves the preset attached to the original Python object. With a fresh
instance, call ``update()``, read ``get_response_msg_list()`` and clear the
list after processing each batch.

In this example, say “你好吉米” and then speak in Chinese. Once ASR finishes, the
module reads back the recognized text with a short acknowledgement. Install the
corresponding Chinese models on the module before starting.

On v1.0, pass ``input="sys.pcm"`` and ``enkws=True`` for ASR and use TTS for
playback. On later firmware, include the KWS task ID in the ASR input list and
use MeloTTS. Always pair each setup method with its own inference method.

.. code-block:: python

    from module import LlmModule
    import time


    def require_id(step, work_id):
        if not work_id:
            raise RuntimeError(step + " setup failed")
        return work_id


    llm = LlmModule()  # UART1, TX 17, RX 16
    if not llm.check_connection():
        raise RuntimeError("Module LLM is not responding")

    version = llm.version
    if not isinstance(version, str) or not version.startswith("v"):
        raise RuntimeError("Could not read the Module LLM version")
    try:
        float(version[1:])
    except ValueError:
        raise RuntimeError("Unsupported Module LLM version: " + version)

    if llm.sys_reset(True) != 0:
        raise RuntimeError("Module LLM reset failed")
    require_id("Audio", llm.audio_setup())

    legacy = version == "v1.0"
    kws_id = require_id("KWS", llm.kws_setup(kws="你好吉米", language="zh_CN"))
    asr_id = llm.asr_setup(
        language="zh_CN",
        input="sys.pcm" if legacy else ["sys.pcm", kws_id],
        enkws=legacy,
        rule1=2.4,
        rule2=1.2,
        rule3=15.0,
    )
    require_id("ASR", asr_id)

    if legacy:
        voice_id = require_id("TTS", llm.tts_setup(language="zh_CN"))
        speak = llm.tts_inference
    else:
        voice_id = require_id("MeloTTS", llm.melotts_setup(language="zh_CN"))
        speak = llm.melotts_inference

    text = ""
    while True:
        llm.update()
        for msg in llm.get_response_msg_list():
            if msg.get("work_id") != asr_id:
                continue
            if msg.get("object") != "asr.utf-8.stream":
                continue
            data = msg.get("data")
            if not isinstance(data, dict):
                continue
            text += data.get("delta", "")
            if data.get("finish"):
                if text:
                    speak(voice_id, "已收到：" + text)
                text = ""
        llm.clear_response_msg_list()
        time.sleep_ms(20)

For ASR without a wake word, skip KWS setup and replace the ASR setup in the
example with the following lines.

.. code-block:: python

    asr_id = llm.asr_setup(language="zh_CN")
    require_id("ASR", asr_id)


Diagnostics
-----------

Use the UART connection for diagnostics. This class has no TCP, USB CDC, SSH,
web or ``taskinfo`` interface.

- Check the connection with ``sys_ping()``. A return value of ``0`` means the
  ping succeeded. Check ``get_version()`` separately if setup fails.
- Check available models with ``ls_mode()``. Before iterating over the result,
  verify that it is a list.
- In manual mode, inspect ``get_response_msg_list()`` after ``update()``. Check
  ``request_id``, ``work_id`` and ``error.code`` before clearing the list.

For system queries such as ``sys_ping()``, ``-97`` means the driver timed out
waiting for a matching reply. The driver skips invalid JSON. A matching system
reply that lacks ``error.code`` yields ``-98``. Setup methods return an empty
string on timeout and can return ``None`` if the reply omits ``work_id``.


class LlmModule
---------------

Constructors
------------

.. class:: LlmModule(uart_id: int=1, tx: int=17, rx: int=16, baudrate: int=115200)

    Initialize the Module LLM UART connection.

    :param int uart_id: UART instance ID. The default is 1.
    :param int tx: UART TX pin. The default is 17.
    :param int rx: UART RX pin. The default is 16.
    :param int baudrate: UART baud rate. The default is 115200 (8N1).

    UIFLOW2:

        |init.png|

Methods
-------

.. method:: LlmModule.update() -> None

    Read pending UART messages, parse them, and dispatch voice-assistant
    callbacks when the preset is active.

    UIFLOW2:

        |update.png|

.. method:: LlmModule.check_connection() -> bool

    Ping the module and store its firmware version for the setup methods.

    :return: ``True`` if the ping succeeded, even if the version query failed.
        Verify that ``version`` holds a firmware string before manual setup.
    :rtype: bool

    UIFLOW2:

        |check_connection.png|

.. method:: LlmModule.get_response_msg_list() -> list

    Read the pending messages. The preset clears this list when it finishes
    dispatching callbacks.

    :return: List of response messages as dictionaries.
    :rtype: list

    UIFLOW2:

        |get_response_msg_list.png|

.. method:: LlmModule.clear_response_msg_list() -> None

    Clear the module's response message list.

    UIFLOW2:

        |clear_response_msg_list.png|

.. method:: LlmModule.sys_ping() -> int

    Send a ping to the system and get the response code.

    :return: 0 on success, or a negative error code.
    :rtype: int

    UIFLOW2:

        |sys_ping.png|

.. method:: LlmModule.sys_reset(wait_reset_finish=True) -> int

    Reset all tasks on the module. The host keeps its preset and callbacks.

    :param bool wait_reset_finish: Whether to wait for reset completion.
    :return: ``0`` on success or an error code. With
        ``wait_reset_finish=False``, the driver waits only for the initial
        reply.
    :rtype: int

    UIFLOW2:

        |sys_reset.png|

.. method:: LlmModule.sys_reboot() -> int

    Reboot the system.

    :return: Result of the reboot command.
    :rtype: int

    UIFLOW2:

        |sys_reboot.png|

.. method:: LlmModule.get_version() -> str | int

    Query the firmware version. Only ``check_connection()`` updates the version
    cached on this instance.

    :return: A version string or an integer status code. The driver maps status
        ``-3`` to ``"v1.0"``.
    :rtype: str or int

.. method:: LlmModule.ls_mode() -> list | int

    Get the models currently loaded on the module.

    :return: A list of dictionaries with ``type`` and ``mode`` keys, or an
        integer status code.
    :rtype: list or int

    UIFLOW2:

        |ls_mode.png|

.. method:: LlmModule.rm_mode(model=None) -> str | None

    Request model removal. To inspect models, use ``ls_mode()``.

    .. warning::

        The driver sends ``sys_rmmode`` but waits for ``llm_rmmode``. A module
        that echoes the request ID can therefore leave the caller waiting for
        about 20 seconds. Removal may have succeeded even if the result is
        empty. Check ``ls_mode()`` before retrying.

    :param str model: Name of the model to remove. The default sends the string
        ``"None"``.
    :return: The matching reply’s ``work_id``, ``None`` if it is missing, or an
        empty string on timeout.
    :rtype: str or None

    UIFLOW2:

        |rm_mode.png|

.. method:: LlmModule.llm_setup(prompt="", model="qwen2.5-0.5B-prefill-20e", response_format="llm.utf-8.stream", input=None, enoutput=True, enkws=None, max_token_len=127, request_id="llm_setup", **kwargs) -> str | None

    Set up the LLM module.

    :param str prompt: System prompt text.
    :param str model: Model name. Firmware v1.0 uses ``qwen2.5-0.5b``
        instead.
    :param str response_format: The response format.
    :param input: Input source or list of sources. ``None`` selects the LLM
        text stream.
    :param bool enoutput: Enable output.
    :param enkws: Link keyword spotting to this work.
    :param int max_token_len: Maximum token length.
    :param str request_id: Request ID.
    :return: Task ID, an empty string on timeout, or ``None`` if the reply
        lacks ``work_id``.
    :rtype: str or None

    UIFLOW2:

        |llm_setup.png|

.. method:: LlmModule.llm_inference(work_id, input_data, request_id="llm_inference") -> int

    Perform inference with the LLM module.

    :param work_id: The work ID returned by ``llm_setup()``.
    :param input_data: The input text.
    :param str request_id: Request ID.
    :return: ``0`` after sending the request. Read the response stream with
        ``update()`` to obtain the generated text.
    :rtype: int

    UIFLOW2:

        |llm_inference.png|

.. method:: LlmModule.audio_setup(capcard=0, capdevice=0, cap_volume=0.5, playcard=0, playdevice=1, play_volume=0.15, request_id="audio_setup", **kwargs) -> str | None

    Set up the audio module.

    :param int capcard: Capture card index.
    :param int capdevice: Capture device index.
    :param float cap_volume: Capture volume.
    :param int playcard: Playback card index.
    :param int playdevice: Playback device index.
    :param float play_volume: Playback volume.
    :param str request_id: Request ID.
    :return: Task ID, an empty string on timeout, or ``None`` if the reply
        lacks ``work_id``.
    :rtype: str or None

    UIFLOW2:

        |audio_setup.png|

.. method:: LlmModule.tts_setup(language="en_US", model="single_speaker_english_fast", response_format="sys.pcm", input=None, enoutput=False, enkws=None, request_id="tts_setup", **kwargs) -> str | None

    Set up the TTS module.

    :param str language: ``"en_US"`` or ``"zh_CN"``. On firmware v1.6 and later
        the current driver overrides the model with
        ``single-speaker-english-fast`` for both languages. Use
        ``melotts_setup(language="zh_CN")`` for Chinese on those versions.
    :param str model: TTS model name. Firmware v1.0 changes the response
        format to ``tts.base64.wav`` automatically.
    :param str response_format: The response format.
    :param input: Input source or list of sources. ``None`` selects
        ``tts.utf-8.stream``.
    :param bool enoutput: Enable output.
    :param enkws: Link keyword spotting to this work.
    :param str request_id: Request ID.
    :return: Task ID, an empty string on timeout, or ``None`` if the reply
        lacks ``work_id``.
    :rtype: str or None

    UIFLOW2:

        |tts_setup.png|

.. method:: LlmModule.tts_inference(work_id, input_data, timeout=0, request_id="tts_inference") -> int

    Speak the given text with the TTS module.

    :param work_id: The work ID returned by ``tts_setup()``.
    :param input_data: The text to speak.
    :param int timeout: Milliseconds to wait for a response. ``0`` sends the
        command without waiting.
    :param str request_id: Request ID.
    :return: With ``timeout=0``, the method returns ``0`` immediately after
        sending. With a positive timeout, it returns the response code or
        ``-97`` on timeout. A return value of ``0`` does not confirm that
        playback has finished.
    :rtype: int

    UIFLOW2:

        |tts_inference.png|

.. method:: LlmModule.melotts_setup(language=None, model="melotts_zh-cn", response_format="sys.pcm", input=None, enoutput=False, enkws=None, request_id="melotts_setup", **kwargs) -> str | None

    Set up MeloTTS for speech synthesis on newer module firmware.

    :param str language: On v1.6 and later, ``"zh_CN"``, ``"ja_JP"`` and
        ``"en_US"`` select the Chinese, Japanese and English models
        respectively. Earlier versions use the model parameter.
    :param str model: The default is ``melotts_zh-cn``, renamed to
        ``melotts-zh-cn`` on v1.6 and later.
    :param str response_format: The response format.
    :param input: Text source. The default is a list containing
        ``"tts.utf-8.stream"``.
    :param bool enoutput: Enable output.
    :param enkws: Optional KWS task ID to add to the input list.
    :param str request_id: Request ID.
    :return: Task ID, an empty string on timeout, or ``None`` if the reply
        lacks ``work_id``.
    :rtype: str or None

.. method:: LlmModule.melotts_inference(work_id, input_data, timeout=0, request_id="tts_inference") -> int

    Speak the given text with MeloTTS.

    :param work_id: The task ID returned by ``melotts_setup()``.
    :param input_data: The text to speak.
    :param int timeout: Milliseconds to wait for a response. ``0`` sends the
        command without waiting.
    :param str request_id: Request ID.
    :return: With ``timeout=0``, the method returns ``0`` immediately after
        sending. With a positive timeout, it returns the response code or
        ``-97`` on timeout. A return value of ``0`` does not confirm that
        playback has finished.
    :rtype: int

.. method:: LlmModule.kws_setup(kws="HELLO", language="en_US", model="sherpa-onnx-kws-zipformer-gigaspeech-3.3M-2024-01-01", response_format="kws.bool", input="sys.pcm", enoutput=True, enaudio=True, request_id="kws_setup", **kwargs) -> str | None

    Set up the KWS module.

    :param str kws: Wake-up keyword to detect.
    :param str language: ``"en_US"`` (default) or ``"zh_CN"``. A Chinese
        language selects the Chinese KWS model.
    :param str model: KWS model name.
    :param str response_format: The response format.
    :param str input: Audio input source.
    :param bool enoutput: Enable output.
    :param bool enaudio: Enable wake-up audio output.
    :param str request_id: Request ID.
    :return: Task ID, an empty string on timeout, or ``None`` if the reply
        lacks ``work_id``.
    :rtype: str or None

    UIFLOW2:

        |kws_setup.png|

.. method:: LlmModule.asr_setup(language="en_US", model="sherpa-ncnn-streaming-zipformer-20M-2023-02-17", response_format="asr.utf-8.stream", input=None, enoutput=True, enkws=None, rule1=2.4, rule2=1.2, rule3=30.0, request_id="asr_setup", **kwargs) -> str | None

    Set up the ASR module.

    :param str language: ``"en_US"`` (default) or ``"zh_CN"``. A Chinese
        language selects the Chinese ASR model.
    :param str model: ASR model name.
    :param str response_format: The response format.
    :param input: Audio source. ``None`` selects ``sys.pcm``. For wake-word
        recognition after v1.0, pass ``["sys.pcm", kws_id]``.
    :param bool enoutput: Enable output.
    :param enkws: On v1.0, set this to ``True`` for keyword activation. Leave
        it unset when the input list already contains the KWS task ID.
    :param float rule1: Seconds to wait for speech after the wake-up keyword
        before the session times out (wake-up no content timeout).
    :param float rule2: Seconds of silence that end the current utterance
        (ASR no content timeout).
    :param float rule3: Maximum seconds for one utterance (ASR max
        recognition timeout).
    :param str request_id: Request ID.
    :return: Task ID, an empty string on timeout, or ``None`` if the reply
        lacks ``work_id``.
    :rtype: str or None

    UIFLOW2:

        |asr_setup.png|

.. method:: LlmModule.get_latest_llm_work_id() -> str | None

    Get latest LLM module work id.

    :return: Latest LLM module work id.
    :rtype: str or None

    UIFLOW2:

        |get_latest_llm_work_id.png|

.. method:: LlmModule.get_latest_audio_work_id() -> str | None

    Get latest Audio module work id.

    :return: Latest Audio module work id.
    :rtype: str or None

    UIFLOW2:

        |get_latest_audio_work_id.png|

.. method:: LlmModule.get_latest_tts_work_id() -> str | None

    Get latest TTS module work id.

    :return: Latest TTS module work id.
    :rtype: str or None

    UIFLOW2:

        |get_latest_tts_work_id.png|

.. method:: LlmModule.get_latest_kws_work_id() -> str | None

    Get latest KWS module work id.

    :return: Latest KWS module work id.
    :rtype: str or None

    UIFLOW2:

        |get_latest_kws_work_id.png|

.. method:: LlmModule.get_latest_asr_work_id() -> str | None

    Get latest ASR module work id.

    :return: Latest ASR module work id.
    :rtype: str or None

    UIFLOW2:

        |get_latest_asr_work_id.png|

.. method:: LlmModule.get_latest_error_code() -> int | str | None

    Read the last value stored by a command that updates this field. Check each
    method’s own return value first.

    :return: Usually an integer. ``rm_mode()`` can store a string or ``None``.
        Setup methods, ``get_version()`` and ``ls_mode()`` leave this field
        unchanged.
    :rtype: int, str or None

    UIFLOW2:

        |get_latest_error_code.png|

.. method:: LlmModule.begin_voice_assistant(wake_up_keyword="HELLO", prompt="", language="en_US") -> bool

    Begin the voice assistant preset. This resets the module and configures
    audio, KWS, ASR, LLM, and TTS.

    :param str wake_up_keyword: The wake-up keyword.
    :param str prompt: The assistant system prompt.
    :param str language: ``"en_US"`` (default) or ``"zh_CN"``.
    :return: ``True`` when all setup calls return task IDs. A failed ping or
        missing task ID yields ``False``. The preset does not check the reset
        result.
    :rtype: bool

    UIFLOW2:

        |begin_voice_assistant.png|

.. method:: LlmModule.set_voice_assistant_on_keyword_detected_callback(on_keyword_detected) -> None

    Set the callback for when the wake-up keyword is detected.

    :param on_keyword_detected: A callback with no arguments, such as
        ``on_keyword_detected()``.

    UIFLOW2:

        |set_voice_assistant_on_keyword_detected_callback.png|

.. method:: LlmModule.set_voice_assistant_on_asr_data_input_callback(on_asr_data_input) -> None

    Set the callback for when ASR data is input.

    :param on_asr_data_input: Called as ``callback(data, finish, index)`` with
        the text fragment, the end-of-stream flag and the fragment index.

    UIFLOW2:

        |set_voice_assistant_on_asr_data_input_callback.png|

.. method:: LlmModule.set_voice_assistant_on_llm_data_input_callback(on_llm_data_input) -> None

    Set the callback for when LLM data is input.

    :param on_llm_data_input: Called as ``callback(data, finish, index)`` with
        the text fragment, the end-of-stream flag and the fragment index.

    UIFLOW2:

        |set_voice_assistant_on_llm_data_input_callback.png|
