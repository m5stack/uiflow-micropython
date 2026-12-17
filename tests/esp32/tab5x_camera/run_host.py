#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
# SPDX-License-Identifier: MIT

"""Build the shared Tab5 and Tab5X Python binding on Linux with a simulated CSI device."""

from pathlib import Path
import subprocess
import tempfile

TEST = Path(__file__).resolve().parent
ROOT = TEST.parents[2]
CAMERA = ROOT / "m5stack/boards/M5STACK_Tab5X/tab5x_camera"
UNIX = ROOT / "micropython/ports/unix"
OMV = ROOT / "m5stack/cmodules/omv"
QUIRC = ROOT / "m5stack/managed_components/espressif__quirc/quirc/lib"
SENSOR = ROOT / "m5stack/components/esp32-camera/driver/include"


def main():
    with tempfile.TemporaryDirectory(prefix="uiflow-tab5x-camera-") as temporary:
        output = Path(temporary)
        module = output / "modules/camera"
        module.mkdir(parents=True)
        for header in (
            "esp_err.h",
            "esp_heap_caps.h",
            "driver/i2c_master.h",
            "driver/ppa.h",
            "esp_log.h",
            "esp_timer.h",
            "esp_video_device.h",
            "esp_video_init.h",
            "esp_video_ioctl.h",
            "freertos/FreeRTOS.h",
            "freertos/task.h",
        ):
            target = module / header
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('#include "video_fixture.h"\n')
        (module / "capture_host.c").write_text(
            "#include <fcntl.h>\n#include <sys/ioctl.h>\n#include <sys/mman.h>\n#include <unistd.h>\n"
            "#define open fixture_open\n#define close fixture_close\n#define ioctl fixture_ioctl\n"
            '#define mmap fixture_map\n#define munmap fixture_unmap\n#include "capture.c"\n'
        )
        # JPEG needs the P4 encoder. Its public save method is exercised on-device.
        (module / "photo_host.c").write_text(
            '#include "py/runtime.h"\n'
            "static mp_obj_t save(size_t n, const mp_obj_t *a, mp_map_t *kw) {"
            ' mp_raise_NotImplementedError(MP_ERROR_TEXT("P4 JPEG encoder")); }\n'
            "MP_DEFINE_CONST_FUN_OBJ_KW(tab5x_image_save_obj, 1, save);\n"
        )
        image_sources = [
            OMV / name
            for name in (
                "modules/py_image.c",
                "modules/py_helper.c",
                "imlib/draw.c",
                "imlib/font.c",
                "imlib/fmath.c",
                "imlib/imlib.c",
                "utils/utils.c",
            )
        ]
        image_sources.extend(
            QUIRC / name for name in ("decode.c", "identify.c", "quirc.c", "version_db.c")
        )
        (module / "micropython.mk").write_text(
            f"SRC_USERMOD_C += $(USERMOD_DIR)/capture_host.c $(USERMOD_DIR)/photo_host.c {CAMERA}/modcamera.c "
            f"{CAMERA}/preview.c {TEST}/video_fixture.c "
            + " ".join(map(str, image_sources))
            + "\n"
            f"CFLAGS_USERMOD += -I{OMV}/modules -I{OMV}/imlib -I{OMV}/utils -I{QUIRC} -I{SENSOR} "
            "-DQUIRC_FLOAT_TYPE=float -DMICROPY_HW_TAB5_CAMERA=1 -DMICROPY_PY_MEMORYVIEW_KEEP_OWNER=1\n"
            f"CFLAGS_USERMOD += -I$(USERMOD_DIR) -I{CAMERA} -I{TEST}\n"
        )
        build = output / "build"
        subprocess.run(
            [
                "make",
                "-j4",
                "-C",
                str(UNIX),
                f"BUILD={build}",
                f"USER_C_MODULES={module.parent}",
                "FROZEN_MANIFEST=",
                # Compile the unmodified embedded font and maths tables on a 64-bit host.
                "CFLAGS_EXTRA=-Wno-error",
                "MICROPY_PY_SSL=0",
                "MICROPY_SSL_MBEDTLS=0",
                "MICROPY_PY_BTREE=0",
            ],
            check=True,
        )
        example = ROOT / "examples/controllers/tab5/tab5_camera_preview.py"
        subprocess.run(
            [build / "micropython", "-X", "heapsize=24m", TEST / "host_capture.py", example],
            check=True,
        )
        subprocess.run(
            [build / "micropython", "-X", "heapsize=24m", TEST / "image_ops.py"],
            check=True,
        )
        subprocess.run(
            [build / "micropython", "-X", "heapsize=24m", TEST / "reuse.py"],
            check=True,
        )
        scanner = ROOT / "examples/controllers/tab5/tab5_qrcode_detect.py"
        subprocess.run(
            [build / "micropython", "-X", "heapsize=24m", TEST / "host_qr_display.py", scanner],
            check=True,
        )


if __name__ == "__main__":
    main()
