# Tab5 and Tab5X built-in camera

Both boards use this component for their built-in MIPI CSI camera.
[Tab5](../../M5STACK_Tab5/mpconfigboard.cmake) sets `TAB5_CAMERA_DIR` to this
directory and registers it with ESP-IDF. [Tab5X](../mpconfigboard.cmake)
includes the Tab5 configuration and selects its own board ID and chip revision.
Both expose the same MicroPython [camera API](../../../../docs/source/advanced/camera.rst).

## Source files

| File | Responsibility |
| --- | --- |
| [modcamera.c](modcamera.c) | Registers `camera` and implements initialization, resolution, mirror and flip settings, `capture()`, `snapshot()` and `deinit()`. |
| [camera_bus.cpp](camera_bus.cpp) | Gets the internal I²C bus, DSI framebuffer and display rotation from M5Unified. |
| [capture.c](capture.c) | Starts the CSI and ISP, queues two video buffers, copies or crops frames, handles timeouts and releases resources. |
| [tab5x_camera.h](tab5x_camera.h) | Defines the HD frame dimensions, output settings and capture functions shared by C and C++ code. |
| [preview.c](preview.c) | Uses the ESP32-P4 Pixel Processing Accelerator (PPA) to copy HD snapshots and rotate landscape frames into the display buffer. |
| [preview.h](preview.h) | Declares the panel, frame transfer and PPA cleanup functions. |
| [photo.c](photo.c) | Implements `jpg.encode()`, `jpg.decode()` and `img.save()`. Saving can write the JPEG encoder output directly to a file. |
| [idf_component.yml](idf_component.yml) | Pins the ESP-IDF video and camera sensor dependencies. |
| [CMakeLists.txt](CMakeLists.txt) | Builds `capture.c` and `preview.c` as an ESP-IDF component. |
| [micropython.cmake](micropython.cmake) | Builds the Python bindings and selected OpenMV sources, then links the camera, JPEG and QR libraries. |

[M5Unified](../../../components/M5Unified/CMakeLists.txt) compiles
`camera_bus.cpp` so it can access the board's existing bus and panel.
[py_image.c](../../../cmodules/omv/modules/py_image.c) provides `image.Image`,
drawing operations and `find_qrcodes()` using quirc.

## From camera to display

1. Call `M5.begin()` before `camera.init()`. M5Unified initializes the shared
   I²C bus and releases camera reset.
2. The CSI and ISP deliver 1280 × 720 RGB565 frames. HD keeps the full frame.
   VGA, QVGA and QQVGA sample a centered 960 × 720 crop, so they have a
   narrower horizontal field of view.
3. `camera.capture()` returns raw RGB565 bytes. `camera.snapshot()` returns
   an independent `image.Image`. Both return the CSI buffer to the driver
   after copying the pixels. To reuse a same-size RGB565 image, call
   `camera.snapshot(into=img)`. It overwrites and returns `img`. After a
   resolution change, take a fresh snapshot before reusing it.
4. [M5.Lcd.show()](../../../components/M5Unified/mpy_m5gfx.cpp) and the
   [LVGL flush callback](../../../components/M5Unified/mpy_lvgl.txt) share
   the PPA path for compatible full-screen HD landscape transfers. Capture
   applies camera mirror and flip settings. Display applies panel rotation.
5. `camera.deinit()` stops capture and releases the video and PPA resources.
   Existing snapshots remain valid. [main.c](../../../main.c) also closes
   the camera on a MicroPython soft reset.

## Reusing frames with M5UI

The [M5UI preview with a shutter button](../../../../examples/controllers/tab5/tab5_camera_preview_m5ui.py)
uses `camera.snapshot(into=frame)` to update a QVGA image and passes
`memoryview(frame)` to `viewfinder.set_buffer()` as RGB565 pixels. Tap
**Take photo** to save the current frame as a JPEG in `/flash/res/img`.
The [memoryview patch](../../../patches/0043-micropython-1.27.0-retain-memoryview-owner.patch)
keeps the owner alive while a view or slice references its pixels.

Calling `img.bytearray()` or drawing on the image converts it to UiFlow2's
high-byte-first layout. If a canvas already holds a native view, the image
moves to separate storage and that view will no longer show subsequent
updates. Draw overlays on the canvas when reusing a native view.

See the [LCD preview](../../../../examples/controllers/tab5/tab5_camera_preview.py),
[QR scanner](../../../../examples/controllers/tab5/tab5_qrcode_detect.py),
[photo example](../../../../examples/controllers/tab5/tab5_take_photo.py)
and [camera tests](../../../../tests/esp32/tab5x_camera/README.md).
