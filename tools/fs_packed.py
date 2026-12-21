# SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
#
# SPDX-License-Identifier: MIT

"""Build a LittleFS image for the requested data partition."""

import os
from pathlib import Path
import subprocess
import sys

sys.path.append(os.path.join(os.environ["IDF_PATH"], "components/partition_table"))

import gen_esp32part


def pack(packer, board, source, output, partitions):
    partition = {"fs-system.bin": "sys", "fs-user.bin": "vfs"}[output.name]
    table = gen_esp32part.PartitionTable.from_binary(partitions.read_bytes())
    for part in table:
        if part.type == gen_esp32part.DATA_TYPE and part.name == partition:
            break
    else:
        raise SystemExit(f"{partitions}: missing {partition} partition for {output}")

    # Basic 4 MB stores its UI in the user filesystem instead of a sys partition.
    if board == "basic" and (partition == "sys" or source.name == "base-files"):
        root = source if partition == "sys" else source / "res"
        for name in ("develop_bg.jpg", "SettingWifi.jpg"):
            asset = root / "basic" / name
            if not asset.is_file() or not asset.stat().st_size:
                raise SystemExit(f"Missing Basic resource: {asset}")

    subprocess.run(
        [packer, "-c", "-b", board, "-i", source, "-o", output, "-s", hex(part.size)],
        check=True,
    )
    if output.stat().st_size != part.size:
        raise SystemExit(f"Incomplete {output}: expected {part.size} bytes")


if __name__ == "__main__":
    pack(sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5]))
