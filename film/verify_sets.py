"""Compare the recurring sets in the engine's own STL exports."""

import struct, subprocess, hashlib
from pathlib import Path
from collections import Counter
import studio


def bounds(a, b):
    return tuple((*a, *b))


def model(kind):
    studio.shot("check", 1)
    if kind == "pier":
        studio.dock()
    else:
        studio.tower()
    # The flag moves, so use the opening pose of the real tower in frame 0.
    return len(studio.objects)


def frame(number):
    with Path(f"shots/{number:02}.box").open("rb") as f:
        data = subprocess.check_output(["../bin/box-motion", "stl"], stdin=f)
    n = struct.unpack_from("<I", data, 80)[0]
    assert n % 12 == 0 and len(data) == 84 + 50 * n
    for offset in range(84, len(data), 600):
        points = [
            struct.unpack_from("<3f", data, offset + 50 * i + 12 + 12 * k)
            for i in range(12)
            for k in range(3)
        ]
        coords = list(zip(*points))
        yield [min(v) for v in coords], [max(v) for v in coords]


def match(expected, actual):
    # A translated, scaled corner can differ by a few float32 ULPs.
    candidates = list(actual.elements())
    worst = 0
    for v in expected.elements():
        err, w = min((max(abs(a - b) for a, b in zip(v, w)), w) for w in candidates)
        assert err < 0.0001, (v, w, err)
        candidates.remove(w)
        worst = max(worst, err)
    return round(worst, 7)


def test():
    assert (
        hashlib.sha256(Path("../bin/box-motion").read_bytes()).hexdigest()
        == "f32d855d8cb44835a6b08a29d3deea3ce3beb659262f45b8d33b5c7c5b6a46db"
    )
    count = model("lighthouse")
    lighthouse = Counter(bounds(a, b) for a, b in list(frame(12))[-count:])
    for n in (10, 11, 12, 13, 15):

        def local(p):
            if n != 10:
                return p
            return [(x - t) / 1.19 for x, t in zip(p, (86, -15, -181))]

        actual = Counter(bounds(local(lo), local(hi)) for lo, hi in frame(n))
        delta = match(lighthouse, actual)
        print("Lighthouse", n, count, "boxes match. Largest absolute error", delta)
    model("pier")
    pier = Counter(bounds(a, b) for a, b, c in studio.objects)
    for n in (2, 3, 4, 6, 7, 9, 10, 14, 17):

        def front(a, b):
            if n in (4, 10):
                a[2], b[2] = -b[2], -a[2]
            return bounds(a, b)

        actual = Counter(front(a, b) for a, b in frame(n))
        match(pier, actual)
        print("Pier", n, sum(pier.values()), "boxes match")


if __name__ == "__main__":
    test()
