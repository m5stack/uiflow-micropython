.. _startup-repl:

Startup, Boot Options, and REPL
===============================

The default UiFlow2 ``boot.py`` reads ``boot_option`` from the saved device
settings. The option controls the launcher, network setup, and automatic
execution of ``/flash/main.py``.

Boot Options
------------

.. list-table::
    :header-rows: 1

    * - ``boot_option``
      - What happens on startup
      - ``main.py``
    * - ``0``
      - Start the saved program directly.
      - Runs automatically if present.
    * - ``1`` (default on an unconfigured device)
      - Start the board's menu or headless startup flow and handle network setup.
      - Runs when launched by the user on boards with an application launcher.
    * - ``2``
      - Attempt the configured network connection without opening the menu.
      - Runs automatically after the startup script finishes.

In the UiFlow2 Web IDE, **Run** executes the current program for that
session. **Download** saves the program to ``main.py`` and configures
option ``2`` for subsequent boots.

Application Launchers
---------------------

The available menu items depend on the board and firmware version.

.. list-table::
    :header-rows: 1
    :widths: 35 65

    * - Board or family
      - Application launcher with option ``1``
    * - Basic, Fire, Core2, CoreS3, Dial, TOUGH, StackChan
      - ``APP.RUN`` opens the saved ``main.py``. ``APP.LIST`` browses saved
        programs in ``/flash/apps``.
    * - Paper and PaperS3
      - ``APP.LIST`` provides the saved program list.
    * - Cardputer and Cardputer Adv
      - The current launcher has ``SETTING``, ``DEVELOP``, and ``EZDATA``.
        Use UiFlow2 **Run** or **Download** for your program. The earlier
        Cardputer launcher offered ``APP.RUN`` and ``APP.LIST``.
    * - Atom and Stamp families
      - AtomS3 and AtomS3R have a small startup UI. Screenless Atom and
        Stamp models use a headless startup flow.

In the CoreS3 launcher, **Run Once** executes the selected program for the
current session. **Always Run** from ``APP.LIST`` copies the selected program
to ``main.py`` and sets option ``2``. **Always Run** from ``APP.RUN`` keeps
the current ``main.py`` and sets option ``2``.

Serial REPL
-----------

#. Connect your device with a USB data cable and open its serial port in a
   terminal or with ``mpremote connect PORT repl``. Close the UiFlow2 serial
   connection first if it is using that port.
#. Press ``Ctrl+C`` to interrupt the running program and show the MicroPython
   ``>>>`` prompt. Press ``Ctrl+D`` at the prompt to soft-reset and apply the
   saved boot option again.

.. list-table::
    :header-rows: 1
    :widths: 35 65

    * - Board or family
      - Serial connection
    * - Basic, Fire, Core2, StickC series
      - Open the USB-to-UART serial port at 115200 baud, 8 data bits,
        no parity, and one stop bit.
    * - CoreS3, StickS3, Cardputer, Cardputer Adv, AtomS3
      - Open the USB serial port exposed by the running UiFlow2 firmware.
        The port can have a different name in download mode.
    * - Other boards and modules
      - Use the USB data port or UART connection identified in the
        board guide. A carrier may provide the serial connector for a module.

Returning to the Startup Menu
-----------------------------

The following inputs select option ``1`` during boot and keep the saved
``main.py`` available. Hold the input as the device starts.

.. list-table::
    :header-rows: 1

    * - Board
      - Startup input
    * - Cardputer Adv
      - The top-left key labeled ``ESC`` on the keyboard.
    * - StickS3
      - ``BtnA``.
    * - StopWatch
      - ``BtnA`` or ``BtnB``.
    * - StackChan
      - Touch the screen.
    * - CoreMatrix
      - ``BtnA``, ``BtnB``, or ``BtnC``.

See the board guides for individual controls and connectors.
:doc:`../controllers/cardputer-adv` · :doc:`../controllers/sticks3` ·
:doc:`../controllers/stackchan` · :doc:`../controllers/stopwatch` ·
:doc:`../controllers/corematrix`
