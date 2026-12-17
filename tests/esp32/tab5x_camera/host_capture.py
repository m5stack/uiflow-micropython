# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

"""Exercise the public API and the two mapped DMA slots via run_host.py."""

import errno
import gc
import os
import sys

import camera
import lcd_fixture
import micropython


def rejects(call, number):
    try:
        call()
    except OSError as exc:
        assert exc.args[0] == number, exc
    else:
        raise AssertionError("missing OSError")


def inject(fault, call, number):
    os.putenv("TAB5X_CAMERA_FAULT", fault)
    try:
        rejects(call, number)
    finally:
        os.unsetenv("TAB5X_CAMERA_FAULT")


def sequence(frame):
    assert isinstance(frame, bytes) and len(frame) == 1280 * 720 * 2
    value = frame[0] | frame[1] << 8
    assert (frame[-2] | frame[-1] << 8) == (value + 1280 * 720 - 1) & 0xFFFF
    return value


camera.deinit()
rejects(camera.capture, errno.ENODEV)
for fault, number in (
    ("bus", errno.ENODEV),
    ("absent", errno.ENODEV),
    ("format", errno.EIO),
    ("allocate", errno.ENOMEM),
    ("map", errno.ENOMEM),
    ("start", errno.EIO),
):
    inject(fault, camera.init, number)
    camera.init()
    camera.deinit()

camera.init()
camera.init()
first = camera.capture()
initial = previous = sequence(first)
gc.collect()
baseline = gc.mem_alloc()
for _ in range(100):
    frame = camera.capture()
    value = sequence(frame)
    assert value == (previous + 3) & 0xFFFF
    previous = value
    del frame
    gc.collect()
assert gc.mem_alloc() - baseline < 4096
assert sequence(first) == initial
inject("timeout", camera.capture, errno.ETIMEDOUT)
inject("short", camera.capture, errno.EIO)
sequence(camera.capture())
micropython.heap_lock()
try:
    camera.capture()
except MemoryError:
    pass
else:
    raise AssertionError("expected MemoryError")
finally:
    micropython.heap_unlock()
sequence(camera.capture())
for fault in ("requeue", "index"):
    inject(fault, camera.capture, errno.EIO)
    rejects(camera.capture, errno.ENODEV)
    camera.init()
    sequence(camera.capture())
inject("stop", camera.deinit, errno.EIO)
camera.deinit()
camera.deinit()
camera.init()
sequence(camera.capture())
camera.deinit()
assert sequence(first) == initial


# The camera produces independent images. Only the LCD consumes them.
rejects(camera.snapshot, errno.ENODEV)
camera.init()
inject("ppa_alloc", camera.snapshot, errno.ENOMEM)
inject("timeout", camera.snapshot, errno.ETIMEDOUT)
frame = camera.snapshot()
camera.deinit()


def check_landscape_preview(img):
    def show():
        lcd_fixture.show(img)

    inject("panel", show, errno.ENODEV)
    inject("ppa_alloc", show, errno.ENOMEM)
    inject("ppa_draw", show, errno.EIO)
    # For each M5GFX landscape rotation, bit 2 selects a 90-degree turn
    # and bit 0 selects an additional reflection on panel X.
    try:
        for exposed in (False, True):
            if exposed:
                img.bytearray()
            os.putenv("TAB5X_TEST_SWAP", str(int(exposed)))
            for rotation, transform in ((1, 0), (3, 4), (5, 1), (7, 5)):
                os.putenv("TAB5X_TEST_ROTATION", str(rotation))
                os.putenv("TAB5X_TEST_TRANSFORM", str(transform))
                show()
    finally:
        os.unsetenv("TAB5X_TEST_ROTATION")
        os.unsetenv("TAB5X_TEST_TRANSFORM")
        os.unsetenv("TAB5X_TEST_SWAP")


check_landscape_preview(frame)
del frame


def check_settings():
    import image

    camera.init(pixformat=camera.RGB565, framesize=camera.QVGA)
    for size, width, height in (
        (camera.HD, 1280, 720),
        (camera.QQVGA, 160, 120),
        (camera.QVGA, 320, 240),
        (camera.VGA, 640, 480),
    ):
        camera.set_framesize(size)
        assert camera.get_framesize() == size
        for hmirror, vflip in ((False, False), (True, False), (False, True), (True, True)):
            camera.set_hmirror(hmirror)
            camera.set_vflip(vflip)
            assert (camera.get_hmirror(), camera.get_vflip()) == (hmirror, vflip)
            img = camera.snapshot()
            assert isinstance(img, image.Image)
            assert (img.width(), img.height(), img.format()) == (width, height, image.RGB565)
            pixels = img.bytearray()
            assert len(pixels) == width * height * 2
            raw = camera.capture()
            crop = 1280 if size == camera.HD else 960
            left = (1280 - crop) // 2
            base = None
            for x, y in (
                (0, 0),
                (1, 1),
                (width - 1, 0),
                (19, height - 1),
                (width - 1, height - 1),
            ):
                dx = width - 1 - x if hmirror else x
                dy = height - 1 - y if vflip else y
                sx = left + (2 * dx + 1) * crop // (2 * width)
                sy = (2 * dy + 1) * 720 // (2 * height)
                offset = 2 * (y * width + x)
                pixel = (pixels[offset] << 8) | pixels[offset + 1]
                index = sy * 1280 + sx
                if base is None:
                    base = (pixel - index) & 65535
                assert pixel == (base + index) & 65535
                assert (raw[offset] | raw[offset + 1] << 8) == (pixel + 3) & 65535
    # A rapid snapshot loop must advance by one CSI frame, while the first
    # shutter after a pause must flush both queued slots.
    import time

    camera.set_framesize(camera.QQVGA)

    def first_pixel():
        return int.from_bytes(camera.snapshot().bytearray()[:2], "big")

    first = first_pixel()
    assert first_pixel() == (first + 1) & 65535
    time.sleep_ms(90)
    assert first_pixel() == (first + 4) & 65535
    before = camera.get_framesize()
    try:
        camera.set_framesize(-1)
    except ValueError:
        pass
    else:
        raise AssertionError("accepted invalid framesize")
    assert camera.get_framesize() == before
    camera.deinit()
    assert img.width() == 640 and len(img.bytearray()) == 614400


check_settings()


# An exposed bytearray owns its storage, including after its image dies.
def check_pixel_lifetime():
    camera.init(framesize=camera.QVGA)
    first = camera.snapshot()
    second = camera.snapshot()
    pixels = first.bytearray()
    first_color = pixels[:2]
    assert pixels is first.bytearray()
    del first
    gc.collect()
    camera.deinit()
    assert pixels[:2] == first_color
    assert second.width() == 320
    view = second.bytearray()
    view.append(0)
    try:
        second.find_qrcodes()
    except ValueError:
        pass
    else:
        raise AssertionError("resized image storage accepted")

    camera.init()
    os.putenv("TAB5X_CAMERA_FAULT", "native_alloc")
    try:
        saved = camera.snapshot()
        assert saved.size() == 1280 * 720 * 2
    finally:
        os.unsetenv("TAB5X_CAMERA_FAULT")
        camera.deinit()
    assert len(saved.bytearray()) == saved.size()


check_pixel_lifetime()


def check_reuse():
    camera.init(framesize=camera.QVGA)
    frame = camera.snapshot()
    view = memoryview(frame)
    first = bytes(view[:2])
    inject("timeout", lambda: camera.snapshot(into=frame), errno.ETIMEDOUT)
    assert bytes(view[:2]) == first
    assert camera.snapshot(into=frame) is frame
    assert bytes(view[:2]) != first
    raw = frame.bytearray()
    assert raw[0] == view[1] and raw[1] == view[0]
    assert camera.snapshot(into=frame) is frame
    assert frame.bytearray() is raw
    assert bytes(raw[:2]) != bytes([view[1], view[0]])
    camera.deinit()


check_reuse()


class TestDisplay:
    draws = 0

    def setRotation(self, rotation):  # noqa: N802 - match the device API
        assert rotation == 3

    def fillScreen(self, color):  # noqa: N802 - match the device API
        assert color == 0

    def show(self, img, x, y, width, height):
        assert (x, y, width, height) == (0, 0, 1280, 720)
        assert (img.width(), img.height()) == (width, height)
        lcd_fixture.show(img)
        self.draws += 1
        if self.draws == 5:
            raise KeyboardInterrupt


def begin():
    pass


def update():
    pass


# UiFlow2 imports both the M5 module and its Widgets name.
Widgets = Display = TestDisplay()
sys.modules["M5"] = __import__("__main__")
example = {"__name__": "lcd_preview"}
with open(sys.argv[1]) as source:
    exec(source.read(), example)

try:
    example["setup"]()
    for _ in range(5):
        example["loop"]()
except KeyboardInterrupt:
    assert Display.draws == 5
else:
    raise AssertionError("expected an interrupt during preview")
finally:
    camera.deinit()
rejects(camera.snapshot, errno.ENODEV)
print(
    "PASS: 100 captures, LCD transforms, failure recovery and interruptible snapshot/show example"
)
