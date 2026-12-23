# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

import time
from . import robust
from micropython import schedule


class MQTTClient(robust.MQTTClient):
    def __init__(
        self,
        client_id,
        server,
        port=0,
        user=None,
        password=None,
        keepalive=0,
        ssl=None,
        ssl_params={},
    ):
        super().__init__(client_id, server, port, user, password, keepalive, ssl, ssl_params)
        self.set_callback(self._callback)
        self._topics = {}
        self._last_tx = 0

    def _mark_sent(self):
        if self.keepalive:
            self._last_tx = time.ticks_ms()

    def connect(self, clean_session=True, timeout=None):
        session = super().connect(clean_session, timeout)
        self._mark_sent()
        return session

    def reconnect(self):
        # robust.reconnect() calls simple.connect() directly.
        session = super().reconnect()
        self._mark_sent()
        return session

    def publish(self, topic, msg, retain=False, qos=0):
        result = super().publish(topic, msg, retain, qos)
        self._mark_sent()
        return result

    def ping(self):
        super().ping()
        self._mark_sent()

    def isconnected(self):
        connected = super().isconnected()
        if connected:
            self._mark_sent()
        return connected

    def check_msg(self, attempts=2):
        # Only outbound packets count towards the broker's keepalive timeout.
        # Poll at half the interval to leave time for the next iteration.
        if attempts and self.keepalive:
            elapsed = time.ticks_diff(time.ticks_ms(), self._last_tx)
            if elapsed >= self.keepalive * 500:
                # isconnected() sends one PINGREQ and checks for a complete write.
                if not self.isconnected():
                    self.reconnect()
        return super().check_msg(attempts)

    def _callback(self, topic, msg):
        if isinstance(topic, bytes):
            handler = self._topics.get(topic.decode())
            if handler is None:
                handler = self._topics.get(topic)
        elif isinstance(topic, str):
            handler = self._topics.get(topic)
            if handler is None:
                handler = self._topics.get(topic.encode())

        if handler is not None:
            schedule(handler, (topic, msg))

    def subscribe(self, topic, handler, qos=0):
        self._topics[topic] = handler
        result = super().subscribe(topic, qos)
        self._mark_sent()
        return result

    def unsubscribe(self, topic):
        if topic in self._topics:
            del self._topics[topic]
        result = super().unsubscribe(topic)
        self._mark_sent()
        return result
