jpg
===

.. include:: ../refs/advanced.jpg.ref

.. module:: jpg
   :synopsis: JPEG encoding and decoding

Use ``jpg`` on CoreS3, Tab5 and Tab5X to convert between RGB565 and JPEG images.

Tab5 and Tab5X
--------------

For numbered JPEG files, see :ref:`Tap the preview to save an HD photo <tab5-camera-photo>` or :ref:`Use the M5UI button to save a QVGA photo <tab5-m5ui-camera>`. To send a JPEG, encode the snapshot in memory. Decode it to RGB565 before displaying it on the LCD.

CoreS3
------

MicroPython example
~~~~~~~~~~~~~~~~~~~

Tap the screen to start the countdown and take a photo.

    .. literalinclude:: ../../../examples/advanced/jpg/take_photo_example.py
        :language: python
        :linenos:


UiFlow2 example
~~~~~~~~~~~~~~~

Tap the screen to start the countdown and take a photo.

    |take_photo_example.png|

.. only:: builder_html

    |take_photo_example.m5f2|


Functions
---------

.. function:: encode(img: image.Image[, quality]) -> image.Image

    Encode an RGB565 image and return a JPEG image. Passing a JPEG returns the same image.

    :param img: The input image.
    :param int quality: Pass quality as the second positional argument. Tab5 and Tab5X accept 1 to 100 and default to 85. CoreS3 defaults to 30.

    UiFlow2

        |encode.png|

.. function:: decode(img_jpg: image.Image) -> image.Image

    Decode a JPEG image and return an RGB565 image for display or QR scanning.

    :param img_jpg: A JPEG ``image.Image`` such as the result of ``jpg.encode(img, 85)``.

    UiFlow2

        |decode.png|
