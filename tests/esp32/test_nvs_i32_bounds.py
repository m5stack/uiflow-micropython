# SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

from esp32 import NVS

NVS_NAMESPACE = "nvs_i32_bounds"
MIN_I32 = -2147483648
MAX_I32 = 2147483647


def main():
    nvs = NVS(NVS_NAMESPACE)

    for key, value in (("min", MIN_I32), ("max", MAX_I32)):
        nvs.set_i32(key, value)
        actual = nvs.get_i32(key)
        if actual != value:
            raise AssertionError("{}: expected {}, got {}".format(key, value, actual))
        print("{} = {}".format(key, actual))

    original = 123
    nvs.set_i32("range", original)
    for value in (
        MIN_I32 - 1,
        MAX_I32 + 1,
        -(1 << 64),
        (1 << 64) + 1,
        # These would look like -1 and INT32_MIN if truncated to 32 bits.
        -(1 << 48) + 0xFFFFFFFF,
        -(1 << 64) + 0x80000000,
    ):
        try:
            nvs.set_i32("range", value)
        except OverflowError as exc:
            print("{} -> OverflowError: {}".format(value, exc))
        else:
            raise AssertionError("expected OverflowError for {}".format(value))

        actual = nvs.get_i32("range")
        if actual != original:
            raise AssertionError("out-of-range write changed value to {}".format(actual))

    for key in ("min", "max", "range"):
        nvs.erase_key(key)
    nvs.commit()
    print("NVS set_i32 bounds test passed")


if __name__ == "__main__":
    main()
