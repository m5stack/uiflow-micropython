image
=====

.. include:: ../refs/advanced.image.ref

On CoreS3, Tab5 and Tab5X, ``camera.snapshot()`` returns an ``image.Image``. See :ref:`Tab5 <tab5-camera-projects>` and :ref:`Tab5X <tab5x-camera-projects>` for LCD and M5UI preview, JPEG files and QR scanning. The projects below use CoreS3.


UiFlow2 Example 
---------------

draw test
+++++++++

Open the |cores3_example_draw_test.m5f2| project in UiFlow2.

This example captures an image from the camera and demonstrates how to draw text and basic shapes on it.

UiFlow2 Code Block:

    |image_draw_example.png|

Example output:

    None

find qrcode
+++++++++++

Open the |cores3_image_find_qrcode_example.m5f2| project in UiFlow2.

This example captures images from the camera, detects QR codes, and draws their bounding boxes and decoded payload text on the LCD.

UiFlow2 Code Block:

    |cores3_image_find_qrcode_example.png|

Example output:

    None

MicroPython Example 
-------------------

draw test
+++++++++

    .. literalinclude:: ../../../examples/advanced/image/cores3_example_draw_test.py
        :language: python
        :linenos:

find qrcode
+++++++++++

    .. literalinclude:: ../../../examples/advanced/image/cores3_image_find_qrcode_example.py
        :language: python
        :linenos:

**API**
-------

.. class:: image.Image
 
    Use ``img.width()`` and ``img.height()`` for the dimensions of the captured image.

    .. method:: width()

        Returns the image width in pixels.

        :returns width: image width.
        :return type: int

        UiFlow2 Code Block:

            |width.png|

        MicroPython Code Block:

            .. code-block:: python

                width()

    .. method:: height()

        Returns the image height in pixels.

        :returns height: image height.
        :return type: int

        UiFlow2 Code Block:

            |height.png|

        MicroPython Code Block:

            .. code-block:: python

                height()

    .. method:: format()

        Returns the image format.

        Returns image.GRAYSCALE for grayscale images, image.RGB565 for RGB565 images, image.BAYER for bayer pattern images, and image.JPEG for JPEG images.

        :returns format: image format.
        :return type: int

        UiFlow2 Code Block:

            |format.png|

        MicroPython Code Block:

            .. code-block:: python

                format()

    .. method:: size()

        Returns the image size in bytes.

        :returns size: image size in bytes.
        :return type: int

        UiFlow2 Code Block:

            |size.png|

        MicroPython Code Block:

            .. code-block:: python

                size()

    .. method:: bytearray()

        Return the image data for byte-level read/write access. RGB565 pixels use the high byte first.

        On Tab5 and Tab5X, ``memoryview(img)`` exposes writable little-endian RGB565 pixels from a fresh snapshot. Calling ``img.bytearray()`` or drawing on the image detaches any existing view. That view keeps its original pixels. Take a new snapshot for a new native view. Use ``bytearray()`` for JPEG data.

        :returns data: image data buffer.
        :return type: bytearray

        UiFlow2 Code Block:

            |bytearray.png|

        MicroPython Code Block:

            .. code-block:: python

                pixels = img.bytearray()

    .. method:: save(path: str, quality: int = 85) -> None

        On Tab5 and Tab5X, save an RGB565 image as a JPEG or write an existing JPEG without recompressing it.

        :param str path: File path in an existing directory. An existing file is overwritten.
        :param int quality: JPEG quality from 1 to 100. The default is 85.

        For automatic numbering, see :ref:`Taking and Saving Photos <tab5-camera-photo>` and :ref:`Camera Preview and Capture with M5UI <tab5-m5ui-camera>`.

    .. method:: draw_line(x0, y0, x1, y1, color, thickness)

        Draws a line from (x0, y0) to (x1, y1) on the image. You may either
        pass x0, y0, x1, y1 separately or as a tuple (x0, y0, x1, y1).

        :param int x0: start x coordinate.
        :param int y0: start y coordinate.
        :param int x1: end x coordinate.
        :param int y1: end y coordinate.
        :param color: RGB888 tuple, grayscale value (0-255), or RGB565 value. Defaults to white.
        :param int thickness: line thickness in pixels. Defaults to 1.

        :returns self: the image object for method chaining.
        :return type: Image

        UiFlow2 Code Block:

            |draw_line.png|

        MicroPython Code Block:

            .. code-block:: python

                img.draw_line(10, 10, 100, 100, color=(255,0,0), thickness=2)

    .. method:: draw_rectangle(x, y, w, h, color, thickness, fill)

        Draws a rectangle on the image. You may either pass x, y, w, h separately
        or as a tuple (x, y, w, h).

        :param int x: top-left x coordinate.
        :param int y: top-left y coordinate.
        :param int w: rectangle width.
        :param int h: rectangle height.
        :param color: RGB888 tuple, grayscale value (0-255), or RGB565 value. Defaults to white.
        :param int thickness: border thickness in pixels. Defaults to 1.
        :param bool fill: set True to fill the rectangle. Defaults to False.

        :returns self: the image object for method chaining.
        :return type: Image

        UiFlow2 Code Block:

            |draw_rectangle.png|

        MicroPython Code Block:

            .. code-block:: python

                img.draw_rectangle(20, 20, 80, 60, color=(0,255,0), thickness=2, fill=True)

    .. method:: draw_circle(x, y, radius, color, thickness, fill)

        Draws a circle on the image. You may either pass x, y, radius separately or
        as a tuple (x, y, radius).

        :param int x: circle center x coordinate.
        :param int y: circle center y coordinate.
        :param int radius: circle radius.
        :param color: RGB888 tuple, grayscale value (0-255), or RGB565 value. Defaults to white.
        :param int thickness: border thickness in pixels. Defaults to 1.
        :param bool fill: set True to fill the circle. Defaults to False.

        :returns self: the image object for method chaining.
        :return type: Image

        UiFlow2 Code Block:

            |draw_circle.png|

        MicroPython Code Block:

            .. code-block:: python

                img.draw_circle(50, 50, 30, color=(0,0,255), thickness=3, fill=False)

    .. method:: draw_string(x, y, text, color, scale)

        Draws 8x16 text starting at location (x, y) in the image. You may either pass
        x, y separately or as a tuple (x, y).

        :param int x: text start x coordinate.
        :param int y: text start y coordinate.
        :param str text: text to draw. Supports ``\n``, ``\r``, ``\r\n`` line breaks.
        :param color: RGB888 tuple, grayscale value (0-255), or RGB565 value. Defaults to white.
        :param scale: scale factor to resize text. Integer or float > 0. Defaults to 1.

        :returns self: the image object for method chaining.
        :return type: Image

        UiFlow2 Code Block:

            |draw_string.png|

        MicroPython Code Block:

            .. code-block:: python

                img.draw_string(10, 10, "Hello", color=(255,255,0), scale=2)

    .. method:: find_qrcodes() -> list

        Scan an RGB565 image for QR codes. See :ref:`QR Code Scanning <tab5-camera-qr>` for resolution settings and examples of drawing the four edges on Tab5 and Tab5X.

        :returns: A list of :ref:`QR code results <image-qrcode-result>`. The list is empty if no code is decoded.
        :raises ValueError: The image format is not RGB565.
        :raises MemoryError: There is insufficient memory for the QR decoder or its buffers.

        UiFlow2 Code Block:

            |find_qrcodes.png|

        MicroPython Code Block:

            .. code-block:: python

                qrcodes = img.find_qrcodes()

.. _image-qrcode-result:

QR code results
---------------

Each result from :meth:`image.Image.find_qrcodes` has the runtime type
``qrcode``. The ``image`` module does not export a constructor for it.
Use the methods below on a result from the list.

.. code-block:: python

    for q in img.find_qrcodes():
        print(q.payload(), q.corners())

.. class:: qrcode
    :no-index:

    .. method:: corners() -> tuple[tuple[int, int], ...]

        Return a tuple of four ``(x, y)`` coordinates in clockwise order, starting at the top-left corner.

        UiFlow2 Code Block:

            |corners.png|

        MicroPython Code Block:

            .. code-block:: python

                q.corners()

    .. method:: rect()

        Get the bounding box of the QR code.

        :returns rect: (x, y, w, h) tuple.
        :return type: Tuple[int, int, int, int]

        UiFlow2 Code Block:

            |rect.png|

        MicroPython Code Block:

            .. code-block:: python

                q.rect()

    .. method:: x()

        Get the bounding box x coordinate.

        :returns x: the x coordinate.
        :return type: int

        UiFlow2 Code Block:

            |x.png|

        MicroPython Code Block:

            .. code-block:: python

                q.x()

    .. method:: y()

        Get the bounding box y coordinate.

        :returns y: the y coordinate.
        :return type: int

        UiFlow2 Code Block:

            |y.png|

        MicroPython Code Block:

            .. code-block:: python

                q.y()

    .. method:: w()

        Get the bounding box width.

        :returns w: the width of the QR code.
        :return type: int

        UiFlow2 Code Block:

            |w.png|

        MicroPython Code Block:

            .. code-block:: python

                q.w()

    .. method:: h()

        Get the bounding box height.

        :returns h: the height of the QR code.
        :return type: int

        UiFlow2 Code Block:

            |h.png|

        MicroPython Code Block:

            .. code-block:: python

                q.h()

    .. method:: payload()

        Get the decoded payload string (e.g. URL) from the QR code.

        :returns payload: decoded string.
        :return type: str

        UiFlow2 Code Block:

            |payload.png|

        MicroPython Code Block:

            .. code-block:: python

                q.payload()

    .. method:: version()

        Get the QR code version number.

        :returns version: QR code version.
        :return type: int

        UiFlow2 Code Block:

            |version.png|

        MicroPython Code Block:

            .. code-block:: python

                q.version()

    .. method:: ecc_level()

        Get the QR code ECC (error correction) level.

        The values are ``0`` for M, ``1`` for L, ``2`` for H, and ``3`` for Q.

        :returns ecc: ECC level (0~3).
        :return type: int

        UiFlow2 Code Block:

            |ecc_level.png|

        MicroPython Code Block:

            .. code-block:: python

                q.ecc_level()

    .. method:: mask()

        Get the QR code mask pattern (0~7).

        Mask is used to improve QR readability.

        :returns mask: mask pattern ID.
        :return type: int

        UiFlow2 Code Block:

            |mask.png|

        MicroPython Code Block:

            .. code-block:: python

                q.mask()

    .. method:: eci()

        Get the QR code ECI (Extended Channel Interpretation) value.

        ECI indicates the text encoding (e.g. UTF-8, Shift-JIS). ``0`` means ECI not used.

        :returns eci: ECI value.
        :return type: int

        UiFlow2 Code Block:

            |eci.png|

        MicroPython Code Block:

            .. code-block:: python

                q.eci()

    .. method:: data_type() -> int

        Return the QR code's data encoding mode. The mode values are
        ``1`` for numeric, ``2`` for alphanumeric, ``4`` for byte, and ``8`` for Kanji.

    .. method:: is_numeric() -> bool

        Return ``True`` if the QR code uses numeric mode.

    .. method:: is_alphanumeric() -> bool

        Return ``True`` if the QR code uses alphanumeric mode.

    .. method:: is_binary() -> bool

        Return ``True`` if the QR code uses byte mode.

    .. method:: is_kanji() -> bool

        Return ``True`` if the QR code uses Kanji mode.

Constants
---------

.. data:: RGB565

    :type: int

    RGB565 pixel format. Each pixel is 16-bits, 2-bytes. 5-bits are used for red,
    6-bits are used for green, and 5-bits are used for blue.

.. data:: GRAYSCALE

    :type: int

    GRAYSCALE pixel format. Each pixel is 8-bits, 1-byte.
 
.. data:: JPEG

    :type: int

    A JPEG image.
 
.. data:: YUV422

    :type: int

    A pixel format that is very easy to jpeg compress. Each pixel is stored as a grayscale
    8-bit Y value followed by alternating 8-bit U/V color values that are shared between two
    Y values (8-bits Y1, 8-bits U, 8-bits Y2, 8-bits V, etc.). Only some image processing
    methods work with YUV422.

    UiFlow2 Code Block:

        |format_option.png|
