# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

"""Exercise UIFlow2 image.Image against a known QR symbol on Unix, Tab5 or Tab5X."""

import sys
import camera
import image

# Independently generated QR matrix for "Tab5X-UIFlow2", MSB is the left module.
QR_ROWS = (
    2086783,
    1066561,
    1530461,
    1530205,
    1528413,
    1068865,
    2086271,
    768,
    1990557,
    469349,
    718563,
    1348922,
    1300738,
    6635,
    2083060,
    1065606,
    1524790,
    1530698,
    1529644,
    1072577,
    2088904,
)


def paint_qr(img, x0, y0, side, mirrored):
    """Place the known symbol in a white frame for a decoder or display test."""
    width, height = img.width(), img.height()
    pixels = img.bytearray()
    white = b"\xff\xff" * width
    for y in range(height):
        pixels[y * width * 2 : (y + 1) * width * 2] = white
    count = len(QR_ROWS)
    for y, modules in enumerate(QR_ROWS):
        row = b"".join(
            (b"\x00\x00" if modules & (1 << (x if mirrored else count - 1 - x)) else b"\xff\xff")
            * side
            for x in range(count)
        )
        for i in range(side):
            at = ((y0 + y * side + i) * width + x0) * 2
            pixels[at : at + len(row)] = row


def check_qr(img):
    width, height = img.width(), img.height()
    img.clear()
    assert img.find_qrcodes() == []
    count = len(QR_ROWS)
    side = 6
    x0, y0 = (width - count * side) // 2, (height - count * side) // 2
    for mirrored in (False, True):
        paint_qr(img, x0, y0, side, mirrored)
        codes = img.find_qrcodes()
        assert len(codes) == 1 and codes[0].payload() == "Tab5X-UIFlow2"
        assert len(codes[0].corners()) == 4
        x, y, w, h = codes[0].rect()
        assert abs(x - x0) < 3 and abs(y - y0) < 3
        assert abs(w - count * side) < 3 and abs(h - count * side) < 3


def main():
    if sys.platform == "esp32":
        import M5

        M5.begin()
        M5.Lcd.setRotation(3)
    camera.init(pixformat=camera.RGB565, framesize=camera.QVGA)
    try:
        img = camera.snapshot()
        assert isinstance(img, image.Image)
        camera.set_framesize(camera.VGA)
        second = camera.snapshot()
        assert (second.width(), second.height()) == (640, 480)
        assert (img.width(), img.height()) == (320, 240)
    finally:
        camera.deinit()
    check_qr(img)
    if sys.platform == "esp32":
        import jpg
        import os
        import errno

        M5.Lcd.show(img, 0, 0, 320, 240)
        encoded = jpg.encode(img, 85)
        assert encoded.format() == image.JPEG
        decoded = jpg.decode(encoded)
        assert decoded.find_qrcodes()[0].payload() == "Tab5X-UIFlow2"
        # A new, empty directory keeps this round trip independent of user photos.
        number = 0
        while True:
            folder = "/flash/.tab5x-camera-test-%d" % number
            try:
                os.mkdir(folder)
                break
            except OSError as exc:
                if exc.args[0] != errno.EEXIST:
                    raise
                number += 1
        path = folder + "/qr.jpg"
        try:
            img.save(path, quality=85)
            with open(path, "rb") as saved:
                assert saved.read() == encoded.bytearray()
        finally:
            try:
                os.remove(path)
            finally:
                os.rmdir(folder)
    print("PASS: owned snapshot, empty/normal/mirrored QR, payload and corners")


if __name__ == "__main__":
    main()
