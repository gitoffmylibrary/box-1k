"""Boot BOX 32 once in an isolated QEMU PC. No host-side image synthesis."""

import argparse
import hashlib
import shutil
import struct
import subprocess
import tempfile
import time
from pathlib import Path

from scenes import model

HERE = Path(__file__).resolve().parent
MAX_POINTS = (127 * 512 - 32 - 2) // 6
# Native VGA memory, before palette lookup or display scaling.
REFERENCE = {
    "arrival": "a639130a340b1a3e0a3acb5aae148bf257463024300c84a1cc2ab9fc7e410213",
    "pasture": "0356e5e10c27a033318c8b49f666aeac6ae766e819b9c0d1c95bfefbf82f5473",
    "getaway": "daff83e9a5d10b96a477b3fddd2e245c0608a985b25f88df51f240481c31a9e2",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def binaries():
    sums = dict(
        line.split()[::-1] for line in (HERE / "SHA256SUMS").read_text().splitlines()
    )
    files = []
    for name, size in (("boot.bin", 512), ("v32.bin", 32)):
        data = (HERE / name).read_bytes()
        if len(data) != size or digest(data) != sums[name]:
            raise ValueError(f"{name} failed size or SHA-256 check")
        files.append(data)
    return files


def validate(data):
    count = int.from_bytes(data[:2], "little")
    if not 1 <= count <= MAX_POINTS or len(data) != 2 + 6 * count:
        raise ValueError(f"Expected a count of 1..{MAX_POINTS} and six bytes per point")
    # Signed IDIV truncates toward zero. Check both quotient and screen limits.
    for i, (z, color, y, x) in enumerate(struct.iter_unpack("<BBhh", data[2:])):
        if not (1 <= z <= 127 and -129 * z < x < 128 * z and -101 * z < y < 100 * z):
            raise ValueError(
                f"Point {i} would overflow the division or leave the screen"
            )
    return count


def capture(data, wait=1.5):
    validate(data)
    boot, code = binaries()
    emulator = shutil.which("qemu-system-i386")
    if not emulator:
        raise SystemExit("Install QEMU with qemu-system-i386 on PATH to run BOX 32.")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "demo.img").write_bytes((boot + code + data).ljust(1 << 20, b"\0"))
        args = [
            emulator,
            "-accel",
            "tcg",
            "-m",
            "16M",
            "-nic",
            "none",
            "-display",
            "none",
            "-vga",
            "std",
            "-monitor",
            "stdio",
            "-drive",
            "file=demo.img,format=raw,if=ide,snapshot=on",
            "-boot",
            "c",
            "-no-reboot",
        ]
        with subprocess.Popen(
            args,
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        ) as pc:
            try:
                time.sleep(wait)
                commands = (
                    b"stop\ninfo registers\nscreendump frame.ppm\n"
                    b"pmemsave 0xa0000 64000 frame.vga\nquit\n"
                )
                log = pc.communicate(commands, timeout=15)[0].decode(errors="replace")
            finally:
                if pc.poll() is None:
                    pc.kill()
                    pc.wait()
        markers = ("EIP=0000011f", "HLT=1", "ECX=00000000")
        if pc.returncode or not all(m in log for m in markers):
            raise RuntimeError(
                "Guest did not halt at BOX 32. Try --wait 5.\n" + log[-600:]
            )
        pixels = (root / "frame.vga").read_bytes()
        ppm = (root / "frame.ppm").read_bytes()
        if len(pixels) != 64000 or not ppm.startswith(b"P6"):
            raise RuntimeError("Incomplete QEMU output")
        return pixels, ppm


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--scene", choices=REFERENCE)
    group.add_argument("--model", type=Path, help="packed point file")
    parser.add_argument("--out", type=Path, default=HERE.parent / "out" / "box32")
    parser.add_argument(
        "--wait", type=float, default=1.5, help="seconds for BIOS startup"
    )
    args = parser.parse_args()
    name = args.model.stem if args.model else args.scene or "pasture"
    data = args.model.read_bytes() if args.model else model(name)
    pixels, ppm = capture(data, args.wait)
    args.out.mkdir(parents=True, exist_ok=True)
    for suffix, buf in ((".ppm", ppm), (".vga", pixels), (".points", data)):
        dest = args.out / (name + suffix)
        if args.model and dest.resolve() == args.model.resolve():
            continue
        dest.write_bytes(buf)
    print(f"{name} • {validate(data)} points • {args.out / (name + '.ppm')}")
    print("VGA SHA-256", digest(pixels))
    if not args.model:
        if digest(pixels) != REFERENCE[name]:
            raise SystemExit(
                "VGA differs from the film. Check scene edits and emulator settings."
            )
        print("All 64,000 VGA bytes match Cattle Drive.")


if __name__ == "__main__":
    main()
