Button
======

.. include:: ../refs/system.ref
.. include:: ../refs/hardware.button.ref


Call ``M5.begin()`` before using the built-in buttons. A check mark shows a
default button mapping in UiFlow2. A blank cell means no default mapping is
confirmed for that model.

.. table::
    :widths: auto
    :align: center

    +---------------------+------+------+------+--------+--------+
    | Controller          | BtnA | BtnB | BtnC | BtnPWR | BtnEXT |
    +=====================+======+======+======+========+========+
    | AirQ                | |S|  | |S|  |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Atom Echo           | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Atom EchoS3R        | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Atom Lite           | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Atom Matrix         | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | AtomU               | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | AtomS3              | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | AtomS3 Lite         | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | AtomS3R             | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | AtomS3R CAM         |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | AtomS3U             | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Basic / Core / Fire | |S|  | |S|  | |S|  |        |        |
    +---------------------+------+------+------+--------+--------+
    | Capsule             | |S|  | |S|  |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Cardputer           | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Cardputer Adv       | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Chain Captain       | |S|  | |S|  | |S|  | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | Core2               | |S|  | |S|  | |S|  | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | CoreInk             | |S|  | |S|  | |S|  | |S|    | |S|    |
    +---------------------+------+------+------+--------+--------+
    | CoreMatrix          | |S|  | |S|  | |S|  | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | CoreP4X             |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | CoreS3              |      |      |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | Dial                | |S|  | |S|  |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | DinMeter            | |S|  | |S|  |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | DualKey             | |S|  | |S|  |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | NanoC6              | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Nesso N1            | |S|  | |S|  |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Paper               | |S|  | |S|  | |S|  |        |        |
    +---------------------+------+------+------+--------+--------+
    | PaperColor          | |S|  | |S|  | |S|  | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | PaperDIY            | |S|  | |S|  |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | PaperMono           | |S|  | |S|  |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | PaperS3             |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | PowerHub            | |S|  | |S|  |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | StackChan           |      |      |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | StamPLC             | |S|  | |S|  | |S|  |        |        |
    +---------------------+------+------+------+--------+--------+
    | Stamp PICO          | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | StampC5             |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | StampC6             |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | StampP4             |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | StampP4X            |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | StampS3             | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | StampS3Bat          |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | StampS3 Mini        |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Station             | |S|  | |S|  | |S|  | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | StickC              | |S|  | |S|  |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | StickC Plus         | |S|  | |S|  |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | StickC Plus2        | |S|  | |S|  |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | StickS3             | |S|  | |S|  |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | StopWatch           | |S|  | |S|  |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | Tab5                |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Tab5X               |      |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Tough               |      |      |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | ToughC5             |      |      |      | |S|    |        |
    +---------------------+------+------+------+--------+--------+
    | Unit C6L            | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+
    | Unit PoE-P4         | |S|  |      |      |        |        |
    +---------------------+------+------+------+--------+--------+

.. |S| unicode:: U+2714


Button Names
------------

* ``BtnA``, ``BtnB`` and ``BtnC`` are the user buttons. On Core2, tap the
  left, middle or right touch area below the display. On Paper, use the three
  physical buttons.
* On CoreS3, StackChan, Tough, ToughC5, PaperS3, Tab5 and Tab5X, UiFlow2 does
  not map the bottom of the screen to ``BtnA``, ``BtnB`` or ``BtnC`` by
  default. To define your own touch areas, check ``M5.Touch.getCount()`` and
  read ``M5.Touch.getX()`` and ``M5.Touch.getY()`` when a touch is present.
* ``BtnPWR`` represents the power key. On CoreInk and StickC Plus2, it is
  wired to a GPIO pin and supports press and release events. On models where a
  power management chip reports key events, use ``wasClicked()`` or, if
  supported, ``wasHold()``. If the chip reports only clicks and holds, there
  are no separate press or release events. In that case, ``isPressed()``,
  ``isReleased()`` and ``isHolding()`` cannot tell you whether the key is
  still down.
* ``BtnEXT`` is the extra button on the top of CoreInk.
* StickS3 maps the front button ``BtnA`` to GPIO11 and the side button
  ``BtnB`` to GPIO12. See the
  `StickS3 pin map <https://docs.m5stack.com/en/core/StickS3>`_.
* Cardputer and Cardputer Adv map ``BtnA`` to the GPIO0 button. The matrix
  keyboard is available through ``MatrixKeyboard``. See the
  `Cardputer pin map <https://docs.m5stack.com/en/core/Cardputer>`_ and
  `Cardputer Adv pin map <https://docs.m5stack.com/en/core/Cardputer-Adv>`_.


Button Events
-------------

Call ``M5.update()`` once at the start of each loop iteration. It updates the
supported buttons and schedules registered callbacks for detected events. The
following example uses a controller with ``BtnA``.

.. code-block:: python

    import time
    import M5
    from M5 import BtnA

    M5.begin()

    while True:
        M5.update()

        if BtnA.wasPressed():
            print("BtnA pressed")
        if BtnA.wasReleased():
            print("BtnA released")

        time.sleep_ms(10)

Read ``wasPressed()`` and ``wasReleased()`` after ``M5.update()`` and before
the next update. They report transitions between the previous and current
button states. A second update can hide a transition. Use ``isPressed()`` or
``isReleased()`` to check the current state.

Each short press triggers ``wasClicked()`` on release. A double click produces
two such events. To distinguish a single click from a double click, use
``wasSingleClicked()`` and ``wasDoubleClicked()``. These report the result
after the driver finishes counting clicks.

This CoreS3 example displays the power key events reported by ``BtnPWR``.

.. code-block:: python

    import time
    import M5
    from M5 import BtnPWR, Widgets

    def on_click(state):
        label.setText("clicked")

    def on_hold(state):
        label.setText("hold")

    M5.begin()
    Widgets.fillScreen(0x222222)
    label = Widgets.Label("Text", 58, 43, 1.0, 0xffffff, 0x222222, Widgets.FONTS.DejaVu24)

    BtnPWR.setCallback(type=BtnPWR.CB_TYPE.WAS_CLICKED, cb=on_click)
    BtnPWR.setCallback(type=BtnPWR.CB_TYPE.WAS_HOLD, cb=on_hold)

    while True:
        M5.update()
        time.sleep_ms(10)


UIFLOW2 Example:

    |example.png|


.. only:: builder_html

    |button_cores3_example.m5f2|


class Button
------------


.. important::

    Initialize the buttons with ``M5.begin()`` |M5.begin.png| before
    registering callbacks. Keep calling ``M5.update()`` |M5.update.png| in the
    main loop so that the firmware can detect new events.


Methods
-------

.. method:: Button.isHolding()

    Returns whether the Button object is in a long press state.

    UIFLOW2:

        |isHolding.png|


.. method:: Button.isPressed()

    Returns whether the Button object is in a pressed state.

    UIFLOW2:

        |isPressed.png|


.. method:: Button.isReleased()

    Returns whether the Button object is in a released state.

    UIFLOW2:

        |isReleased.png|


.. method:: Button.wasClicked()

    Return ``True`` for each short press when the button is released,
    including both clicks of a double click.

    UIFLOW2:

        |wasClicked.png|


.. method:: Button.wasDoubleClicked()

    Return ``True`` when the driver confirms exactly two clicks.

    UIFLOW2:

        |wasDoubleClicked.png|


.. method:: Button.wasHold()

    Return ``True`` when a long press is first detected. On buttons that
    report both press and release events, use ``isHolding()`` to check whether
    the button is still held down.

    UIFLOW2:

        |wasHold.png|


.. method:: Button.wasPressed()

    Return ``True`` when the button changes from released to pressed.

    UIFLOW2:

        |wasPressed.png|


.. method:: Button.wasReleased()

    Return ``True`` when the button changes from pressed to released.

    UIFLOW2:

        |wasReleased.png|


.. method:: Button.wasSingleClicked()

    Return ``True`` when the driver confirms exactly one click.

    UIFLOW2:

        |wasSingleClicked.png|


Event Handling
--------------

.. method:: Button.setCallback(type: int, cb) -> None

    Choose an event from the button's ``CB_TYPE`` constants. Register a
    function that accepts one argument, ``cb(state)``. Registering another
    function for the same button and event replaces the previous callback.

    When the event occurs, ``M5.update()`` queues the callback for the
    MicroPython scheduler. The integer ``state`` describes the button state at
    that update. Use the registered event type to identify the event. Single
    and double clicks share the same ``state`` value when the click count is
    confirmed.

    To perform different actions for single and double clicks, register
    separate callbacks as shown below.

    .. code-block:: python

        import time
        import M5
        from M5 import BtnA

        def on_single(state):
            print("single click")

        def on_double(state):
            print("double click")

        M5.begin()
        BtnA.setCallback(type=BtnA.CB_TYPE.WAS_SINGLE_CLICKED, cb=on_single)
        BtnA.setCallback(type=BtnA.CB_TYPE.WAS_DOUBLECLICKED, cb=on_double)

        while True:
            M5.update()
            time.sleep_ms(10)

    UIFLOW2:

        |setCallback.png|

.. method:: Button.removeCallback(type: int) -> None

    Stop scheduling the callback for the specified button and event. For
    example, ``BtnA.removeCallback(type=BtnA.CB_TYPE.WAS_SINGLE_CLICKED)``
    removes the single-click callback and leaves the double-click callback in
    place.


Constants
---------

.. data:: Button.CB_TYPE

    Event types for ``setCallback()`` and ``removeCallback()``. Access them
    through the button, for example ``M5.BtnA.CB_TYPE.WAS_PRESSED``.

class Callback_Type
-------------------

Constants
---------


.. data:: Callback_Type.WAS_CLICKED

    Each short press and release, including each click in a double click.


.. data:: Callback_Type.WAS_SINGLE_CLICKED

    A confirmed single click.


.. data:: Callback_Type.WAS_DOUBLECLICKED

    A confirmed double click.


.. data:: Callback_Type.WAS_HOLD

    The start of a long press.


.. data:: Callback_Type.WAS_PRESSED

    Press event.


.. data:: Callback_Type.WAS_RELEASED

    Release event.
