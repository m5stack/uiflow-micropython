# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

"""Check the shared Tab5 and Tab5X scanner against slanted and mirrored QR codes."""

import sys

import camera
from image_ops import paint_qr


def begin():
    pass


def update():
    pass


class TestCamera:
    def snapshot(self, *, into):
        frame = camera.snapshot(into=into)
        if mirrored is None:
            frame.clear()
            return frame
        # Shear the symbol so a bounding rectangle cannot pass the edge checks.
        paint_qr(frame, 82, 52, 6, mirrored)
        pixels = frame.bytearray()
        stride = frame.width() * 2
        for row in range(21 * 6):
            pos = (52 + row) * stride
            shift = (row // 4) * 2
            pixels[pos + shift : pos + stride] = pixels[pos : pos + stride - shift]
        return frame


class TestDisplay:
    draws = 0

    def setRotation(self, rotation):  # noqa: N802 - match the device API
        assert rotation == 3

    def fillScreen(self, color):  # noqa: N802 - match the device API
        assert color == 0

    def show(self, frame, x, y, width, height):
        assert (x, y, width, height) == (480, 240, 320, 240)
        assert (frame.width(), frame.height()) == (width, height)
        assert frame is example["frame"]
        self.draws += 1
        pixels = frame.bytearray()
        if mirrored is None:
            assert example["payload"] is None and example["corners"] is None
            assert not any(pixels)
            return

        assert example["payload"] == "Tab5X-UIFlow2"
        corners = example["corners"]
        assert len(corners) == len(set(corners)) == 4
        for i in range(4):
            a, b = corners[i - 1], corners[i]
            for f in (1, 2, 3):
                px = (a[0] * f + b[0] * (4 - f)) // 4
                py = (a[1] * f + b[1] * (4 - f)) // 4
                assert any(
                    pixel(pixels, px + dx, py + dy) == 0x37F3
                    for dx in range(-2, 3)
                    for dy in range(-2, 3)
                )
        # The decoded text is drawn in yellow above the symbol.
        assert any(pixel(pixels, x, y) == 0xFE66 for x in range(4, 48) for y in range(4, 25))


def pixel(pixels, x, y):
    pos = (y * 320 + x) * 2
    return (pixels[pos] << 8) | pixels[pos + 1]


Widgets = Display = TestDisplay()
sys.modules["M5"] = __import__("__main__")
example = {"__name__": "qr_example"}
with open(sys.argv[1]) as source:
    exec(source.read(), example)

try:
    example["setup"]()
    assert camera.get_hmirror() and not camera.get_vflip()
    example["camera"] = TestCamera()
    for mirrored in (None, False, True, None):
        example["payload"] = example["corners"] = None
        example["loop"]()
    assert Display.draws == 4
finally:
    camera.deinit()

print("PASS: centered QVGA preview, normal and mirrored QR, four edges, text and blank frames")
