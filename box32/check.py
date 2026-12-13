"""Check both files, their source, model limits and the actual guest output."""

import argparse
import struct
import subprocess
import tempfile
from pathlib import Path

from demo import HERE, MAX_POINTS, REFERENCE, binaries, capture, digest, validate
from scenes import model


def assemble(name):
    # Clang cross-assembles on both Intel and Apple silicon. Read the ELF .text
    # section directly so the test needs no platform-specific objcopy program.
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / "test.o"
        subprocess.run(
            ["clang", "-target", "i386-linux-gnu", "-c", HERE / name, "-o", obj],
            check=True,
        )
        blob = obj.read_bytes()
    if blob[:6] != b"\x7fELF\x01\x01":
        raise ValueError("Expected a little-endian ELF32 object")
    table = struct.unpack_from("<I", blob, 32)[0]
    step, count, names = struct.unpack_from("<HHH", blob, 46)
    sections = [
        struct.unpack_from("<10I", blob, table + i * step) for i in range(count)
    ]
    for i, section in enumerate(sections):
        label = sections[names][4] + section[0]
        if blob[label : label + 6] == b".text\0":
            if any(s[1] in (4, 9) and s[7] == i for s in sections):
                raise ValueError("Unresolved relocations in .text")
            return blob[section[4] : section[4] + section[5]]
    raise ValueError("No .text section")


def cases():
    # z, color, y, x. The last two points should collide at screen center.
    records = [
        (1, 14, -100, -128),
        (1, 37, 99, 127),
        (3, 11, -8, 8),
        (10, 15, -1, -1),
        (1, 5, 0, 0),
    ]
    data = struct.pack("<H", len(records)) + b"".join(
        struct.pack("<BBhh", *r) for r in records
    )
    validate(data)
    for bad in (
        b"",
        b"\0\0",
        data[:-1],
        data + b"x",
        struct.pack("<H", MAX_POINTS + 1) + data[2:8] * (MAX_POINTS + 1),
    ):
        reject(bad)
    for z, y, x in [
        (0, 0, 0),
        (128, 0, 0),
        (1, -101, 0),
        (1, 100, 0),
        (2, 0, 256),
        (2, 0, -258),
    ]:
        reject(struct.pack("<HBBhh", 1, z, 15, y, x))
    return data


def reject(data):
    try:
        validate(data)
    except ValueError:
        return
    raise AssertionError("Invalid point data passed validation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--static", action="store_true", help="skip QEMU")
    parser.add_argument("--wait", type=float, default=1.5)
    args = parser.parse_args()
    for source, shipped in zip(("boot0.s", "v32.s"), binaries()):
        if assemble(source) != shipped:
            raise SystemExit(f"{source} rebuild mismatch")
        print(source, len(shipped), "bytes, exact rebuild")
    vectors = cases()
    print("Model bounds OK")
    if args.static:
        print("Skipping guest runs")
        return
    pixels, _ = capture(vectors, args.wait)
    expected = {32: 14, 199 * 320 + 287: 37, 98 * 320 + 162: 11, 100 * 320 + 160: 5}
    if {i: p for i, p in enumerate(pixels) if p} != expected:
        raise SystemExit("Edge, truncation or overwrite test failed")
    print("Projection edges, signed truncation and overwrite order OK")
    for name, reference in REFERENCE.items():
        pixels, _ = capture(model(name), args.wait)
        if digest(pixels) != reference:
            raise SystemExit(f"{name} VGA mismatch")
        print(name, "matches the original VGA capture")


if __name__ == "__main__":
    main()
