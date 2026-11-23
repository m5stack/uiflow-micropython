# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

"""Legacy serial API backed by the MIT-licensed modbus.frame implementation."""

from machine import UART, Pin
from modbus.frame import ModbusRTUFrame
import struct
import time


class uSerial:
    def __init__(
        self,
        uart_id,
        tx,
        rx,
        baudrate=9600,
        data_bits=8,
        stop_bits=1,
        parity=None,
        ctrl_pin=None,
        debug=False,
    ):
        self._mdbus_uart = UART(
            uart_id,
            tx=tx,
            rx=rx,
            baudrate=baudrate,
            bits=data_bits,
            parity=parity,
            stop=stop_bits,
            timeout_char=10,
        )
        self._ctrlPin = None if ctrl_pin is None else Pin(ctrl_pin, Pin.OUT)
        self.char_time_ms = (1000 * (data_bits + stop_bits + 2)) // baudrate
        self._modbus_debug = debug

    def _exchange(
        self,
        slave_addr,
        function_code,
        register,
        quantity=None,
        data=None,
        timeout=2000,
    ):
        request = ModbusRTUFrame(
            device_addr=slave_addr,
            func_code=function_code,
            register=register,
            length=quantity,
            data=data,
        ).get_frame()
        uart = self._mdbus_uart
        if uart.any():
            uart.read()
        self.print_debug("ModBus", "T => " + self.bytes_to_hex_str(request))
        ctrl_pin = self._ctrlPin
        if ctrl_pin is not None:
            ctrl_pin(1)
        try:
            written = uart.write(request)
            if written:
                # Drain even a partial frame before switching RS485 back to receive.
                uart.flush()
                if ctrl_pin is not None:
                    time.sleep_ms(1 + self.char_time_ms)
            if written != len(request):
                raise OSError("incomplete UART write")
        finally:
            if ctrl_pin is not None:
                ctrl_pin(0)

        response = bytearray()
        started = time.ticks_ms()
        expected = None
        while time.ticks_diff(time.ticks_ms(), started) < timeout:
            if not uart.any():
                time.sleep_ms(1)
                continue
            part = uart.read(1)
            if not part:
                continue
            response.extend(part)
            if len(response) >= 2:
                if response[1] & 0x80:
                    expected = 5
                elif response[1] in (1, 2, 3, 4):
                    if len(response) >= 3:
                        expected = response[2] + 5
                else:
                    expected = 8
            if expected is not None and len(response) >= expected:
                break

        if not response:
            return None
        self.print_debug("ModBus", "R <= " + self.bytes_to_hex_str(response))
        if expected is None or len(response) != expected:
            raise OSError("incomplete response")
        crc = ModbusRTUFrame._crc16(response[:-2])
        if response[-2:] != struct.pack("<H", crc):
            raise OSError("invalid response CRC")
        if response[0] != slave_addr:
            raise ValueError("wrong slave address")
        if response[1] == function_code | 0x80:
            raise ValueError("slave returned exception code: {:d}".format(response[2]))
        if response[1] != function_code:
            raise ValueError("wrong response function code")
        if function_code in (1, 2, 3, 4):
            byte_count = (quantity + 7) // 8 if function_code in (1, 2) else quantity * 2
            if response[2] != byte_count:
                raise ValueError("wrong response byte count")
        return response

    def _read_bits(self, slave_addr, address, quantity, function_code, timeout):
        if not 1 <= quantity <= 2000:
            raise ValueError("invalid number of coils or inputs")
        response = self._exchange(slave_addr, function_code, address, quantity, timeout=timeout)
        if response is None:
            return None
        # The legacy API exposes all bits in the final byte, including padding.
        return [bool(value & (1 << bit)) for value in response[3:-2] for bit in range(8)]

    def read_coils(self, slave_addr, starting_addr, coil_qty, timeout=2000):
        return self._read_bits(slave_addr, starting_addr, coil_qty, 1, timeout)

    def read_discrete_inputs(self, slave_addr, starting_addr, input_qty, timeout=2000):
        return self._read_bits(slave_addr, starting_addr, input_qty, 2, timeout)

    def _read_words(self, slave_addr, address, quantity, function_code, signed, timeout):
        if not 1 <= quantity <= 125:
            raise ValueError("invalid number of registers")
        response = self._exchange(slave_addr, function_code, address, quantity, timeout=timeout)
        if response is None:
            return None
        return list(struct.unpack(">" + ("h" if signed else "H") * quantity, response[3:-2]))

    def read_holding_registers(
        self, slave_addr, starting_addr, register_qty, signed=True, timeout=2000
    ):
        return self._read_words(slave_addr, starting_addr, register_qty, 3, signed, timeout)

    def read_input_registers(
        self, slave_addr, starting_address, register_quantity, signed=True, timeout=2000
    ):
        return self._read_words(
            slave_addr, starting_address, register_quantity, 4, signed, timeout
        )

    def _write_single(self, slave_addr, address, data, function_code, timeout):
        response = self._exchange(slave_addr, function_code, address, data=data, timeout=timeout)
        if response is None:
            return None
        return response[2:6] == struct.pack(">H", address) + data

    def write_single_coil(self, slave_addr, output_address, output_value, timeout=2000):
        if output_value not in (0x0000, 0xFF00):
            raise ValueError("Illegal coil value")
        return self._write_single(
            slave_addr, output_address, struct.pack(">H", output_value), 5, timeout
        )

    def write_single_register(
        self, slave_addr, register_address, register_value, signed=True, timeout=2000
    ):
        data = struct.pack(">h" if signed else ">H", register_value)
        return self._write_single(slave_addr, register_address, data, 6, timeout)

    def _write_multiple(self, slave_addr, address, quantity, data, function_code, timeout):
        response = self._exchange(slave_addr, function_code, address, quantity, data, timeout)
        if response is None:
            return None
        return response[2:6] == struct.pack(">HH", address, quantity)

    def write_multiple_coils(self, slave_addr, starting_address, output_values, timeout=2000):
        quantity = len(output_values)
        if not 1 <= quantity <= 1968:
            raise ValueError("invalid number of coils")
        data = bytearray((quantity + 7) // 8)
        for index, value in enumerate(output_values):
            if value:
                data[index // 8] |= 1 << (index % 8)
        return self._write_multiple(slave_addr, starting_address, quantity, data, 15, timeout)

    def write_multiple_registers(
        self, slave_addr, starting_address, register_values, signed=True, timeout=2000
    ):
        quantity = len(register_values)
        if not 1 <= quantity <= 123:
            raise ValueError("invalid number of registers")
        data = struct.pack(">" + ("h" if signed else "H") * quantity, *register_values)
        return self._write_multiple(slave_addr, starting_address, quantity, data, 16, timeout)

    def bytes_to_hex_str(self, bins):
        return "".join("{:02X}".format(value) for value in bins)

    def print_debug(self, tag, msg):
        if self._modbus_debug:
            print("[ \033[32m{}\033[0m ] {}".format(tag, msg))

    def close(self):
        if self._mdbus_uart is not None:
            try:
                self._mdbus_uart.deinit()
            except Exception:
                pass
