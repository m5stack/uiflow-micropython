Get Started
============

.. include:: ../refs/controllers.ref

.. toctree::
    :maxdepth: 1

    startup

Currently UIFLOW2 supports the following boards:


CORE
----

==================  ==================  ==================
|CoreS3|             |Core2|            |TOUGH|
------------------  ------------------  ------------------
`CoreS3`_           `Core2`_            `TOUGH`_
------------------  ------------------  ------------------
|BASIC|             |BASIC v2.6|        |BASIC v2.7|
------------------  ------------------  ------------------
`BASIC`_            `BASIC v2.6`_       `BASIC v2.7`_
------------------  ------------------  ------------------
|GRAY|              |FIRE|              |FIRE v2.6|
------------------  ------------------  ------------------
`GRAY`_             `FIRE`_             `FIRE v2.6`_
------------------  ------------------  ------------------
|FIRE v2.7|         |M5Capsule|         |M5Dial|
------------------  ------------------  ------------------
`FIRE v2.7`_        `M5Capsule`_        `M5Dial`_
------------------  ------------------  ------------------
|Cardputer|         |Core2 v1.1|
------------------  ------------------  ------------------
`Cardputer`_        `Core2 v1.1`_
==================  ==================  ==================


STICK
-----

==================  ==================  ==================
|M5StickC PLUS|     |M5StickC PLUS2|
------------------  ------------------  ------------------
`M5StickC PLUS`_    `M5StickC PLUS2`_
==================  ==================  ==================


ATOM
----

==================  ==================  ==================
|AtomS3|            |AtomS3 Lite|       |AtomS3U|
------------------  ------------------  ------------------
`AtomS3`_           `AtomS3 Lite`_      `AtomS3U`_
==================  ==================  ==================


.. _get-started-board-defaults:

Default Display and Buttons by Controller
-----------------------------------------

Every display controller starts at rotation ``0`` after ``M5.begin()``.
The logical size below is what ``M5.Lcd.width()`` and ``M5.Lcd.height()``
return at rotation ``0``. Rotations ``1`` and ``3`` swap the two values;
rotations ``0`` and ``2`` keep the sizes shown. Square displays keep the
same dimensions in all four rotations.

The button column lists the default ``M5`` button objects for each
controller. A controller marked ``None`` has no default mapped button.
Import button objects from ``M5``, for example
``from M5 import BtnA, BtnB``, and call ``M5.update()`` in your loop. For
button events and touch-area details, see `Button <../hardware/button.html>`_.

.. list-table::
    :header-rows: 1
    :widths: auto

    * - Controller
      - Default rotation
      - ``width() × height()``
      - Button objects
    * - AirQ
      - 0
      - 200 × 200
      - ``BtnA``, ``BtnB``
    * - Atom Echo
      - —
      - No display
      - ``BtnA``
    * - Atom EchoS3R
      - —
      - No display
      - ``BtnA``
    * - Atom Lite
      - —
      - No display
      - ``BtnA``
    * - Atom Matrix
      - —
      - No display
      - ``BtnA``
    * - AtomU
      - —
      - No display
      - ``BtnA``
    * - AtomS3
      - 0
      - 128 × 128
      - ``BtnA``
    * - AtomS3 Lite
      - —
      - No display
      - ``BtnA``
    * - AtomS3R
      - 0
      - 128 × 128
      - ``BtnA``
    * - AtomS3R CAM
      - —
      - No display
      - None
    * - AtomS3U
      - —
      - No display
      - ``BtnA``
    * - Basic / Core / Fire
      - 0
      - 320 × 240
      - ``BtnA``, ``BtnB``, ``BtnC``
    * - Capsule
      - —
      - No display
      - ``BtnA``, ``BtnB``
    * - Cardputer
      - 0
      - 240 × 135
      - ``BtnA``
    * - Cardputer Adv
      - 0
      - 240 × 135
      - ``BtnA``
    * - Chain Captain
      - 0
      - 240 × 240
      - ``BtnA``, ``BtnB``, ``BtnC``, ``BtnPWR``
    * - Core2
      - 0
      - 320 × 240
      - ``BtnA``, ``BtnB``, ``BtnC``, ``BtnPWR``
    * - CoreInk
      - 0
      - 200 × 200
      - ``BtnA``, ``BtnB``, ``BtnC``, ``BtnPWR``, ``BtnEXT``
    * - CoreMatrix
      - 0
      - 16 × 16
      - ``BtnA``, ``BtnB``, ``BtnC``, ``BtnPWR``
    * - CoreP4X
      - 0
      - 480 × 480
      - None
    * - CoreS3
      - 0
      - 320 × 240
      - ``BtnPWR``
    * - Dial
      - 0
      - 240 × 240
      - ``BtnA``, ``BtnB``
    * - DinMeter
      - 0
      - 240 × 135
      - ``BtnA``, ``BtnB``
    * - DualKey
      - —
      - No display
      - ``BtnA``, ``BtnB``
    * - NanoC6
      - —
      - No display
      - ``BtnA``
    * - Nesso N1
      - 0
      - 135 × 240
      - ``BtnA``, ``BtnB``
    * - Paper
      - 0
      - 540 × 960
      - ``BtnA``, ``BtnB``, ``BtnC``
    * - PaperColor
      - 0
      - 400 × 600
      - ``BtnA``, ``BtnB``, ``BtnC``, ``BtnPWR``
    * - PaperDIY
      - 0
      - 540 × 960
      - ``BtnA``, ``BtnB``, ``BtnPWR``
    * - PaperMono
      - 0
      - 480 × 800
      - ``BtnA``, ``BtnB``, ``BtnPWR``
    * - PaperS3
      - 0
      - 540 × 960
      - None
    * - PowerHub
      - —
      - No display
      - ``BtnA``, ``BtnB``
    * - StackChan
      - 0
      - 320 × 240
      - ``BtnPWR``
    * - StamPLC
      - 0
      - 240 × 135
      - ``BtnA``, ``BtnB``, ``BtnC``
    * - Stamp PICO
      - —
      - No display
      - ``BtnA``
    * - StampC5
      - —
      - No display
      - None
    * - StampC6
      - —
      - No display
      - None
    * - StampP4
      - —
      - No display
      - None
    * - StampP4X
      - —
      - No display
      - None
    * - StampS3
      - —
      - No display
      - ``BtnA``
    * - StampS3Bat
      - —
      - No display
      - None
    * - StampS3 Mini
      - —
      - No display
      - None
    * - Station
      - 0
      - 240 × 135
      - ``BtnA``, ``BtnB``, ``BtnC``, ``BtnPWR``
    * - StickC
      - 0
      - 80 × 160
      - ``BtnA``, ``BtnB``, ``BtnPWR``
    * - StickC Plus
      - 0
      - 135 × 240
      - ``BtnA``, ``BtnB``, ``BtnPWR``
    * - StickC Plus2
      - 0
      - 135 × 240
      - ``BtnA``, ``BtnB``, ``BtnPWR``
    * - StickS3
      - 0
      - 135 × 240
      - ``BtnA``, ``BtnB``, ``BtnPWR``
    * - StopWatch
      - 0
      - 468 × 468
      - ``BtnA``, ``BtnB``, ``BtnPWR``
    * - Tab5
      - 0
      - 720 × 1280
      - None
    * - Tab5X
      - 0
      - 720 × 1280
      - None
    * - Tough
      - 0
      - 320 × 240
      - ``BtnPWR``
    * - ToughC5
      - 0
      - 320 × 240
      - ``BtnPWR``
    * - Unit C6L
      - 0
      - 64 × 48
      - ``BtnA``
    * - Unit PoE-P4
      - —
      - No display
      - ``BtnA``


Additional Controller Guides
-----------------------------

See the `StopWatch <../controllers/stopwatch.html>`_ and
`StickS3 <../controllers/sticks3.html>`_ guides for firmware requirements
and Grove pins. For optional drivers and UI frameworks, see
`Board Capabilities <../quick-reference/board-capabilities.html>`_.
