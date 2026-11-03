# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import bluetooth
from micropython import const, schedule
import struct
import gc
import time

_ADV_APPEARANCE_GENERIC_COMPUTER = const(128)
_IRQ_CENTRAL_CONNECT = const(1)
_IRQ_CENTRAL_DISCONNECT = const(2)
_IRQ_GATTS_WRITE = const(3)
_IRQ_GATTS_READ_REQUEST = const(4)
_IRQ_SCAN_RESULT = const(5)
_IRQ_SCAN_DONE = const(6)
_IRQ_PERIPHERAL_CONNECT = const(7)
_IRQ_PERIPHERAL_DISCONNECT = const(8)
_IRQ_GATTC_SERVICE_RESULT = const(9)
_IRQ_GATTC_SERVICE_DONE = const(10)
_IRQ_GATTC_CHARACTERISTIC_RESULT = const(11)
_IRQ_GATTC_CHARACTERISTIC_DONE = const(12)
_IRQ_GATTC_DESCRIPTOR_RESULT = const(13)
_IRQ_GATTC_DESCRIPTOR_DONE = const(14)
_IRQ_GATTC_READ_RESULT = const(15)
_IRQ_GATTC_READ_DONE = const(16)
_IRQ_GATTC_WRITE_DONE = const(17)
_IRQ_GATTC_NOTIFY = const(18)
_IRQ_GATTC_INDICATE = const(19)
_IRQ_GATTS_INDICATE_DONE = const(20)
_IRQ_MTU_EXCHANGED = const(21)
_IRQ_L2CAP_ACCEPT = const(22)
_IRQ_L2CAP_CONNECT = const(23)
_IRQ_L2CAP_DISCONNECT = const(24)
_IRQ_L2CAP_RECV = const(25)
_IRQ_L2CAP_SEND_READY = const(26)
_IRQ_CONNECTION_UPDATE = const(27)
_IRQ_ENCRYPTION_UPDATE = const(28)
_IRQ_GET_SECRET = const(29)
_IRQ_SET_SECRET = const(30)

event_strings = [
    "",
    "CENTRAL_CONNECT",
    "CENTRAL_DISCONNECT",
    "GATTS_WRITE",
    "GATTS_READ_REQUEST",
    "SCAN_RESULT",
    "SCAN_DONE",
    "PERIPHERAL_CONNECT",
    "PERIPHERAL_DISCONNECT",
    "GATTC_SERVICE_RESULT",
    "GATTC_SERVICE_DONE",
    "GATTC_CHARACTERISTIC_RESULT",
    "GATTC_CHARACTERISTIC_DONE",
    "GATTC_DESCRIPTOR_RESULT",
    "GATTC_DESCRIPTOR_DONE",
    "GATTC_READ_RESULT",
    "GATTC_READ_DONE",
    "GATTC_WRITE_DONE",
    "GATTC_NOTIFY",
    "GATTC_INDICATE",
    "GATTS_INDICATE_DONE",
    "MTU_EXCHANGED",
    "L2CAP_ACCEPT",
    "L2CAP_CONNECT",
    "L2CAP_DISCONNECT",
    "L2CAP_RECV",
    "L2CAP_SEND_READY",
    "CONNECTION_UPDATE",
    "ENCRYPTION_UPDATE",
    "GET_SECRET",
    "SET_SECRET",
]

_ADV_IND = const(0x00)
_ADV_DIRECT_IND = const(0x01)
_ADV_SCAN_IND = const(0x02)
_ADV_NONCONN_IND = const(0x03)
_ADV_SCAN_RSP = const(0x04)

_FLAG_BROADCAST = const(0x0001)
_FLAG_READ = const(0x0002)
_FLAG_WRITE_NO_RESPONSE = const(0x0004)
_FLAG_WRITE = const(0x0008)
_FLAG_NOTIFY = const(0x0010)
_FLAG_INDICATE = const(0x0020)
_FLAG_AUTHENTICATED_SIGNED_WRITE = const(0x0040)

_FLAG_AUX_WRITE = const(0x0100)
_FLAG_READ_ENCRYPTED = const(0x0200)
_FLAG_READ_AUTHENTICATED = const(0x0400)
_FLAG_READ_AUTHORIZED = const(0x0800)
_FLAG_WRITE_ENCRYPTED = const(0x1000)
_FLAG_WRITE_AUTHENTICATED = const(0x2000)
_FLAG_WRITE_AUTHORIZED = const(0x4000)

_ADV_TYPE_FLAGS = const(0x01)
_ADV_TYPE_NAME = const(0x09)
_ADV_TYPE_SHORT_NAME = const(0x08)
_ADV_TYPE_UUID16_COMPLETE = const(0x3)
_ADV_TYPE_UUID32_COMPLETE = const(0x5)
_ADV_TYPE_UUID128_COMPLETE = const(0x7)
_ADV_TYPE_UUID16_MORE = const(0x2)
_ADV_TYPE_UUID32_MORE = const(0x4)
_ADV_TYPE_UUID128_MORE = const(0x6)
_ADV_TYPE_APPEARANCE = const(0x19)

_STATE_NOT_DISCOVERED = const(0)
_STATE_DISCOVERED = const(1)


# Generate a payload to be passed to gap_advertise(adv_data=...).
def advertising_payload(limited_disc=False, br_edr=False, name=None, services=None, appearance=0):
    payload = bytearray()

    def _append(adv_type, value):
        nonlocal payload
        payload += struct.pack("BB", len(value) + 1, adv_type) + value

    _append(
        _ADV_TYPE_FLAGS,
        struct.pack("B", (0x01 if limited_disc else 0x02) + (0x18 if br_edr else 0x04)),
    )

    if name:
        _append(_ADV_TYPE_NAME, name.encode() if isinstance(name, str) else name)

    if services:
        for uuid in services:
            b = bytes(uuid)
            if len(b) == 2:
                _append(_ADV_TYPE_UUID16_COMPLETE, b)
            elif len(b) == 4:
                _append(_ADV_TYPE_UUID32_COMPLETE, b)
            elif len(b) == 16:
                _append(_ADV_TYPE_UUID128_COMPLETE, b)

    # See org.bluetooth.characteristic.gap.appearance.xml
    if appearance:
        _append(_ADV_TYPE_APPEARANCE, struct.pack("<h", appearance))

    return payload


def decode_field(payload, adv_type):
    i = 0
    result = []
    while i + 1 < len(payload):
        if payload[i + 1] == adv_type:
            result.append(payload[i + 2 : i + payload[i] + 1])
        i += 1 + payload[i]
    return result


def _advertising_payloads(name, services, appearance=0):
    # Legacy advertising and scan response each have a 31-byte budget.
    payloads = [bytearray(b"\x02\x01\x06"), bytearray()]
    if appearance:
        payloads[1].extend(struct.pack("<BBH", 3, _ADV_TYPE_APPEARANCE, appearance))
    for width, complete, more in (
        (2, _ADV_TYPE_UUID16_COMPLETE, _ADV_TYPE_UUID16_MORE),
        (4, _ADV_TYPE_UUID32_COMPLETE, _ADV_TYPE_UUID32_MORE),
        (16, _ADV_TYPE_UUID128_COMPLETE, _ADV_TYPE_UUID128_MORE),
    ):
        values = []
        for uuid in services:
            value = bytes(uuid)
            if len(value) == width and value not in values:
                values.append(value)
        chunks = []
        offset = 0
        for payload in payloads:
            count = max(0, (31 - len(payload) - 2) // width)
            chunk = b"".join(values[offset : offset + count])
            chunks.append(chunk)
            offset += len(chunk) // width
        if offset < len(values):
            raise ValueError("service UUIDs exceed legacy advertising capacity")
        for index, chunk in enumerate(chunks):
            if chunk:
                kind = more if chunks[1 - index] else complete
                payloads[index].extend(bytes((len(chunk) + 1, kind)) + chunk)
    if name:
        name = name.encode() if isinstance(name, str) else bytes(name)
        available = [max(0, 31 - len(payload) - 2) for payload in payloads]
        index = 0 if len(name) <= available[0] else 1
        kind = _ADV_TYPE_NAME
        if len(name) > available[index]:
            index = 0 if available[0] >= available[1] else 1
            full_name = name
            name = name[: available[index]]
            # Find a codepoint boundary without relying on optional runtime
            # UTF-8 validation when decoding a shortened local name.
            if len(name) < len(full_name) and full_name[len(name)] & 0xC0 == 0x80:
                while name and name[-1] & 0xC0 == 0x80:
                    name = name[:-1]
                name = name[:-1]
            kind = _ADV_TYPE_SHORT_NAME
        if name:
            payloads[index].extend(bytes((len(name) + 1, kind)) + name)
    return payloads[0], payloads[1]


def decode_name(payload):
    n = decode_field(payload, _ADV_TYPE_NAME) or decode_field(payload, _ADV_TYPE_SHORT_NAME)
    return str(n[0], "utf-8") if n else ""


def decode_services(payload):
    services = []
    for width, complete, more in (
        (2, _ADV_TYPE_UUID16_COMPLETE, _ADV_TYPE_UUID16_MORE),
        (4, _ADV_TYPE_UUID32_COMPLETE, _ADV_TYPE_UUID32_MORE),
        (16, _ADV_TYPE_UUID128_COMPLETE, _ADV_TYPE_UUID128_MORE),
    ):
        for field in decode_field(payload, complete) + decode_field(payload, more):
            for offset in range(0, len(field) - width + 1, width):
                value = field[offset : offset + width]
                if width == 2:
                    value = struct.unpack("<H", value)[0]
                elif width == 4:
                    value = struct.unpack("<I", value)[0]
                services.append(bluetooth.UUID(value))
    return services


class Server:
    def __init__(self, parent, name, buf_size, verbose=False) -> None:
        self._verbose = verbose
        self._ble = parent._ble
        self._parent = parent
        self._connected_devices = set()
        self._rx_buffer = bytearray()
        self._name = name
        self._payload, self._resp_payload = _advertising_payloads(
            name, [], _ADV_APPEARANCE_GENERIC_COMPUTER
        )
        self._buf_size = buf_size
        self._services = []
        self._value_handles = ()
        self._value_handle_map = {}
        self._recv_cb = None
        self._connected_cb = None
        self._disconnected_cb = None

    def clear_services(self):
        self._services.clear()

    def add_service(self, uuid, characteristics: list | tuple = None):
        self._services.append((bluetooth.UUID(uuid), characteristics))

    def create_characteristic(self, uuid, read=False, write=False, notify=False):
        return (
            bluetooth.UUID(uuid),
            bluetooth.FLAG_READ * read
            + bluetooth.FLAG_WRITE * write
            + bluetooth.FLAG_NOTIFY * notify,
        )

    def start(self, interval_us=500000):
        self._verbose and print(self._services)
        self._payload, self._resp_payload = _advertising_payloads(
            self._name,
            [service[0] for service in self._services],
            _ADV_APPEARANCE_GENERIC_COMPUTER,
        )
        self._value_handles = self._ble.gatts_register_services(self._services)

        for i in range(len(self._services)):
            for j in range(len(self._services[i][1])):
                self._value_handle_map[self._services[i][1][j][0]] = self._value_handles[i][j]
        self._verbose and print(self._value_handle_map)

        self._start_advertising(interval_us)

    def on_receive(self, callback):
        self._recv_cb = callback

    def on_connected(self, callback):
        self._connected_cb = callback

    def on_disconnected(self, callback):
        self._disconnected_cb = callback

    def _irq(self, event, data):
        if event == _IRQ_CENTRAL_CONNECT:
            conn_handle, addr_type, addr = data
            client = self.Client(self, conn_handle, addr_type, addr)
            self._connected_devices.add(client)
            self._verbose and print("Device connected")
            try:
                if self._connected_cb:
                    schedule(self._connected_cb, (self, client))
            except:
                pass
        elif event == _IRQ_CENTRAL_DISCONNECT:
            conn_handle, addr_type, addr = data
            for client in self._connected_devices:
                if client.connect_handle == conn_handle:
                    self._verbose and print("Device disconnected")
                    self._connected_devices.remove(client)
                    try:
                        if self._disconnected_cb:
                            schedule(self._disconnected_cb, (self, client))
                    except:
                        pass
                    self._start_advertising()
                    break

        elif event == _IRQ_GATTS_WRITE:
            conn_handle, value_handle = data
            for client in self._connected_devices:
                if client.connect_handle != conn_handle:
                    continue
                client._recv(value_handle)
                try:
                    if self._recv_cb:
                        schedule(self._recv_cb, (self, client))
                except:
                    pass
                break

    def get_client(self, index):
        return self._connected_devices[index]

    def get_clients(self):
        return self._connected_devices

    def _start_advertising(self, interval_us=500000):
        self._ble.gap_advertise(interval_us, adv_data=self._payload, resp_data=self._resp_payload)

    class Client:
        def __init__(self, server, connect_handle, addr_type, addr) -> None:
            self.connect_handle = connect_handle
            self.addr_type = addr_type
            self.addr = addr
            self.rx_buffers = {}
            self._server = server

        def _recv(self, handle):
            self.rx_buffers[handle] = self.rx_buffers.get(
                handle, b""
            ) + self._server._ble.gatts_read(handle)
            self._server._verbose and print(
                "Received data: ", self.rx_buffers[handle], " from ", handle
            )

        def _get_value_handle(self, uuid):
            value_handle = self._server._value_handle_map[bluetooth.UUID(uuid)]
            if not value_handle:
                self._verbose and print("Characteristic uuid ", uuid, " not found")
                raise ValueError("Characteristic uuid ", uuid, " not found")
            return value_handle

        def any(self, uuid):
            value_handle = self._get_value_handle(uuid)
            return len(self.rx_buffers.get(value_handle, b""))

        def read(self, uuid, sz=None):
            value_handle = self._get_value_handle(uuid)
            if not self.rx_buffers[value_handle]:
                return b""
            if not sz:
                sz = len(self.rx_buffers[value_handle])
            result = self.rx_buffers[value_handle][0:sz]
            self.rx_buffers[value_handle] = self.rx_buffers[value_handle][sz:]
            return result

        def write(self, data, uuid):
            value_handle = self._get_value_handle(uuid)
            self._server._ble.gatts_notify(self.connect_handle, value_handle, data)

        def close(self):
            self._server._ble.gap_disconnect(self.connect_handle)


class Client:
    def __init__(self, parent, verbose=False) -> None:
        self._verbose = verbose
        self._ble = parent._ble
        self._parent = parent
        self._scan_results = []
        self._reset()

    def _reset(self):
        self._server_conn_handle = None
        self._server_addr_type = None
        self._server_addr = None
        self._service_handle_map = {}
        self._discovering_uuid = None
        self.rx_buffers = {}
        self._current_service_uuid = None

    def on_connected(self, callback):
        self._connected_cb = callback

    def on_disconnected(self, callback):
        self._disconnected_cb = callback

    def on_server_found(self, callback):
        self._server_found_cb = callback

    def on_scan_finished(self, callback):
        self._scan_finished_cb = callback

    def on_read_complete(self, callback):
        self._read_complete_cb = callback

    def on_notify(self, callback):
        self._notify_cb = callback

    def scan(
        self, timeout=2000, connect_on_found=True, target_name_prefix="M5UiFlow", target_uuid=None
    ):
        self._target_name_prefix = target_name_prefix
        self._target_uuid = bluetooth.UUID(target_uuid) if target_uuid is not None else None
        self._connect_on_found = connect_on_found
        self._scan_results = []
        self._scan_packets = {}
        self._scan_seen = set()
        self._ble.gap_scan(timeout, 30000, 30000, True)

    def connect(self, addr_type, addr):
        self._server_addr_type = addr_type
        self._server_addr = bytes(addr)
        self._ble.gap_connect(addr_type, addr)

    def _extract_uuid_items(self, original_dict):
        extracted_items = {}
        for service_uuid, characteristics in original_dict.items():
            filtered_characteristics = {
                char_uuid: value
                for char_uuid, value in characteristics.items()
                if char_uuid not in ["start", "end", "state"] and char_uuid.startswith("UUID")
            }
            if filtered_characteristics:  # 如果有符合条件的特征，才添加到最终字典
                extracted_items[service_uuid] = filtered_characteristics
        return extracted_items

    def _irq(self, event, data):
        if event == _IRQ_SCAN_RESULT:
            addr_type, addr, adv_type, rssi, adv_data = data
            key = (addr_type, bytes(addr))
            if key in self._scan_seen:
                return
            if adv_type in (_ADV_IND, _ADV_DIRECT_IND):
                # Keep a copy: IRQ memoryviews are only valid during the IRQ.
                self._scan_packets[key] = (adv_type, bytes(adv_data))
            elif adv_type == _ADV_SCAN_RSP and key in self._scan_packets:
                adv_type, primary = self._scan_packets[key]
                adv_data = primary + bytes(adv_data)
            else:
                return
            if self._target_name_prefix and not decode_name(adv_data).startswith(
                self._target_name_prefix
            ):
                return
            if self._target_uuid is not None and self._target_uuid not in decode_services(
                adv_data
            ):
                return
            self._scan_seen.add(key)
            self._verbose and print("Found device", decode_name(adv_data), "at rssi", rssi)
            self._scan_results.append(
                (decode_name(adv_data), addr_type, key[1], adv_type, rssi, bytes(adv_data))
            )
            if self._connect_on_found:
                self._ble.gap_scan(None)
                self.connect(addr_type, key[1])
            try:
                if self._server_found_cb:
                    schedule(self._server_found_cb, (self, self._scan_results[-1]))
            except:
                pass

        elif event == _IRQ_SCAN_DONE:
            try:
                if self._scan_finished_cb:
                    schedule(self._scan_finished_cb, (self, self._scan_results))
            except:
                pass

        elif event == _IRQ_PERIPHERAL_CONNECT:
            # A successful gap_connect().
            conn_handle, addr_type, addr = data
            if addr_type == self._server_addr_type and addr == self._server_addr:
                self._verbose and print("Connected to device, handle", conn_handle)
                self._server_conn_handle = conn_handle
                self._ble.gattc_discover_services(self._server_conn_handle)

        elif event == _IRQ_PERIPHERAL_DISCONNECT:
            # Disconnect (either initiated by us or the remote end).
            self._verbose and print("Device disconnect")
            conn_handle, addr_type, addr = data
            if conn_handle == self._server_conn_handle:
                try:
                    if self._disconnected_cb:
                        schedule(self._disconnected_cb, (self, conn_handle, addr_type, addr))
                except:
                    pass
                self._reset()

        elif event == _IRQ_GATTC_SERVICE_RESULT:
            self._verbose and print("GATTC service result")
            # Connected device returned a service.
            conn_handle, start_handle, end_handle, uuid = data
            if conn_handle == self._server_conn_handle:
                self._verbose and print("Service found: ", uuid)
                self._service_handle_map[str(uuid)] = {
                    "start": start_handle,
                    "end": end_handle,
                    "state": _STATE_NOT_DISCOVERED,
                }

        elif event == _IRQ_GATTC_SERVICE_DONE:
            # Service query complete.
            self._verbose and print("GATTC service done")
            for key in self._service_handle_map:
                service = self._service_handle_map[key]
                if service["state"] == _STATE_NOT_DISCOVERED:
                    service["state"] = _STATE_DISCOVERED
                    self._discovering_uuid = key
                    self._ble.gattc_discover_characteristics(
                        self._server_conn_handle, service["start"], service["end"]
                    )
                    return

        elif event == _IRQ_GATTC_CHARACTERISTIC_RESULT:
            # Connected device returned a characteristic.
            conn_handle, def_handle, value_handle, properties, uuid = data
            self._verbose and print("Characteristic found: ", uuid, properties)
            self._service_handle_map[self._discovering_uuid][str(uuid)] = value_handle
            if properties & _FLAG_NOTIFY:
                self.rx_buffers[value_handle] = b""

        elif event == _IRQ_GATTC_CHARACTERISTIC_DONE:
            for key in self._service_handle_map:  # start discover again
                service = self._service_handle_map[key]
                if service["state"] == _STATE_NOT_DISCOVERED:
                    service["state"] = _STATE_DISCOVERED
                    self._discovering_uuid = key
                    self._ble.gattc_discover_characteristics(
                        self._server_conn_handle, service["start"], service["end"]
                    )
                    return
            # all characteristics discovered
            self._service_handle_map = self._extract_uuid_items(self._service_handle_map)
            try:
                if self._connected_cb:
                    schedule(self._connected_cb, self)
            except:
                pass

        elif event == _IRQ_GATTC_READ_RESULT:
            # A read completed successfully.
            conn_handle, value_handle, char_data = data
            if conn_handle == self._server_conn_handle:
                try:
                    if self._read_complete_cb:
                        schedule(
                            self._read_complete_cb, self, conn_handle, value_handle, char_data
                        )
                except:
                    pass

        elif event == _IRQ_GATTC_READ_DONE:
            # Read completed (no-op).
            conn_handle, value_handle, status = data

        elif event == _IRQ_GATTC_NOTIFY:
            # The ble_temperature.py demo periodically notifies its value.
            conn_handle, value_handle, notify_data = data
            self._verbose and print("GATTC notify %d" % value_handle)
            if conn_handle == self._server_conn_handle:
                self.rx_buffers[value_handle] = (
                    self.rx_buffers.get(value_handle, b"") + notify_data
                )
                try:
                    if self._notify_cb:
                        schedule(self._notify_cb, self)
                except:
                    pass

    def _get_value_handle(self, character_uuid, service_uuid=None):
        if not service_uuid:
            service_uuid = self._current_service_uuid
        if not service_uuid:
            raise ValueError("Service not set")

        try:
            value_handle = self._service_handle_map[str(bluetooth.UUID(service_uuid))][
                str(bluetooth.UUID(character_uuid))
            ]
            if not value_handle:
                raise ValueError("Characteristic not found")
        except:
            raise ValueError("Characteristic not found")
        return value_handle

    def set_current_service_uuid(self, service_uuid):
        self._current_service_uuid = service_uuid

    def any(self, uuid, service_uuid=None):
        value_handle = self._get_value_handle(uuid, service_uuid)
        return len(self.rx_buffers.get(value_handle, b""))

    def read(self, uuid, service_uuid=None, sz=None):
        value_handle = self._get_value_handle(uuid, service_uuid)
        if not self.rx_buffers[value_handle]:
            return b""
        if not sz:
            sz = len(self.rx_buffers[value_handle])
        result = self.rx_buffers[value_handle][0:sz]
        self.rx_buffers[value_handle] = self.rx_buffers[value_handle][sz:]
        return result

    def write(self, data, uuid, service_uuid=None):
        value_handle = self._get_value_handle(uuid, service_uuid)
        self._ble.gattc_write(self._server_conn_handle, value_handle, data)

    def close(self):
        if not self._server_conn_handle:
            return
        self._ble.gap_disconnect(self._server_conn_handle)
        self._reset()

    def get_services(self):
        return self._service_handle_map.keys()

    def get_characteristics(self, service_uuid):
        return self._service_handle_map[service_uuid].keys()

    def set_mtu(self, mtu):
        if not self._server_conn_handle:
            raise ValueError("Not connected to a server")
        self._ble.config(mtu=mtu)
        self._ble.gattc_exchange_mtu(self._server_conn_handle)


class Device:
    def __init__(self, name="M5UiFlow", buf_size=100, verbose=False) -> None:
        self._verbose = verbose
        self._ble = self._ble = bluetooth.BLE()
        self.client = Client(self, verbose)
        self.server = Server(self, name, buf_size, verbose)
        self._ble.active(True)
        self._mtu = self._ble.config("mtu")
        self._ble.irq(self._ble_irq)

    def _ble_irq(self, event, data):
        self._verbose and print("event: (%d)%s" % (event, event_strings[event]))

        if event == _IRQ_MTU_EXCHANGED:
            # ATT MTU exchange complete (either initiated by us or the remote device).
            conn_handle, mtu = data
            self._verbose and print("MTU exchanged: %d" % mtu)
            self._mtu = mtu

        else:
            self.server._irq(event, data)
            self.client._irq(event, data)

    def get_mtu(self):
        return self._mtu

    def deinit(self):
        self._ble.active(False)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.deinit()
