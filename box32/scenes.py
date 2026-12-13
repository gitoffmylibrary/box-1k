"""Editable 3D point props. Units of 96 laterally. Camera looks along +Z, Y down."""

import struct
from math import ceil, cos, pi, sin, sqrt
from random import Random

cloud = {}


def start():
    cloud.clear()


def pt(x, y, z, c):
    x, y, z = round(x * 96), round(y * 96), round(z)
    if 1 <= z <= 127 and -128 * z < x < 128 * z and -99 * z < y < 99 * z:
        cloud[(x, y, z)] = c


def line(a, b, c, step=0.76):
    n = max(1, ceil(max(abs(i - j) for i, j in zip(a, b)) / step))
    for k in range(n + 1):
        pt(*(i + (j - i) * k / n for i, j in zip(a, b)), c)


def cross(x, y, z, r, c):
    line((x - r, y, z), (x + r, y, z), c)
    line((x, y - r, z), (x, y + r, z), c)


def stars(seed=0, tw=0):
    rng = Random(63 + seed)
    for i in range(133):
        x, y = rng.randint(-160, 160), rng.randint(-95, 95)
        c = rng.choice([128, 129, 147, 152, 57, 77, 13, 15])
        if i % 19 == 0:
            cross(x, y, 126, [1.5, 2.5, 3, 1.5][(i + tw) % 4], c)
            pt(x, y, 125, 15)
        else:
            pt(x, y, 126, c)


def valley(stage=0):
    stars(2, stage)
    # banded dusk above the far peaks
    for j in range(-24, 25):
        if j > 2 and j % 4 >= 2:
            continue
        b = sqrt(24 * 24 - j * j)
        line(
            (-101 - b, -24 + j, 125),
            (-101 + b, -24 + j, 125),
            [92, 14, 43, 42, 41, 39, 38, 37, 36][(j + 24) // 6],
            1.15,
        )
    for i in range(2):
        p = [
            (-160, 11),
            (-135, 4),
            (-118, 12),
            (-87, -5),
            (-63, 9),
            (-35, 4),
            (-2, 13),
            (29, 9),
            (49, -1),
            (78, 6),
            (99, -13),
            (121, 0),
            (151, -2),
        ]
        if i:
            p = [
                (-149, 7),
                (-123, -11),
                (-100, 4),
                (-87, 1),
                (-66, 14),
                (-40, 10),
                (-12, 15),
                (21, 9),
                (51, 12),
                (91, 1),
                (112, 17),
                (147, 5),
            ]
        z = 121 - i * 5
        for (x, y), (u, v) in zip(p, p[1:]):
            line((x, y, z), (u, v, z), [107, 57][i], 1.05)
            if i:
                line((x, y, z), (x - 14, 18, z), 106, 1.1)
    # real depth on the landing grid
    for j in range(-5, 6):
        line((j * 23, 39, 47), (j * 23, 39, 116), 105, 0.71)
    for z in (52, 60, 70, 82, 98, 114):
        line(
            (-150, 39, z),
            (150, 39, z),
            [34, 33, 33, 106, 107, 107][(52, 60, 70, 82, 98, 114).index(z)],
            0.55 if z < 70 else 0.8,
        )
    for x in (-85, 78):
        line((x, 39, 91), (x, 4, 91), 58)
        cross(x, 4, 91, 1.7, 37)
        line((x - 12, 10, 91), (x + 12, 10, 91), 107)


def solid(x, y, z, w, h, c, step=None):
    if min(w, h) <= 0:
        return
    # Equal spacing within a physical surface, no hidden pixel output.
    a = step or (
        0.52
        if z < 60
        else 0.61
        if z < 68
        else 0.72
        if z < 78
        else 0.82
        if z < 87
        else 0.91
        if z < 96
        else 0.98
    )
    m, n = max(1, ceil(w / a)), max(1, ceil(h / a))
    for j in range(n):
        v = y + h * ((j + 0.5) / n - 0.5)
        for i in range(m):
            pt(x + w * ((i + 0.5) / m - 0.5), v, z, c)


def prop(X, Y, Z, s):
    def box(x, y, d, w, h, c, depth=0, edge=0):
        z = round(Z + s * d)
        xx = X + s * x
        yy = Y + s * y
        if depth:
            back = z + max(1, round(depth * s))
            # trace the sides of the volume
            for k in range(z + 1, back + 1):
                if abs(xx) > w * s / 2:
                    a = xx - (1 if xx > 0 else -1) * w * s / 2
                    line((a, yy - h * s / 2, k), (a, yy + h * s / 2, k), edge)
                if abs(yy) > h * s / 2:
                    a = yy - (1 if yy > 0 else -1) * h * s / 2
                    line((xx - w * s / 2, a, k), (xx + w * s / 2, a, k), edge)
        solid(xx, yy, z, w * s, h * s, c)

    return box


def cow(X, Y, Z, s=1, eyes="open", ears=0, kick=0, chew=0):
    b = prop(X, Y, Z, s)
    # Little spotted calf. Y is the center of the head.
    b(-6, 10, 3, 27, 15, 101, 8, 57)
    b(-13, 9, 2, 8, 10, 200)
    b(-6, 15, 2, 7, 5, 200)
    for i in (-1, 1):
        b(-6 + i * 10, 19 + kick * i, 3, 5, 7, 15, 4, 57)
        b(-6 + i * 10, 23 + kick * i, 2, 6, 3, 129)
        b(i * 14, -6 - ears, 1, 7, 5, 200, 2, 57)
        b(i * 14, -6 - ears, 0, 4, 2, 62)
        b(i * 8, -11, 1, 4, 6, 43, 2, 42)
        b(i * 9, -14, 0, 3, 3, 92)
    b(0, 0, 0, 23, 20, 15, 7, 78)
    b(-6, -5, -1, 10, 9, 200)
    b(-8, 0, -1, 6, 4, 200)
    b(3, -8, -1, 6, 3, 200)
    for i in (-1, 1):
        if eyes == "blink":
            b(i * 6, -2, -2, 5, 1.4, 128 if i < 0 else 17)
        else:
            b(i * 6, -2, -2, 3 if eyes == "open" else 5, 5 if eyes == "open" else 7, 0)
            b(i * 6 - 0.5, -3, -3, 1.9, 1.9, 15)
            if eyes == "wow":
                b(i * 6 + 1, -0.4, -3, 1, 1, 101)
    b(0, 7 + chew, -4, 17, 8, 62, 2, 38)
    b(0, 5 + chew, -5, 16, 3, 86)
    for i in (-1, 1):
        b(i * 4, 7 + chew, -6, 2, 2.5, 110)
    b(-1, 13, 0, 13, 2, 39)
    b(-1, 15, -1, 4, 4, 43)
    b(-1, 15, -2, 2, 1, 14)


def alien(X, Y, Z, s=1, eye=0, wave=0):
    b = prop(X, Y, Z, s)
    b(0, 7, 0, 11, 10, 122, 3, 3)
    for i in (-1, 1):
        b(3 * i, 14, 0, 3, 5, 50)
        b(4 * i, 17, 0, 5, 2, 3)
        b(7 * i, 7 - wave * 3, 0, 4, 3, 50)
        b(9 * i, 8 - wave * 7, 0, 3, 5, 74)
    b(0, -1, 0, 16, 11, 50, 6, 3)
    b(0, -5, 0, 12, 6, 74)
    b(0, 4, -1, 10, 4, 50)
    for i in (-1, 1):
        b(4 * i, -2, -1, 4.5, 4.5 if eye != 1 else 1, 0)
        if eye != 1:
            b(4 * i - 0.5, -3, -2, 1.5, 1.5, 15)
    if eye == 3:
        b(0, 3, -2, 4, 1.3, 0)
        for side in (-1, 1):
            b(side * 2.35, 2.2, -2, 1, 1.5, 0)
    else:
        b(0, 3, -2, 3, 3 if eye == 2 else 1, 0)
    b(0, -10, 0, 1, 5, 51)
    b(0, -13, -1, 3, 3, 13)


def ring(X, Y, Z, rx, rz, c, dy=0, step=120):
    for j in range(step):
        a = 2 * pi * j / step
        pt(X + rx * cos(a), Y + dy * sin(a), Z + rz * sin(a), c)


def ship(X, Y, Z, s, pilot="alien", light=0, phase=0, eye=0):
    b = prop(X, Y, Z, s)
    # Curved cockpit ribs and dome.
    for j in range(21):
        w = 39 * sqrt(1 - (j / 21) ** 2)
        if pilot == "closed":
            line(
                (X - w * s / 2, Y - (j + 4) * s, Z + 2 * s),
                (X + w * s / 2, Y - (j + 4) * s, Z + 2 * s),
                [106, 33, 9, 57][j // 6],
                0.73,
            )
        elif j % 3 == 0:
            line(
                (X - w * s / 2, Y - (j + 4) * s, Z + 8 * s),
                (X + w * s / 2, Y - (j + 4) * s, Z + 8 * s),
                197,
                0.84,
            )
    for j in range(110):
        t = pi * j / 109
        pt(X + 20 * s * cos(t), Y - (4 + 21 * sin(t)) * s, Z + 3 * s, 76)
    if pilot == "alien":
        alien(X, Y - 13 * s, Z, s * 0.81, eye)
    if pilot == "cow":
        cow(X, Y - 14.5 * s, Z, s * 0.75, eye, 1)
    if pilot == "closed":
        b(-7, -16, -1, 4, 3, 76)
        b(-11, -13, -1, 4, 3, 53)
    b(0, -4, -6, 50, 4, 78)
    b(0, 0, -7, 65, 5, 57)
    b(0, 3, -7, 72, 3, 84)
    b(0, 6, -6, 59, 4, 106)
    b(0, 9, -5, 43, 3, 128)
    b(0, 12, -4, 25, 3, 52 if light else 3)
    # Lights occupy a ring in XZ. The nearest lamps sweep across the hull.
    for j in range(12):
        a = pi * (j + phase / 4) / 6
        if sin(a) < 0.01:
            b(
                29 * cos(a),
                0.5,
                2 * sin(a) - 7.6,
                3.6,
                2.6,
                14 if light else 15 if j % 3 == 0 else 37,
            )
    b(0, 3, -12, 31, 1, 15)


def beam(x, y, z, r, h, wide, c=11):
    for i in (-1, 1):
        line((x + i * r, y, z), (x + i * wide, y + h, z), c)
        line((x + i * (r - 2), y, z), (x + i * (wide - 3), y + h, z), 53)
    for q in (0.22, 0.48, 0.74, 1):
        w = r + (wide - r) * q
        ring(x, y + h * q, z, w, 6, 3 if q < 1 else c, 1.4, 95)


def planet(x, y, z, s=1):
    # A little banded gas giant with a tilted ring in depth.
    for j in range(-16, 17):
        h = s * sqrt(256 - j * j)
        line(
            (x - h, y + s * j, z),
            (x + h, y + s * j, z),
            [93, 43, 41, 38, 37, 110, 108, 106, 105][(j + 16) // 4],
            0.9,
        )
    for r in [23, 26, 27]:
        for j in range(194):
            a = j * pi / 97
            pt(
                x + s * r * cos(a),
                y + s * r * (-0.34 * sin(a) - 0.31 * cos(a)),
                z + 5 * sin(a),
                63 if r == 23 else 85,
            )


def bloom(x, y, z, s=1):
    b = prop(x, y, z, s)
    for i in (-1, 1):
        b(i * 3, 0, 0, 3, 3, 15)
        b(0, i * 3, 0, 3, 3, 15)
    b(0, 0, -1, 4, 4, 14)


def flower(x, y, z, s=1, bend=0):
    line((x, y, z), (x + bend, y - 13 * s, z), 50, 0.42)
    line((x, y - 4 * s, z), (x - 5 * s, y - 7 * s, z), 49, 0.45)
    bloom(x + bend, y - 13 * s, z, s)


def streaks(n):
    rng = Random(111)
    for j in range(70):
        a = rng.uniform(-pi, pi)
        r = rng.randint(46, 169)
        x, y = cos(a), sin(a) * 0.7
        line(
            (r * x, r * y, 118),
            ((r + n) * x, (r + n) * y, 118),
            rng.choice([106, 57, 128, 3, 77, 108, 129]),
            1.1,
        )


def model(scene):
    """Three original Cattle Drive poses. Return a count followed by Z, color, Y, X."""
    start()
    if scene == "arrival":
        stars(4, 4)
        planet(-102, -39, 112, 1.4)
        ship(3, 12, 89, 1.4, "alien", 0, 4)
    elif scene == "pasture":
        valley(11)
        cow(0, 17, 88, 0.9)
        flower(22, 38, 88, 0.83)
        ship(0, -36, 96, 0.8, "alien", 1, 11)
        beam(0, -25, 95, 9, 64, 29)
    elif scene == "getaway":
        stars(4, 5)
        planet(-102, -39, 112, 1.4)
        streaks(19)
        ship(0, 6, 89, 1.22, "cow", 1, 5, "open")
    else:
        raise ValueError(scene)
    pts = sorted(cloud.items(), key=lambda p: -p[0][2])
    return struct.pack("<H", len(pts)) + b"".join(
        struct.pack("<BBhh", z, c, y, x) for (x, y, z), c in pts
    )
