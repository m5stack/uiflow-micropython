#############
Cardputer Adv
#############

.. include:: ../refs/controllers.cardputer_adv.ref

Support the following products:

    |Cardputer Adv|

.. py:currentmodule:: hardware.matrix_keyboard

Cardputer Adv provides a built-in I2C keyboard controller. In UiFlow2
MicroPython, use ``MatrixKeyboard`` as the high-level keyboard interface. It
automatically selects the correct keyboard backend for Cardputer and Cardputer
Adv.


MicroPython Example
-------------------

polling keyboard input
^^^^^^^^^^^^^^^^^^^^^^

Call ``kb.tick()`` in each loop to scan the Cardputer keyboard. On Cardputer
Adv the I2C controller supplies key events automatically, so the same loop
works on both models.

Use ``key is not None`` so the example also prints ``0``. Both ``get_key()``
and ``get_string()`` consume one queued value per call.

.. code-block:: python

    import time
    import M5
    from hardware import MatrixKeyboard

    M5.begin()
    kb = MatrixKeyboard()

    while True:
        kb.tick()
        key = kb.get_key()
        if key is not None:
            print(key)
        time.sleep_ms(20)

callback keyboard input
^^^^^^^^^^^^^^^^^^^^^^^

Read the queued codes from ``kb`` in the callback. Use ``repr()`` to make
control characters visible. For example, pressing Enter prints ``10``
followed by the representation of a newline.

.. code-block:: python

    import time
    import M5
    from hardware import MatrixKeyboard

    M5.begin()
    kb = MatrixKeyboard()

    def key_event(_):
        while kb.is_pressed():
            key = kb.get_key()
            print(key, repr(chr(key)))

    kb.set_callback(key_event)

    while True:
        kb.tick()
        time.sleep_ms(20)


.. _cardputer-adv-key-codes:

Key codes
---------

``MatrixKeyboard.get_key()`` returns the next integer in the queue, or
``None`` if the queue is empty. These codes are distinct from USB HID usage
IDs.

Cardputer scans the keyboard when you call ``tick()``. When the number of
held keys changes, it can queue a key that is still down. For example, hold
``Ctrl``, press ``A``, then release ``Ctrl`` while holding ``A``. With a
scan after each step, you read ``65`` (A) and then ``97`` (a).

Cardputer Adv queues each press, including modifier keys, and skips
releases. The same sequence gives ``128`` for ``Ctrl`` and ``97`` for ``A``.
Releasing ``Ctrl`` adds no code.

Printable keys
^^^^^^^^^^^^^^

The table shows the code for the printable key itself. On Cardputer Adv,
pressing ``Shift`` first queues ``129`` before the code in the last column.

.. list-table:: Printable key codes
    :header-rows: 1
    :widths: auto

    * - Keys
      - No modifier
      - With ``Shift``
    * - ``A``--``Z``
      - 97--122 (0x61--0x7A)
      - 65--90 (0x41--0x5A)
    * - ``1``--``9``, ``0``
      - 49--57, 48 (0x31--0x39, 0x30)
      - ``!`` ``@`` ``#`` ``$`` ``%`` ``^`` ``&`` ``*`` ``(`` ``)``
    * - :literal:`\``
      - 96 (0x60)
      - 126 (0x7E, ``~``)
    * - ``-``
      - 45 (0x2D)
      - 95 (0x5F, ``_``)
    * - ``=``
      - 61 (0x3D)
      - 43 (0x2B, ``+``)
    * - ``[``
      - 91 (0x5B)
      - 123 (0x7B, ``{``)
    * - ``]``
      - 93 (0x5D)
      - 125 (0x7D, ``}``)
    * - ``\``
      - 92 (0x5C)
      - 124 (0x7C, ``|``)
    * - ``;``
      - 59 (0x3B)
      - 58 (0x3A, ``:``)
    * - ``'``
      - 39 (0x27)
      - 34 (0x22, ``"``)
    * - ``,``
      - 44 (0x2C)
      - 60 (0x3C, ``<``)
    * - ``.``
      - 46 (0x2E)
      - 62 (0x3E, ``>``)
    * - ``/``
      - 47 (0x2F)
      - 63 (0x3F, ``?``)

Special keys and modifiers
^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table:: Special key codes
    :header-rows: 1
    :widths: auto

    * - Key
      - Cardputer
      - Cardputer Adv
    * - ``Enter``
      - 10 (0x0A)
      - 10 (0x0A)
    * - ``Backspace``
      - 8 (0x08)
      - 8 (0x08)
    * - ``Space``
      - 32 (0x20)
      - 32 (0x20)
    * - ``Tab``
      - 9 (0x09)
      - 43 (0x2B)
    * - ``FN`` alone
      - no event
      - 0 (0x00)
    * - ``Shift`` alone
      - no event
      - 129 (0x81)
    * - ``Ctrl`` alone
      - no event
      - 128 (0x80)
    * - ``Opt`` alone
      - no event
      - 254 (0xFE)
    * - ``Alt`` alone
      - no event
      - 130 (0x82)

Use ``is_key_pressed()`` to check whether a key is held, even after reading
its code. Both models accept ``0x80`` for Ctrl, ``0x81`` for Shift, ``0x82``
for Alt and ``0xFE`` for Opt.

On Cardputer, ``is_key_pressed(0xFF)`` detects ``FN`` after a scan. On
Cardputer Adv it returns ``False`` even while ``FN`` is held. Other
combinations also queue ``0``, so this value alone cannot identify ``FN``.

FN combinations
^^^^^^^^^^^^^^^

Start with an empty queue. Hold ``FN``, then press the second key. On
Cardputer, call ``tick()`` after each press. Arrows show the values returned
by successive calls to ``get_key()``, including the initial ``0`` for ``FN``
on Cardputer Adv.

.. list-table:: Queued codes with FN
    :header-rows: 1
    :widths: auto

    * - Second key
      - Cardputer
      - Cardputer Adv
    * - :literal:`\`` (Esc)
      - 27
      - 0 → 27
    * - ``;`` (Up)
      - 181
      - 0 → 181
    * - ``,`` (Left)
      - 180
      - 0 → 180
    * - ``.`` (Down)
      - 182
      - 0 → 182
    * - ``/`` (Right)
      - 183
      - 0 → 183
    * - ``Backspace``
      - no event
      - 0 → 127
    * - ``Tab``
      - 9
      - 0 → 0
    * - ``2``
      - no event
      - 0 → 50
    * - Any other second key
      - no event
      - 0 → 0

Modifier combinations
^^^^^^^^^^^^^^^^^^^^^

On Cardputer, ``Ctrl`` acts like ``Shift`` on letters, digits and
punctuation. For example, ``Ctrl`` + ``A`` gives ``65`` (A) and ``Ctrl`` +
``1`` gives ``33`` (!). On Cardputer Adv, ``Ctrl`` queues ``128`` and leaves
the next character unchanged. The same combinations give ``128 → 97`` and
``128 → 49``.

``Opt`` and ``Alt`` leave the next character unchanged on both models. On
Cardputer Adv, you also receive the modifier code first.


**API**
-------

MatrixKeyboard
^^^^^^^^^^^^^^

.. py:class:: MatrixKeyboard()

    Create the built-in keyboard interface for the current host. On Cardputer
    Adv, the keyboard is connected through the internal I2C keyboard controller.


.. py:method:: MatrixKeyboard.get_key() -> int | None

    Return the next queued code, including ``0``, or ``None`` if the queue
    is empty.

    Printable keys return ASCII key codes. Use this method for non-printable
    keys and navigation keys. See :ref:`cardputer-adv-key-codes` for the full
    key-code tables, including the values that differ between Cardputer and
    Cardputer Adv.


.. py:method:: MatrixKeyboard.get_string() -> str | None

    Return the next pressed key as a one-character string, or ``None`` when no
    key event is pending.

    This method converts the value returned by ``get_key()`` with ``chr()``.
    Use ``get_key()`` instead when the key code is more useful than a string.
    On Cardputer Adv, ``Tab`` returns ``"+"`` because its key code is 43.


.. py:method:: MatrixKeyboard.is_pressed() -> bool

    Return ``True`` when at least one key event is waiting to be read.


.. py:method:: MatrixKeyboard.is_key_pressed(keycode: int) -> bool

    Return ``True`` when the specified key code is currently pressed.

    On Cardputer Adv, ``is_key_pressed(0x1B)`` detects Esc while you hold
    both ``FN`` and the grave accent key (:literal:`\``).


.. py:method:: MatrixKeyboard.set_callback(handler) -> None

    Register a callback to read queued key codes.

    The handler receives a ``MatrixKeyboard`` instance on Cardputer and a
    ``KeyboardI2C`` instance on Cardputer Adv. To share a handler between
    models, read from the ``MatrixKeyboard`` instance you created.


.. py:method:: MatrixKeyboard.tick() -> None

    Update the scanned keyboard state.

    Cardputer Adv receives key events from the I2C keyboard controller, so this
    method is not required for polling on Cardputer Adv. It can remain in shared
    Cardputer/Cardputer Adv loops.


.. py:method:: MatrixKeyboard.deinit() -> None

    Release the keyboard resources and clear pending key events.
