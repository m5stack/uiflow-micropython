camera
======

.. include:: ../refs/advanced.camera.ref

.. module:: camera
    :synopsis: Camera capture

.. _tab5-camera:

Tab5 and Tab5X camera
---------------------

For UiFlow2 and MicroPython camera examples, see :ref:`Tab5 <tab5-camera-projects>` and :ref:`Tab5X <tab5x-camera-projects>`.

Tab5 and Tab5X API
~~~~~~~~~~~~~~~~~~

.. function:: init(pixformat=camera.RGB565, framesize=camera.FRAME_HD) -> None

    Initialise the camera after calling ``M5.begin()``.

    :param int pixformat: The image format. Only ``camera.RGB565`` is supported.
    :param int framesize: The image resolution. The default is ``camera.FRAME_HD``.

    .. list-table::
        :header-rows: 1

        * - Frame size
          - Pixels
        * - ``camera.FRAME_QQVGA``
          - 160 × 120
        * - ``camera.FRAME_QVGA``
          - 320 × 240
        * - ``camera.FRAME_VGA``
          - 640 × 480
        * - ``camera.FRAME_HD``
          - 1280 × 720

    HD uses the full image. The three 4:3 resolutions use the central 960 × 720 region.

    When the camera opens, horizontal mirroring and vertical flipping are off. If the camera is already open, omitting ``framesize`` keeps the current resolution.

.. function:: set_framesize(size: int) -> None
              get_framesize() -> int

    Change the output size or read the selected constant. ``camera.framesize(size)`` is an alias for ``camera.set_framesize(size)``.

.. function:: set_hmirror(enable: bool) -> None
              get_hmirror() -> bool
              set_vflip(enable: bool) -> None
              get_vflip() -> bool

    Horizontal mirroring reverses left and right. Vertical flipping reverses top and bottom. Changes apply to the next frame.

.. function:: snapshot(*, into=None) -> image.Image

    ``camera.snapshot()`` returns an independent :doc:`image.Image <image>`. It remains valid after another capture or after ``camera.deinit()``.

    ``camera.snapshot(into=img)`` writes the next frame into the same writable RGB565 image and returns it. Pass ``into`` by keyword. Take a fresh snapshot after a size change. Wait for display or encoding to finish before overwriting an image.

    :raises OSError: ``ENODEV`` if the camera is unavailable, or ``ETIMEDOUT`` if no frame arrives within two seconds.

.. function:: capture() -> bytes

    Return an independent copy of the current view as little-endian RGB565 bytes, two bytes per pixel.

.. function:: deinit() -> None

    Stop capture and release the camera. Use a ``finally`` block to release it even if the loop is interrupted.

CoreS3 camera
-------------

Micropython Example
~~~~~~~~~~~~~~~~~~~

capture display
++++++++++++++++++++++++++++

    .. literalinclude:: ../../../examples/advanced/camera/cores3_example_camera_display.py
        :language: python
        :linenos:

UiFlow2 Example
~~~~~~~~~~~~~~~

capture display
++++++++++++++++++++++++++++

    |camera_display_example.png|

.. only:: builder_html

    |cores3_example_camera_display.m5f2|


Functions
~~~~~~~~~

.. function:: camera.init(pixformat, framesize)

    Initializes the camera sensor.

    The ``pixformat`` supports (note: camera.JPEG is only for AtomS3R-M12):

    - ``camera.RGB565``
    - ``camera.JPEG``

    The ``framesize`` supports (note: Resolutions higher than camera.QVGA are only supported when pixformat is set to JPEG.):

    - ``camera.QQVGA``: 160x120
    - ``camera.QCIF``: 176x144
    - ``camera.HQVGA``: 240x176
    - ``camera.FRAME_240X240``: 240x240
    - ``camera.QVGA``: 320x240
    - ``camera.VGA``: 640x480
    - ``camera.SVGA``: 800x600
    - ``camera.XGA``: 1024x768
    - ``camera.HD``: 1280x720
    - ``camera.SXGA``: 1280x1024
    - ``camera.UXGA``: 1600x1200
    - ``camera.FHD``: 1920x1080
    - ``camera.QXGA``: 2048x1536

    UiFlow2

        |init.png|

.. function:: camera.snapshot() -> image.Image

    Capture a single frame.

    Returns An ``image.Image`` object.

    UiFlow2

        |snapshot.png|

.. function:: camera.set_hmirror(enable)

    Turns horizontal mirror mode on (True) or off (False).

    .. note::

        On CoreS3, ``camera.init()`` enables horizontal mirroring by default.
        To compare the two views, capture a frame after ``camera.set_hmirror(False)``
        and another after ``camera.set_hmirror(True)``.

    UiFlow2

        |set_hmirror.png|

.. function:: camera.set_vflip(enable)

    Turns vertical flip mode on (True) or off (False). Defaults to off.

    UiFlow2

        |set_vflip.png|

.. function:: camera.get_hmirror()

    Returns if horizontal mirror mode is enabled.

    UiFlow2

        |get_hmirror.png|

.. function:: camera.get_vflip()

    Returns if vertical flip mode is enabled.

    UiFlow2

        |get_vflip.png|
