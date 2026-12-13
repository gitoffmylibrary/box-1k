"""Assemble complete Mac executables, then compare with the shipped files."""

import hashlib
import os
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def text_section(obj):
    """Extract the *entire* .text section. Reject objects requiring a linker."""
    if obj[:6] != b"\x7fELF\x02\x01":
        raise ValueError("expected little-endian ELF64")
    table = struct.unpack_from("<Q", obj, 40)[0]
    stride, count, names_idx = struct.unpack_from("<3H", obj, 58)
    headers = [struct.unpack_from("<IIQQQQIIQQ", obj, table + i * stride) for i in range(count)]
    names_start = headers[names_idx][4]
    for index, section in enumerate(headers):
        name = names_start + section[0]
        if obj[name : name + 6] != b".text\0":
            continue
        if any(h[1] in (4, 9) and h[7] == index and h[5] for h in headers):
            raise ValueError("unresolved .text relocations")
        offset, length = section[4:6]
        if offset + length > len(obj):
            raise ValueError("incomplete section")
        return obj[offset : offset + length]
    raise ValueError("missing .text section")


def main():
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    for source, binary in [("box.s", "box"), ("motion.s", "box-motion")]:
        obj = out / (binary + ".o")
        subprocess.run(
            [
                os.environ.get("CLANG", "clang"),
                "-target",
                "x86_64-linux-gnu",
                "-c",
                ROOT / "src" / source,
                "-o",
                obj,
            ],
            check=True,
        )
        image = text_section(obj.read_bytes())
        dest = out / binary
        dest.write_bytes(image)
        print(f"{binary}  {len(image)} bytes  {hashlib.sha256(image).hexdigest()}")
        if len(image) != 1024 or image != (ROOT / "bin" / binary).read_bytes():
            raise SystemExit(f"Mismatch. Inspect {dest} and {obj}.")
        dest.chmod(0o755)
    print("Both complete executables match byte for byte.")


if __name__ == "__main__":
    main()
