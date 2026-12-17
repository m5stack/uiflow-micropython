"""Run against the host packer after make -C m5stack littlefs."""

import argparse
from pathlib import Path
import subprocess
import tempfile


def check(packer, parent, root_name, expected, trailing_slash=False):
    root = parent / root_name
    files = {"root.txt", "common/icons/shared", "AtomS3/assets/screen", "AtomS3R/other",
             "myatoms3/wrong", "common-extra/other", "apps/system/user.py"}
    for name in sorted(files):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name)
    output = parent / "packed.bin"
    run = subprocess.run(
        [packer, "-c", "-v", "-b", "atoms3", "-i", str(root) + ("/" if trailing_slash else ""),
         "-o", str(output), "-s", "0x40000"],
        check=True, capture_output=True, text=True,
    )
    prefix = "[ LFS2 Pack ] Add -> "
    actual = {line[len(prefix):] for line in run.stdout.splitlines() if line.startswith(prefix)}
    wanted = expected if expected is not None else files
    assert actual == wanted, (parent.name, root_name, sorted(wanted - actual), sorted(actual - wanted))
    assert output.stat().st_size == 0x40000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packer", type=Path,
                        default=Path(__file__).resolve().parents[1] / "prebuilt/littlefs2")
    args = parser.parse_args()
    system = {"root.txt", "common/icons/shared", "AtomS3/assets/screen"}
    with tempfile.TemporaryDirectory(prefix="lfs-filter-") as tmp:
        base = Path(tmp)
        check(args.packer, base / "atoms3-ack-trace", "fs-system", system)
        check(args.packer, base / "build-M5STACK_AtomS3", "fs-system", system)
        check(args.packer, base / "release", "system", system, trailing_slash=True)
        check(args.packer, base / "system", "fs-user", None)
        check(args.packer, base / "tiny", "base-files", None)
    print("PASS: board overlays, shared files, user filesystem and tiny boards")


if __name__ == "__main__":
    main()
