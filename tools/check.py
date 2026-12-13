"""Audit both files on any host. Exercise their real outputs on macOS."""
import hashlib
import itertools
import platform
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PPM = b"P6\n1024 1024\n255\n"
CAMERA = b"0 0 100 0 0 -100 50 0 0 0 -50 0\n"
NEAR = b"-11 -11 10 11 11 20 255 0 0\n"
FAR = b"-30 -30 -15 30 30 -10 0 0 255\n"


def box(data, *args, binary="box"):
    # The executable does a single read and write. Use regular files.
    with tempfile.TemporaryFile() as src, tempfile.TemporaryFile() as dest:
        src.write(data)
        src.seek(0)
        subprocess.run(
            [ROOT / "bin" / binary, *args], stdin=src, stdout=dest, check=True, timeout=60
        )
        dest.seek(0)
        return dest.read()


class Files(unittest.TestCase):
    def test_binaries(self):
        sums = (ROOT / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(sums), 2)
        for line in sums:
            expected, name = line.split()
            data = (ROOT / name).read_bytes()
            self.assertEqual(len(data), 1024)
            self.assertEqual(hashlib.sha256(data).hexdigest(), expected)
            header = struct.unpack_from("<8I", data)
            self.assertEqual(header[:6], (0xFEEDFACF, 0x1000007, 3, 2, 3, 328))
            offset = 32
            for cmd in [(0x19, 72), (0x19, 72), (5, 184)]:
                self.assertEqual(struct.unpack_from("<II", data, offset), cmd)
                offset += cmd[1]
            self.assertEqual(offset, 360)

    def test_scenes(self):
        for p in (ROOT / "examples").glob("*.scene"):
            lines = p.read_bytes().splitlines()
            self.assertLess(p.stat().st_size, 65536)
            self.assertEqual(len(list(map(int, lines[0].split()))), 12)
            self.assertGreater(len(lines), 1)
            for row in lines[1:]:
                vals = list(map(int, row.split()))
                self.assertEqual(len(vals), 9)
                self.assertTrue(all(a < b for a, b in zip(vals[:3], vals[3:6])))
                self.assertTrue(all(0 <= c <= 255 for c in vals[6:]))


@unittest.skipUnless(platform.system() == "Darwin", "execution requires macOS")
class Renders(unittest.TestCase):
    def test_occlusion(self):
        image = box(CAMERA + NEAR + FAR)
        self.assertEqual(len(image), len(PPM) + 1024 * 1024 * 3)
        self.assertTrue(image.startswith(PPM))
        self.assertEqual(image, box(CAMERA + FAR + NEAR))
        i = len(PPM) + 3 * (512 * 1024 + 512)
        self.assertEqual(image[i:i + 3], bytes([217, 0, 0]))
        self.assertEqual(box(CAMERA + FAR)[i:i + 3], bytes([0, 0, 217]))

    def test_mesh(self):
        for p in (ROOT / "examples").glob("*.scene"):
            data = p.read_bytes()
            rows = data.splitlines()[1:]
            mesh = box(data, "stl")
            self.assertEqual(len(mesh), 84 + 600 * len(rows))
            self.assertEqual(struct.unpack_from("<I", mesh, 80)[0], 12 * len(rows))
            for i, row in enumerate(rows):
                xyz = list(map(int, row.split()[:6]))
                expected = set(itertools.product(*zip(xyz[:3], xyz[3:])))
                corners = set()
                for j in range(12):
                    values = struct.unpack_from("<12fH", mesh, 84 + i * 600 + j * 50)
                    normal, a, b, c = (values[k:k + 3] for k in (0, 3, 6, 9))
                    corners.update((a, b, c))
                    u = [x-y for x, y in zip(b, a)]
                    v = [x-y for x, y in zip(c, a)]
                    cross = [u[k-2]*v[k-1] - u[k-1]*v[k-2] for k in range(3)]
                    length = sum(t*t for t in cross) ** 0.5
                    self.assertGreater(length, 0)
                    self.assertEqual(tuple(t/length for t in cross), normal)
                    axis = next(k for k in range(3) if normal[k])
                    self.assertEqual(a[axis], xyz[axis + (3 if normal[axis] > 0 else 0)])
                self.assertEqual(corners, expected)

    def test_motion(self):
        shot = (ROOT / "film/shots/06.box").read_bytes()
        # Only change the end frame. BOX advances time inside the executable.
        pair = box(struct.pack("<ii", 0, 2) + shot[8:], binary="box-motion")
        n = 2764816
        self.assertEqual(len(pair), 2*n)
        for start in [0, n]:
            self.assertEqual(pair[start:start+16], b"P6\n720 1280\n255\n")
        self.assertNotEqual(pair[:n], pair[n:])


if __name__ == "__main__":
    unittest.main(verbosity=2)
