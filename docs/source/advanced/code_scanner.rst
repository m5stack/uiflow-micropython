code_scanner 
============

.. include:: ../refs/advanced.code_scanner.ref

.. note:: This module is only applicable to the CoreS3 Controller

.. module:: code_scanner
   :synopsis:  

``code_scanner`` module for qrcode scanning recognition 

Micropython Example
-------------------

qrcode detect 
+++++++++++++

    .. literalinclude:: ../../../examples/advanced/code_scanner/qrcode_detect_example.py
        :language: python
        :linenos:
 

UIFlow2.0 Example 
-----------------

qrcode detect 
+++++++++++++

    |qrcode_detect_example.png|

.. only:: builder_html

    |qrcode_detect_example.m5f2|


Methods
-------

.. function:: find_qrcodes(img: image.Image) -> qrcode | None

    Decode a QR code in the image.

    :param img: The RGB565 image to scan.
    :returns: One :class:`code_scanner.qrcode` result, or ``None`` when no code is detected.

    UIFlow2.0

        |find_qrcodes.png|


qrcode
------

.. class:: qrcode

    The result of :func:`find_qrcodes`, containing the decoded text and symbol type name.

    .. method:: payload() -> str

        Return the payload string of the QR code

        UIFlow2.0

            |payload.png|

    .. method:: type_name() -> str

        Return the type of the QR code

        UIFlow2.0

            |type_name.png|

.. seealso::

    For QR code corners and bounding boxes, see :ref:`image-qrcode-result`.



