# Legacy Modbus serial compatibility API

`master/uSerial.py` is an MIT-licensed compatibility adapter. It uses the existing
`modbus.frame.ModbusRTUFrame` implementation for RTU request construction and CRC.
The MIT license and attribution for that implementation are retained in
`m5stack/libs/modbus/LICENSE` and its source files.

This replaces the previous Pycom-derived implementation; its GPL-licensed
`uConst.py` and `uFunctions.py` are removed from the source tree and frozen manifest.
The historical files keep their original licenses in Git history.

The `driver.modbus.master.uSerial.uSerial` import, constructor and public serial
methods remain available, including signed register values, boolean write results,
`None` on no response, and `IotBaseCatmModule` UART passthrough. Coil reads retain
the legacy padding bits in their final byte. Multiple-coil writes use the RTU byte
count, including when the number of coils is an exact multiple of eight.

Only the legacy adapter changes; the shared MIT Modbus implementation is unchanged.
