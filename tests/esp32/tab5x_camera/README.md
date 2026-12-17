# Tab5 and Tab5X camera tests

These tests exercise the [shared camera component](../../../m5stack/boards/M5STACK_Tab5X/tab5x_camera/README.md).
Run the commands below from the repository root.

## Linux host

Follow the [build instructions](../../../README.md#how-to-build) through
`make mpy-cross` to prepare the submodules and patches. The runner needs
Python 3, a C compiler, Make and the quirc sources in
`m5stack/managed_components/espressif__quirc/quirc/lib`. If quirc is missing,
run `make -C m5stack BOARD=M5STACK_Tab5 build` to fetch the managed components.

```sh
python3 tests/esp32/tab5x_camera/run_host.py
```

[run_host.py](run_host.py) builds a temporary Unix MicroPython executable and
runs four checks. [video_fixture.c](video_fixture.c) and
[video_fixture.h](video_fixture.h) simulate the camera, PPA and display.
A successful run prints four `PASS` lines.

| Test | Coverage |
| --- | --- |
| [host_capture.py](host_capture.py) | Capture, cropping, mirror and flip, error recovery and interruption of the LCD preview example. |
| [image_ops.py](image_ops.py) | Image lifetime across resolution changes and shutdown, empty frames, normal and mirrored QR codes, payloads and corners. |
| [reuse.py](reuse.py) | Snapshot reuse, RGB565 byte order, memoryview slices, garbage collection and invalid buffers. |
| [host_qr_display.py](host_qr_display.py) | QR preview at native resolution, four connected edges, readable labels and removal of stale overlays. |

## Tab5 or Tab5X hardware

Use a board running the matching UiFlow2 firmware. With one board connected,
run each test using `mpremote`.

```sh
mpremote run tests/esp32/tab5x_camera/on_device.py
mpremote run tests/esp32/tab5x_camera/image_ops.py
mpremote run tests/esp32/tab5x_camera/reuse.py
```

[on_device.py](on_device.py) checks all four resolutions, takes 100 captures,
reopens the camera and reports LCD timings for QVGA and HD. It finishes with
600 HD preview frames.

On hardware, `image_ops.py` also checks JPEG encoding, decoding and file
contents. It creates a new directory under `/flash` and removes the test
file and directory afterward. The host runner uses a stub for JPEG saving.
