USB Device
=====================================

.. currentmodule:: usb.device

To use a board as a USB HID keyboard or mouse, connect the computer to a
native USB port configured for device mode. A USB-to-UART bridge or a
dedicated USB Serial/JTAG port cannot carry HID reports.

On Tab5, use the USB-C port. The USB-A port operates in host mode.
On CoreP4X, the firmware uses the high-speed USB OTG controller for
device mode. USB Serial/JTAG uses different pins.

Boards with the USB device package
----------------------------------

The standard UIFlow2 firmware for the following boards includes
``usb.device``.

* AirQ
* Atom EchoS3R
* AtomS3
* AtomS3 Lite
* AtomS3R
* AtomS3R-CAM
* AtomS3U
* Capsule
* Cardputer
* Cardputer Adv
* CoreP4X
* CoreS3
* Dial
* DinMeter
* DualKey
* PaperColor
* PaperDIY
* PaperMono
* PaperS3
* PowerHub
* StackChan
* StamPLC
* StampS3
* StampS3Bat
* StampS3 Mini
* StickS3
* StopWatch
* Tab5
* Tab5X
* Unit PoE-P4
* Unit PoE-P4X

BLE HID
-------

``usb.device`` handles USB connections only. UIFlow2 does not provide a
built-in API for BLE HID over GATT.


VID/PID customization
----------------------

``Keyboard()`` and ``Mouse()`` use the firmware's default USB device
descriptor. The shared USB device can be reconfigured with ``usb.device.get()``
using ``id_vendor``, ``id_product``, ``manufacturer_str``, and ``product_str``.
Deactivate the USB device before reconfiguring it:

.. code-block:: python

    import usb.device
    from usb.device.keyboard import Keyboard

    keyboard = Keyboard()
    usbd = usb.device.get()
    usbd.active(False)
    usbd.config(
        keyboard,
        builtin_driver=True,
        id_vendor=0x1234,
        id_product=0x5678,
        manufacturer_str="Example",
        product_str="Example Keyboard",
    )
    usbd.active(True)

The vendor and product IDs are 16-bit values; use IDs assigned for your device.
Reconfiguring re-enumerates the USB device, may disconnect the USB CDC
console, and can cause the host to retain driver settings from the previous
VID/PID.


Modules
-------

.. toctree::
    :maxdepth: 1

    mouse.rst
    keyboard.rst
