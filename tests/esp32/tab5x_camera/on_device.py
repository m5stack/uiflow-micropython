# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

"""Run on Tab5 or Tab5X with the onboard SC202CS using mpremote run."""

import errno
import gc
import hashlib
import os
import time

import M5
import camera


def main():
    M5.begin()
    board = M5.getBoard()
    models = {M5.BOARD.M5Tab5: "Tab5", M5.BOARD.M5Tab5X: "Tab5X"}
    assert board in models
    model = models[board]
    assert model in os.uname().machine.split()
    print("Board", board, os.uname().machine)
    camera.deinit()
    try:
        camera.capture()
    except OSError as exc:
        assert exc.args[0] == errno.ENODEV
    else:
        raise AssertionError("capture succeeded before init")

    camera.init()
    try:
        camera.init()
        assert camera.get_framesize() == camera.HD
        assert not camera.get_hmirror() and not camera.get_vflip()
        for size, w, h in (
            (camera.QQVGA, 160, 120),
            (camera.QVGA, 320, 240),
            (camera.VGA, 640, 480),
            (camera.HD, 1280, 720),
        ):
            camera.set_framesize(size)
            assert camera.get_framesize() == size
            shot = camera.snapshot()
            assert (shot.width(), shot.height()) == (w, h)
            assert len(shot.bytearray()) == w * h * 2
            del shot
            gc.collect()
        print("QQVGA, QVGA, VGA and HD snapshots passed")
        first = camera.capture()
        assert isinstance(first, bytes) and len(first) == 1280 * 720 * 2
        digest = hashlib.sha256(first).digest()
        gc.collect()
        start = gc.mem_alloc()
        for count in range(1, 101):
            frame = camera.capture()
            assert isinstance(frame, bytes) and len(frame) == len(first)
            del frame
            gc.collect()
            if count % 25 == 0:
                print("shots", count, "Python heap free", gc.mem_free())
        assert gc.mem_alloc() - start < 4096
    finally:
        camera.deinit()
        camera.deinit()
    assert hashlib.sha256(first).digest() == digest
    del first
    gc.collect()
    camera.init()
    try:
        frame = camera.capture()
    finally:
        camera.deinit()
    M5.Lcd.setRotation(3)
    M5.Lcd.drawRawBuf(frame, 0, 0, 1280, 720, 1280 * 720, swap=True)
    print(model, "camera: 100 shots, independent frames and reopen passed")
    del frame
    gc.collect()
    camera.init()
    try:
        for size, width, height in ((camera.QVGA, 320, 240), (camera.HD, 1280, 720)):
            camera.set_framesize(size)
            for _ in range(4):
                M5.Lcd.show(camera.snapshot(), 0, 0)
            gc.collect()
            start = time.ticks_us()
            for _ in range(120):
                img = camera.snapshot()
                M5.Lcd.show(img, 0, 0)
            elapsed = time.ticks_diff(time.ticks_us(), start)
            assert (img.width(), img.height()) == (width, height)
            print("snapshot + show", width, height, "120 frames in", elapsed, "us")
            del img
        gc.collect()
        heap = gc.mem_free()
        start = time.ticks_us()
        for _ in range(600):
            M5.Lcd.show(camera.snapshot(), 0, 0)
        elapsed = time.ticks_diff(time.ticks_us(), start)
        gc.collect()
        print("HD snapshot + show: 600 frames in", elapsed, "us, heap", heap, gc.mem_free())
    finally:
        camera.deinit()


if __name__ == "__main__":
    main()
