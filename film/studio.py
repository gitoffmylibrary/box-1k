"""Static shot authoring only. No time sampling. All animation runs in BOX."""

from math import pi, sin, cos, sqrt
from pathlib import Path
import struct, random

P = pi / 2


class K:
    def __init__(self, b, c=None):
        self.b = b
        self.c = c or {}

    def __add__(self, o):
        if not isinstance(o, K):
            return K(self.b + o, self.c)
        d = self.c.copy()
        for k, v in o.c.items():
            d[k] = d.get(k, 0) + v
        return K(self.b + o.b, d)

    __radd__ = __add__

    def __mul__(self, a):
        assert type(a) != K, (self.b, a.b)
        return K(self.b * a, {k: a * v for k, v in self.c.items()})

    __rmul__ = __mul__

    def __neg__(self):
        return self * -1

    def __sub__(self, o):
        return self + -o

    def __rsub__(self, o):
        return -self + o

    def __truediv__(self, a):
        return self * (1 / a)


def E(a, b):
    return K(0.5, {((a + b) / 2, pi / (b - a), -P, P): 0.5})


def S(period, start=0):
    return K(0, {(start, 2 * pi / period, -1000, 1000): 1})


def jump(a, b):
    return K(0, {(a, pi / (b - a), 0, pi): 1})


def ramp(a, b):
    return K(0.5, {((a + b) / 2, 0.02 / (b - a), -0.01, 0.01): 50})


def pulse(a, b, r=2):
    return E(a, a + r) - E(b - r, b)


def rgb(v):
    return tuple(bytes.fromhex(v)) if type(v) == str else v


def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(rgb(a), rgb(b)))


def mul(a, k):
    return tuple(x * k for x in rgb(a))


def V(t):
    a = [x if isinstance(x, K) else K(x) for x in t]
    for x in a:
        assert type(x.b) != K, (t, x.b.b)
    keys = [
        k for k in dict.fromkeys(k for x in a for k in x.c) if any(x.c.get(k, 0) for x in a)
    ]
    return struct.pack("<3fi", *[x.b for x in a], len(keys)) + b"".join(
        struct.pack("<8f", *k, *[x.c.get(k, 0) for x in a], 0) for k in keys
    )


def B(x, y, z, w, h, d, col):
    objects.append(
        ((x - w / 2, y - h / 2, z - d / 2), (x + w / 2, y + h / 2, z + d / 2), rgb(col))
    )


def group(x, y, z, s=1):
    return lambda u, v, t, w, h, d, c: B(
        x + u * s, y + v * s, z + t * s, w * s, h * s, d * s, c
    )


def shot(n, seconds, seed=4):
    global name, N, objects, R
    name = n
    N = round(seconds * 24)
    objects = []
    R = random.Random(seed)
    cam()
    sky()


def cam(target=(0, 0, 0), width=100, dist=190, yaw=0, tilt=0, orbit=None):
    global camera
    s, c = sin(yaw), cos(yaw)
    if orbit:
        # Time-parametric rotation via two quadrature channels evaluated by BOX.
        start, period = orbit
        s, c = S(period, start), S(period, start - period / 4)
    h, g = sin(tilt), cos(tilt)
    x, y, z = target
    w = width / 2
    camera = [
        (x + s * g * dist, y + h * dist, z + c * g * dist),
        (-s * g * dist, -h * dist, -c * g * dist),
        (c * w, 0, -s * w),
        (h * s * w, -g * w, h * c * w),
    ]


def sky(top="070927", bottom="287ca3", light=(0.55, 1, 0.8), tone=(0.68, 1, 0.93)):
    global env
    a, b = rgb(top), rgb(bottom)
    env = [
        tuple((x + y) / 8 for x, y in zip(a, b)),
        tuple((y - x) / (5120 * 4) for x, y in zip(a, b)),
        light,
        mul(tone, 0.25),
    ]


def save():
    p = Path("shots") / (name + ".box")
    p.write_bytes(
        struct.pack("<4i", 0, N, 0, 0)
        + b"".join(V(v) for v in camera + env)
        + b"".join(V(v) for obj in objects for v in obj)
    )
    print(name, N, len(objects), p.stat().st_size, flush=True)


def stars(n=25, z=-130, y=0, r=130, tw=1):
    for i in range(n):
        x = R.uniform(-r, r)
        h = R.uniform(y, y + r * 1.65)
        s = R.uniform(0.4, 1.7) * (1 + 0.37 * S(R.randint(28, 75), i))
        c = mul(R.choice(["fff7af", "8cddff", "fafaff"]), 0.94 + 0.36 * S(36, i * 8) * tw)
        B(x, h, z, s, s, 0.5, c)
        if i % 9 == 0:
            B(x, h, z, s * 0.55, s * 3.6, 0.45, c)
            B(x, h, z, s * 2.8, s * 0.5, 0.45, c)


def moon(x, y, z, s, c="fff2b4"):
    b = group(x, y, z, s / 20)
    for i, (w, h) in enumerate([(20, 10), (18, 14), (16, 16), (14, 18), (10, 20)]):
        b(0, 0, 0, w, h, 1, c)


def clouds(n=9, z=-100, y=40, span=180, color="43549a"):
    for i in range(n):
        x = R.uniform(-span, span) + ramp(0, N) * R.randint(9, 33)
        h = R.uniform(y, y + 0.47 * span)
        s = R.uniform(0.4, 1.6)
        B(x, h, z, 32 * s, 2 * s, 5, color)
        B(x + 2 * s, h + 2 * s, z, 17 * s, 3 * s, 6, color)


def water(y=0, back=-300, n=40, r=150, day=0, offset=0):
    B(0, y - 5, (back + 190) / 2, 24000, 10, 190 - back, mix("103167", "27aabc", day))
    for i in range(n):
        z = R.uniform(max(back, -r * 1.5), min(r, 150))
        x = R.uniform(-r, r) + offset + S(99, i * 7) * 4
        w = R.uniform(3, 20)
        v = S(R.randint(39, 70), i * 12)
        B(
            x,
            y + 0.16 + v * 0.18,
            z,
            w * (1 + 0.25 * v),
            0.34,
            1.7,
            mix(
                R.choice(["155498", "1a437e", "377ac0", "5fa9de"]),
                R.choice(["48cbd5", "bffff1", "6ddada"]),
                day,
            ),
        )


def dock(y=0, width=80, length=90, z=-28, day=0, reverse=False):
    # The camera crosses the end of the pier twice. Mirror the plank pattern
    # and post locations about the robot's starting mark in rear views.
    facing = -1 if reverse else 1
    for i in range(9):
        B(
            0,
            y - 2,
            facing * (z + (i - 4) * length / 9),
            width,
            4,
            length / 9 - 0.55,
            mix(
                ["815161", "986363", "774657"][i % 3],
                ["d77c41", "e89757", "c97540"][i % 3],
                day,
            ),
        )
    for d in (-1, 1):
        for j in (-0.41, 0.41):
            x = d * (width / 2 - 3)
            u = facing * (z + j * length)
            B(x, y - 9, u, 5, 28, 5, "492e46")
            B(x, y + 6, u, 5.6, 3, 5.6, "d88854")
            B(x, y + 3, u, 5.7, 2, 5.7, "e7b96d")


def sparks(x, y, z, n=18, at=0, s=1, c="ffe577"):
    for i in range(n):
        a = R.uniform(0, 2 * pi)
        t = at + R.uniform(0, 7)
        e = E(t, t + R.randint(18, 35))
        rr = (8 + e * R.uniform(13, 44)) * s
        side = 0.005 + s * R.uniform(0.8, 3.2) * jump(t, t + R.randint(18, 37))
        B(
            x + rr * cos(a),
            y + rr * sin(a) - e * e.b * 8 * s if hasattr(e, "b") else y,
            z + R.uniform(-5, 5) * s,
            side,
            side,
            side,
            c,
        )


def robot(
    x=0,
    y=0,
    z=0,
    s=1,
    blue=False,
    head=0,
    look=0,
    up=0,
    blink=0,
    wave=0,
    extend=0,
    on=0,
    smile=0,
    sad=0,
    back=False,
    sit=0,
    kick=0,
):
    b = group(x, y, z, s)
    h = group(x, y + head * s, z, s)
    body = "ffac18" if not blue else "318dff"
    gold = "ffdf52" if not blue else "6defff"
    orange = "f65526" if not blue else "5949eb"
    metal = "20304b"
    rim = "425478"
    black = "080c22"
    led = mix("79ffff", "fff5ae", on) if not blue else "ffcede"
    # Feet rest at local zero
    for i in (-1, 1):
        b(i * 7, 6 + kick * i, (-1 if back else 1) * 7 * sit, 6, 11, 7 + 10 * sit, metal)
        b(i * 7, 2.6 + kick * i, (-1 if back else 1) * (2 + 11 * sit), 10, 5.2, 13, body)
        b(i * 7, 1 + kick * i, (-1 if back else 1) * (2 + 11 * sit), 10.2, 2, 13.2, rim)
    b(0, 12, 0, 19, 5, 14, metal)
    b(0, 19, 0, 25, 14, 16, body)
    b(0, 20, 0, 26, 10, 14, orange)
    b(0, 19, 8, 16, 9, 2, metal)
    if back:
        for i in range(3):
            b(0, 16 + i * 3, 9, 11, 1, 1.4, rim)
    else:
        for i in range(3):
            b(
                (i - 1) * 4.5,
                19,
                9,
                3,
                4,
                1.4,
                mix("f4603a", "ffffac", on) if i == 0 else mix("412f43", "ffffac", on),
            )
    b(0, 27 + head / 2, 0, 13, 6 + head, 10, rim)
    for i in (-1, 1):
        w = wave if i == (-1 if back else 1) else 0
        u = 16 + 10 * w
        b(i * (14 + 5 * w), 21, 0, 6 + 12 * w, 6, 8, metal)
        b(i * u, 16 + 10 * w, 0, 7, 11, 10, body)
        b(i * u, 10 + 21 * w, 0, 5, 4, 7, rim)
        b(i * u, 8 + 26 * w, 0, 9, 4, 7, metal)
        for j in (-1, 1):
            b(i * u + 3 * j, 5 + 32 * w, 0, 3, 5, 7, metal)
    h(0, 40, 0, 36, 24, 22, body)
    h(0, 40, 0, 38, 20, 21, body)
    h(0, 52, 0, 30, 1, 17, gold)
    h(0, 54, 0, 7, 3, 7, metal)
    h(0, 58 + extend * 0.5, 0, 2.3, 8 + extend, 2.3, rim)
    h(
        0,
        63 + extend,
        0,
        5 + on * 1.5,
        5 + on * 1.5,
        5 + on * 1.5,
        mix("ef3934", (430, 320, 110), on),
    )
    for i in (-1, 1):
        h(i * 19, 40, 0, 4, 12, 13, metal)
        h(i * 21, 40, 0, 2, 8, 8, orange)
        h(i * 17.7, 46, 8, 1, 2, 5, gold)
    if back:
        h(0, 40, 11, 24, 11, 1, orange)
        for i in range(-2, 3):
            h(i * 4, 40, 12, 2, 7, 2, metal)
        return
    h(0, 40, 11, 32, 19, 2, metal)
    h(0, 40, 12, 30, 17, 2, black)
    h(0, 40, 12, 32, 14, 2, black)
    h(-9, 47, 13, 9, 0.55, 0.2, "2c4056")
    for i in (-1, 1):
        h(i * 7 + look, 41.5 + up, 13.2, 4.1, 6 - 5.25 * blink, 1, led)
        h(i * 7 + look, 43.25 + up - 2 * blink, 13.6, 2.9, 1.5 - blink, 1, "edffff")
    h(look * 0.6, 36 + sad, 13.3, 5, 1.35, 1, led)
    for i in (-1, 1):
        h(look * 0.6 + i * 2.9, 36 + smile, 13.3, 1.3, 1.35 + smile + sad, 1, led)


def duck(x, y, z, s=1, blink=0, flap=0):
    b = group(x, y, z, s)
    b(0, 4, 0, 23, 8, 13, "ffb61e")
    b(-1, 4, 0, 18, 10, 15, "ffcc1e")
    b(-10, 6, 0, 7, 6, 9, "ffdf37")
    b(6, 13, 0, 13, 13, 13, "ffdc29")
    b(6, 19.5, 0, 10, 1.5, 10, "ffef6a")
    b(14, 11, 0, 6, 2.3, 9, "ff6617")
    b(14, 9.6 - flap, 0, 5.3, 1.7, 8, "d73e13")
    for i in (-1, 1):
        b(8, 14, 6.5 * i, 2.4, 3 - blink * 2.5, 0.85, "150e2b")
        b(8.4, 14.6, 6.95 * i, 0.85, 0.85, 0.3, "ffffff")
        b(-3, 5 + flap, 7.5 * i, 11, 5, 2, "ff9b0c")
        b(-4, 6 + flap, 8 * i, 8, 3, 2, "ffe437")
        b(4, 11.2, 6.5 * i, 3, 1.3, 1, "ff902d")


def signal(t=0):
    return pulse(t, t + 8) + pulse(t + 12, t + 20) + pulse(t + 24, t + 44, 4)


def blink(*ts):
    return sum(jump(t, t + 4) for t in ts)


letters = {
    "B": ["11110", "11011", "11011", "11110", "11011", "11011", "11110"],
    "O": ["01110", "11011", "11011", "11011", "11011", "11011", "01110"],
    "X": ["11011", "11011", "01010", "00100", "01010", "11011", "11011"],
    "1": ["00100", "01100", "10100", "00100", "00100", "00100", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "2": ["11110", "00001", "00001", "01110", "10000", "10000", "11111"],
    "4": ["10010", "10010", "10010", "11111", "00010", "00010", "00010"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "T": ["11111"] + ["00100"] * 6,
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "H": ["10001"] * 3 + ["11111"] + ["10001"] * 3,
    "L": ["10000"] * 6 + ["11111"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "N": ["10001", "11001", "11001", "10101", "10011", "10011", "10001"],
    "I": ["11111"] + ["00100"] * 5 + ["11111"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "!": ["00100"] * 5 + ["00000", "00100"],
}


def text(word, x, y, z, width, color, depth=1, anim=None, bold=0):
    u = width / (sum(6 if a != " " else 3 for a in word) - 1)
    l = -width / 2
    for i, a in enumerate(word):
        if a == " ":
            l += 3 * u
            continue
        dx, dy, dz = anim(i) if anim else (0, 0, 0)
        rows = [
            list(row)
            for row in (
                ["11110", "10001", "10001", "11110", "10001", "10001", "11110"]
                if a == "B" and word != "BOX" and name in ("18", "19")
                else letters[a]
            )
        ]
        for j, row in enumerate(rows):
            for k, v in enumerate(row):
                if v == "0":
                    continue
                w = h = 1
                while k + w < 5 and row[k + w] == "1":
                    w += 1
                while j + h < 7 and all(t == "1" for t in rows[j + h][k : k + w]):
                    h += 1
                for r in range(j, j + h):
                    rows[r][k : k + w] = "0" * w
                B(
                    x + l + (k + w / 2) * u + dx,
                    y + (3.5 - j - h / 2) * u + dy,
                    z + dz,
                    (w + bold) * u,
                    (h + bold) * u,
                    depth,
                    color,
                )
        l += 6 * u


def tower(u=1, d=1, at=(0, 0, 0), size=1):
    # All shots draw the same island and beacon. Use one fixed
    # rock pattern, independent of the other scenery in each cut.
    B = group(*at, size)
    rocks = random.Random(491)

    def paint(c):
        return mix(tuple(a * b for a, b in zip(rgb(c), (0.49, 0.52, 0.77))), c, d)

    red = paint("ff4736")
    red2 = paint("c12239")
    white = paint("fff7d7")
    blue = paint("263251")
    # Lantern at y=80
    for i in range(5):
        w = 27 - i * 1.65
        B(0, 14 + 12 * i, 0, w, 12, w * 0.86, white if i % 2 == 0 else red)
        if i % 2 == 0:
            B(0, 15 + 12 * i, w * 0.43, 5, 7, 1, blue)
            B(0, 15 + 12 * i, w * 0.43 + 0.5, 3, 5, 0.9, mix("41364f", "ffcf67", u))
            B(0, 11 + 12 * i, w * 0.43 + 1, 7, 1, 2, blue)
    for i in range(3):
        B(0, 3 * i + 1, 0, 65 - i * 10, 4, 46 - i * 6, paint(["34425a", "536084", "60ad7c"][i]))
    for i in range(11):
        x = rocks.uniform(-28, 28)
        B(
            x,
            1,
            rocks.uniform(17, 23),
            rocks.uniform(3, 10),
            rocks.uniform(3, 9),
            6,
            paint(rocks.choice(["425075", "727489", "394c6a"])),
        )
    for i, x in enumerate((-20, 18, 23, -26)):
        for j in range(3):
            B(
                x,
                11 + 3 * j,
                (-1) ** i * 6,
                10 - j * 3,
                4,
                10 - j * 3,
                paint(["095563", "148267", "36ba75"][j]),
            )
    B(0, 68, 0, 26, 4, 25, red2)
    B(0, 70, 0, 40, 2, 38, blue)
    B(0, 71, 0, 36, 1, 36, white)
    B(0, 80, 0, 19, 17, 17, mix("343952", (390, 244, 91), u))
    B(0, 80, 8.7, 13, 14, 0.6, mix("202b42", (480, 393, 199), u))
    B(0, 80, 9.1, 6, 11, 0.5, mix("423759", (600, 540, 400), u))
    for i in (-1, 1):
        for j in (-1, 1):
            B(10 * i, 80, 9 * j, 1.6, 17, 1.7, blue)
        B(i * 18, 76, 0, 1, 1, 36, blue)
        B(0, 76, i * 18, 37, 1, 1, blue)
        for j in (-18, -9, 0, 9, 18):
            B(j, 74, i * 18, 1, 5, 1, blue)
            if abs(j) != 18:
                B(i * 18, 74, j, 1, 5, 1, blue)
    B(0, 89, 0, 26, 2, 26, blue)
    for i in range(5):
        B(0, 91 + i * 2, 0, 27 - i * 5, 2, 27 - i * 5, red if i % 2 == 0 else red2)
    B(0, 103, 0, 1.3, 9, 1.3, blue)
    for i in range(4):
        B(2.2 + 3 * i, 105 + S(31, 4 * i) * 0.65, 0, 3.15, 5, 0.8, red)


def birds(n, z=-92, y=60, x=-45):
    for i in range(n):
        v = S(16, i * 6)
        for s in [-1, 1]:
            h = y + (i % 3) * 4.5 + S(40, i)
            a = x + i * 10 + ramp(0, N) * 61
            B(a + s * 1.7, h, z, 4, 1.1, 2, "fff2dc")
            B(a + s * 4, h + v * 1.45, z, 2.4, 1.8, 2, "fff2dc")


def heart(x, y, z, s, c="ff3454"):
    for dy, w in [(0, 1), (1, 3), (2, 5), (3, 7), (4, 7)]:
        B(x, y + s * dy, z, s * w, s * 1.01, s * 1.3, c)
    for d in (-1, 1):
        B(x + 1.8 * d * s, y + s * 5, z, 2.45 * s, s * 1.2, s * 1.3, c)


letters["U"] = ["10001"] * 6 + ["01110"]
