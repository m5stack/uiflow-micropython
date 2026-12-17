# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT
"""Run on Unix, Tab5 or Tab5X. Do not depend on any particular camera scene."""

import gc
import sys
import camera


def rejects(error, call):
    try:
        call()
    except error:
        return
    raise AssertionError("invalid image accepted")


def check_view(size):
    camera.set_framesize(size)
    frame = camera.snapshot()
    pixels = memoryview(frame)
    assert len(pixels) == frame.width() * frame.height() * 2
    assert camera.snapshot(into=frame) is frame
    pixels[0], pixels[1] = 0x12, 0xAB
    assert bytes(memoryview(frame)[:2]) == b"\x12\xab"
    other = camera.snapshot()
    camera.snapshot(into=other)
    assert pixels[0] == 0x12 and pixels[1] == 0xAB
    # Legacy access must not byte-swap or free an outstanding native view.
    legacy = frame.bytearray()
    assert legacy[0] == 0xAB and legacy[1] == 0x12
    legacy[0] = 0
    assert pixels[1] == 0xAB
    rejects(TypeError, lambda: memoryview(frame))
    legacy.append(0)
    rejects(ValueError, lambda: camera.snapshot(into=frame))
    sub = memoryview(memoryview(other)[4:16])[2:6]
    sub[0], sub[3] = 0x81, 0xF3
    return pixels, sub


def main():
    if sys.platform == "esp32":
        import M5

        M5.begin()
    sizes = (camera.FRAME_QQVGA, camera.FRAME_QVGA, camera.FRAME_VGA, camera.FRAME_HD)
    assert sizes == (camera.QQVGA, camera.QVGA, camera.VGA, camera.HD)
    camera.init(framesize=camera.FRAME_QQVGA)
    try:
        small = camera.snapshot()
        rejects(TypeError, lambda: camera.snapshot(small))
        rejects(TypeError, lambda: camera.snapshot(into=b""))
        camera.set_framesize(camera.QVGA)
        rejects(ValueError, lambda: camera.snapshot(into=small))
        for size in sizes:
            pixels, sub = check_view(size)
            assert camera.get_framesize() == size
            for _ in range(3):
                gc.collect()
                camera.snapshot()
                assert pixels[0] == 0x12 and pixels[1] == 0xAB
                assert sub[0] == 0x81 and sub[3] == 0xF3
            del pixels, sub
            gc.collect()
        img = camera.snapshot()
        view = memoryview(img)
        view[0] = 0x9D
        img.clear()
        assert view[0] == 0x9D and img.bytearray()[1] == 0
        if sys.platform == "esp32":
            import jpg

            jpeg = jpg.encode(img)
            rejects(TypeError, lambda: memoryview(jpeg))
            rejects(ValueError, lambda: camera.snapshot(into=jpeg))
    finally:
        camera.deinit()
    gc.collect()
    assert view[0] == 0x9D
    print("PASS: snapshot reuse, byte order, buffer lifetime, GC and argument checks")


if __name__ == "__main__":
    main()
