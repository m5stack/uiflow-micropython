# M5Stack Tab5X

Tab5X uses board ID 35 and requires ESP32-P4 revision 3.0 or later.
It shares the Tab5 display, touch and power drivers.

## Built-in camera

The built-in camera uses a one-lane MIPI CSI connection and an onboard 24 MHz clock.
The internal I²C bus carries SCCB at address `0x36`. Board power initialization
releases CAM_RST on bit 6 of the I/O expander at `0x43`.

[Camera usage and settings](../../../docs/source/advanced/camera.rst) cover HD,
VGA, QVGA and QQVGA output, horizontal mirror, vertical flip, JPEG quality and QR results.
Call `M5.begin()` before `camera.init()`. `camera.snapshot()` returns a UIFlow2
`image.Image` that remains valid after the next capture and after `camera.deinit()`.

For continuous preview, take a first snapshot and update it with
`camera.snapshot(into=frame)`. The UiFlow2 LCD example calls
`M5.Display.show(frame, 0, 0, frame.width(), frame.height())`.
The M5UI example uses `memoryview(frame)` with a 320 × 240 RGB565 canvas.
Reapply the MicroPython patch series when
updating the build tree so memoryviews retain their native storage.
The display uses the P4 accelerator for full-screen HD in landscape.
Both photo examples save numbered JPEG files in `/flash/res/img`.
JPEG encoding and QR decoding run only when requested.

### UiFlow2 examples

Select **Tab5X** and import the project for the example you want to run.

- [Full-screen LCD preview](../../../examples/controllers/tab5x/tab5x_camera_preview.m5f2)
- [QR code scanning at QVGA or VGA](../../../examples/controllers/tab5x/tab5x_qrcode_detect.m5f2)
- [Tap to save a JPEG](../../../examples/controllers/tab5x/tab5x_take_photo.m5f2)
- [QVGA preview with an M5UI shutter button](../../../examples/controllers/tab5x/tab5x_camera_preview_m5ui.m5f2)

### MicroPython examples

The [Tab5X controller guide](../../../docs/source/controllers/tab5x.rst) includes
LCD and M5UI camera previews, tap-to-save JPEG photos, and QR code scanning
at QVGA and VGA resolutions. Tab5 and Tab5X share the same four Python files.
