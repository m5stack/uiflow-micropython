#########
Paper
#########

.. include:: ../refs/controllers.paper.ref

M5Paper and M5PaperS3 share the e-paper and Bluetooth LE behavior described below.

E-paper Display
---------------

Both M5Paper and M5PaperS3 support all four EPD modes, including ``EPD_FASTEST``. On the e-paper display, drawing is refreshed when the write transaction ends: wrap a complete frame in ``M5.Lcd.startWrite()`` and ``M5.Lcd.endWrite()`` to update once at ``endWrite()`` instead of triggering an update for each drawing call. See `Display <../hardware/display.html>`_ and `Touch <../hardware/touch.html>`_ for rotation, EPD API details, and touch coordinates.

.. code-block:: python

    import M5

    M5.begin()
    M5.Lcd.setRotation(1)
    M5.Lcd.setEpdMode(M5.Lcd.EPDMode.EPD_FAST)

    M5.Lcd.startWrite()
    M5.Lcd.fillScreen(0xFFFFFF)
    M5.Lcd.fillRect(20, 20, 200, 80, 0x000000)
    M5.Lcd.endWrite()

Bluetooth LE
------------

Both models support BLE central mode. See `M5 BLE <../system/m5ble.html>`_ for ``m5ble`` and `BLE UART <../system/bleuart.html>`_ for ``bleuart``.

``M5BLE.Client.scan()`` performs an active scan. For a passive scan, use the ``bluetooth`` module and pass ``False`` as the fourth positional argument to ``gap_scan()``. Register a callback with ``ble.irq()`` before scanning to print each device's address and signal strength and report when the scan ends.

.. code-block:: python

    import binascii
    import bluetooth
    import time

    _IRQ_SCAN_RESULT = 5
    _IRQ_SCAN_DONE = 6
    scan_done = False

    def on_scan(event, data):
        global scan_done
        if event == _IRQ_SCAN_RESULT:
            addr_type, addr, adv_type, rssi, adv_data = data
            print(binascii.hexlify(addr).decode(), rssi, "dBm")
        elif event == _IRQ_SCAN_DONE:
            scan_done = True
            print("Scan complete")

    ble = bluetooth.BLE()
    ble.active(True)
    ble.irq(on_scan)
    ble.gap_scan(5000, 30000, 30000, False)  # passive scan for 5 seconds

    for _ in range(60):
        if scan_done:
            break
        time.sleep_ms(100)
    if not scan_done:
        print("Scan timed out")
    ble.irq(None)

Wi-Fi and BLE share the 2.4 GHz radio. The firmware enables ESP-IDF Wi-Fi/Bluetooth coexistence, so both can be active at the same time. Simultaneous Wi-Fi scanning through ``network.WLAN.scan()`` and BLE scanning are time-sliced and may take longer or miss advertisements.

UI
--

M5Paper features touch panel, allowing you to directly tap on the tabs on the right side to switch to application.

|flow.png|

In the CODE page, you can see your device's UIFlow mode, MAC address, and account information. You can also confirm the connection status of WiFi and the server at the bottom left corner.

|config.png|

In the SETTING page, you can view your WiFi and server configuration.

|applist.png|

In the APPLIST page, you can directly tap on the file name and then tap the run button to execute the code.
