from studio import *


def title(end=False):
    shot("18" if end else "01", 4 if end else 3)
    a = E(39, 62) if end else E(-4, 16)
    pop = jump(37, 54) * 5 if end else jump(-2, 14) * 8
    d = E(0, 66)
    cam((0, 0, 0), 88, 245 - 14 * d)
    sky("040922", "3855a8", (-0.7 + 1.65 * d, 1, 1))
    stars(24, -70, -28, 86)
    robot(
        0,
        -49 + 25 * a + pop,
        -10,
        1.14,
        blink=blink(22, 58),
        look=2 * S(65),
        smile=1.5,
        wave=0,
        on=pulse(26, 42, 5),
        extend=jump(10, 29) * 6,
    )
    B(0, -55.5, 11, 100, 110, 7, "101a3f")
    B(0, -2, 11, 100, 3, 8, "475588")
    for i in (-1, 1):
        B(i * 26, -1.5, 17, 11, 7, 6, "ffbc30")
        for j in (-1, 0, 1):
            B(i * 26 + j * 3.5, -3, 20, 2.7, 7, 3, "f08621")
    text(
        "BOX",
        0,
        -20,
        17,
        56,
        "fff6c9",
        5,
        lambda i: (0, jump(1 + 3 * i, 14 + 3 * i) * 3, 0),
        0.06,
    )
    text("1024 BYTES", 0, -38, 16, 61, "60edff", 2, bold=0.18)
    text("3D RAY TRACER", 0, -50, 16, 60, "ffc75f", 2, bold=0.18)
    save()


title()
shot("02", 4)
cam((0, 29, 0), 100, 179, 0.36, 0.25, orbit=(-10, 1130))
sky("080625", "533e93", (0.1 + E(0, 95), 1, 0.6))
stars(26, -168, 76, 130)
moon(-69, 93, -152, 33, "fffad9")
water(-15, -5000, 61, 100)
for i in range(18):
    B(-46 + S(39, i * 4) * 6, -14.6, -153 + i * 7, 10 + 5 * S(25, i), 0.25, 1.7, "87bcf6")
dock()
robot(
    head=1.2 * S(58),
    look=3 * E(10, 18) - 6 * E(46, 53) + 4 * E(73, 79),
    up=1.6 * E(62, 70),
    blink=blink(35, 68),
    wave=E(70, 84),
)
save()
shot("03", 3)
cam((0, 50, 0), 71, 137, -0.17, -0.03)
u = signal(15)
sky(
    mix("080422", "371747", u),
    mix("225c95", "e69659", u),
    (0.48 + u, 1, 1),
    (0.74 + u * 0.22, 1, 0.84 + 0.23 * u),
)
stars(20, -80, 51, 120)
water(-15, -3200, 17, 100)
dock()
robot(
    head=2 * S(30),
    look=2,
    blink=blink(8, 59),
    up=1,
    smile=1.6,
    wave=0.96 + 0.09 * S(13),
    on=u,
    extend=7 * u,
)
text(
    "HELLO?",
    0,
    86,
    0,
    48,
    "ffedaa",
    2,
    lambda i: (0, 46 * (1 - E(i * 1.4, 11 + i * 1.4)) + S(31, i * 3), 0),
    0.17,
)
save()
# 10-12.5 Looking for a signal over the shoulder.
shot("04", 2.5)
cam((-23, 29, 0), 94, 163 - 26 * E(0, 58), 0.14, 0.095)
sky("08092c", "6756a0", (0.52, 1, 0.84))
water(-15, -5800, 55, 129)
stars(24, -120, 41, 114)
dock(reverse=True)
robot(back=True, head=2 * jump(22, 42), wave=0.95 + 0.08 * S(10) - 0.08 * E(24, 51))
# The duck crosses to screen right and continues in the same direction in 05.
dx = -95 + 21 * E(0, 58)
duck(dx, -16 + S(27), -129, 1.12)
glint = jump(10, 31)
B(dx + 8, 10, -129, 1, 8 * glint + 0.02, 1, "fff399")
B(dx + 8, 10, -129, 7 * glint + 0.02, 1, 1, "fff399")
save()
# 12.5-15.5
shot("05", 3)
cam((0, 10, 0), 53, 95 + E(22, 29) * 23, 0.28, 0.15)
sky("08092c", "6756a0", (0.55, 1, 0.88))
water(0, -2500, 54, 64)
stars(11, -89, 42, 100)
duck(
    -10 + 15 * ramp(-4, 72),
    -1 + 1.1 * S(36),
    0,
    1.12,
    blink=blink(35),
    flap=2.4 * jump(27, 33) + 2.4 * jump(37, 44),
)
for i in range(6):
    B(
        -27 + 15 * ramp(0, 72) - i * 4,
        0.55,
        (-1) ** i * (5 + i),
        8 + S(22, i),
        0.55,
        1.5,
        "50b2dd",
    )
save()
# 15.5-17
shot("06", 1.5)
cam((0, 32, 0), 52, 126 - 5 * E(9, 17), -0.1, 0.095)
sky("0a0928", "60468e")
stars(16, -100, 43, 92)
water(-15, -4000, 21, 80)
dock()
robot(
    look=3 - 6 * E(12, 17),
    blink=blink(6, 23) + 0.6 * E(27, 34),
    up=-1,
    head=-2 * E(23, 34),
    sad=1,
    wave=1 - E(11, 25),
)
save()
# 17-21
shot("07", 4)
t = E(10, 36)
u = signal(40)
cam((0, 49 + 23 * t, 0), 90, 184 - 14 * t, 0.24, 0.09)
sky(
    "070421",
    mix("553f80", "ffaa44", u),
    (-0.7 + 1.7 * t, 1, 0.54),
    (0.6 + u * 0.25, 0.95, 0.91),
)
stars(27, -129, 92, 135)
water(-15, -3000, 22, 100)
dock()
wag = E(3, 18) - E(82, 95)
robot(
    wave=0.94 * wag + 0.06 * S(14),
    head=1.5 * S(33) - 2 + 2 * E(0, 10),
    blink=blink(4, 80),
    smile=1.4 * wag,
    sad=1 - wag,
    up=-1 + 3 * wag,
    extend=54 * t + 9 * jump(28, 42) + 5 * u - 60 * E(80, 94),
    on=u,
)
for i in range(3):
    for d in (-1, 1):
        h = jump(39 + 12 * i, 53 + 12 * i)
        B(d * (10 + 14 * h), 119, 0, 0.03 + 2 * h, 0.03 + 9 * h, 0.03 + h, "ffda76")
save()
# 21-23
shot("08", 2)
cam((3, 13, 0), 41, 105 - 17 * E(0, 25), 0.31, 0.08)
sky("08052a", "944880", (-0.3, 1, 1))
water(0, -2300, 33, 48)
duck(0, -1 + 0.65 * S(34), 0, 1.12, blink=blink(11, 21), flap=1.6 * jump(32, 42))
save()
# 23-27
shot("09", 4)
cam((0, 26, 0), 111, 150 + 44 * E(5, 95), -0.4, 0.29)
sky("060425", "784c8c", (-0.5, 1, 0.35), (0.54, 0.84, 0.65))
stars(25, -228, 92, 146)
moon(28, 102, -142, 33, "ffffe0")
water(-15, -3000, 68, 125)
dock()
# Walk to the same front edge, then let feet swing over it.
sit = E(14, 26)
robot(
    0,
    -8 * sit,
    15 * E(0, 19),
    sit=sit,
    head=-4 * E(35, 61),
    kick=2.0 * S(32, 16),
    extend=-6,
    on=jump(52, 72) * 0.57,
    up=-2.3 * E(30, 72),
    sad=1.6,
    blink=blink(17) + 0.5 * E(42, 70),
)
save()
# 27-30 Signal appears across the water.
shot("10", 3)
u = signal(21)
push = E(25, 71)
cam((19 + 6 * push, 28 + 9 * push, 0), 102 - 17 * push, 165 - 19 * push, -0.10, 0.06)
sky("09072b", mix("665193", "ffb471", u), (-0.4, 1, 0.78), (0.65, 0.92, 0.85))
water(-15, -5000, 48, 147)
stars(23, -208, 64, 183)
dock(reverse=True)
rise = E(28, 49)
robot(
    0,
    -8 + 8 * rise,
    -15 + 10 * rise,
    head=-4 + 6 * E(26, 40),
    sit=1 - rise,
    extend=-6 + 14 * E(34, 46),
    back=True,
    wave=E(50, 63),
)
tower(u, 0.26, at=(86, -15, -181), size=1.19)
for i in range(13):
    B(
        37 + i * 3.2 + S(49, 4 * i) * 1.6,
        -14.55,
        -30 - i * 9,
        3 + (i % 3) * 2,
        0.45,
        3,
        mix("175087", "ffbe50", u),
    )
save()
# 30-32.5 Answer from the lantern
shot("11", 2.5)
u = signal(6)
cam((0, 80, 0), 45, 52 + 42 * E(0, 55), -0.2, 0.07)
sky(
    mix("0b0c30", "573345", u),
    mix("70478b", "ffba63", u),
    (-1 + 1.6 * E(1, 50), 1, 0.6),
    (0.65 + 0.35 * u, 1, 0.86 + 0.2 * u),
)
stars(12, -150, 100, 101)
water(0, -6500, 0, 50)
tower(u, 0.26)
save()
# 32.5-36.5
shot("12", 4)
t = E(2, 86)
cam((0, 52, 0), 96, 215, 0, 0.17, orbit=(52, 556))
sky(
    mix("150937", "307fe8", t),
    mix("f89068", "ffefb7", t),
    (-1.6 + 3 * t, 0.5 + t, 0.64),
    (0.64, 1, 0.91),
)
moon(4, 89 + 29 * t, -132, 39, "fff7b1")
clouds(5, -164, 99, 165, mix("fa8981", "ffeedb", t))
birds(4, -72, 104, -80)
water(0, -2800, 42, 86, t)
tower(1, 0.26 + 0.74 * t)
save()
# 36.5-40.5
shot("13", 4)
cam((0, 79, 14), 36, 75 - 19 * E(0, 68), 0.2, 0.018)
sky("54a8fd", "fce6aa", (-0.2 + 1.2 * E(0, 83), 1, 0.83))
water(0, -6500, 0, 50, 1)
tower(0.82, 1)
u = signal(43)
# The second robot rounds the lantern from the port walkway.
robot(
    -5 - 9.4 * E(2, 8) + 16.4 * E(16, 34),
    71.5 + 3.5 * jump(16, 34) + 2 * jump(53, 70),
    -14 + 28 * E(8, 17),
    0.235,
    True,
    head=2 * S(24),
    wave=E(25, 36) + 0.072 * S(11),
    blink=blink(39, 74),
    smile=1.5,
    look=-1,
    on=u,
    extend=7 * u,
)
sparks(2, 83, 16, 17, 20, 0.41)
save()
# 40.5-43.5
shot("14", 3)
cam((0, 38, 0), 65, 136 - 18 * jump(3, 28), -0.22, 0.12)
sky("1987f0", "fff3cd", (0.53, 1, 1))
clouds(8, -86, 61, 92, "ffefe2")
water(-15, -3200, 25, 97, 1)
dock(day=1)
u = signal(18)
robot(
    head=3 * jump(5, 20) + S(21),
    look=1,
    blink=blink(2, 13, 53),
    wave=E(10, 22) + 0.1 * S(11, 4),
    smile=1.6 * E(9, 20),
    on=u,
    extend=5 * u,
)
sparks(0, 40, 1, 24, 10, 1.28)
save()
# 43.5-45.5
shot("15", 2)
cam((0, 84, 16), 23, 78, 0.09, 0)
sky("147bde", "fff5e6")
water(0, -6500, 0, 50, 1)
tower(0.82, 1)
robot(
    1,
    71.5 + 1.5 * jump(16, 36),
    14,
    0.235,
    True,
    head=2 * S(26),
    wave=0.94 + 0.1 * S(12),
    blink=blink(21),
    smile=1.8,
    look=-1,
    on=pulse(3, 28, 6),
)
heart(1, 85 + 4 * E(0, 15) + 0.65 * S(39), 20, 1.19, "ff459a")
save()
# 45.5-49
shot("16", 3.5)
v = jump(8, 20) * 6 + jump(23, 36) * 10 + jump(41, 117) * 120
cam((0, 17 + v * 0.73 - 4 * E(67, 83), 0), 56, 130, 0.24, 0.12)
sky("2275df", "fff2dc", (0.5, 1, 0.9))
clouds(6, -130, 128, 154, "fff0db")
birds(3, -70, 136, -68)
water(0, -2300, 41, 60, 1)
duck(
    -9 + 11 * E(1, 79),
    -0.75 + v,
    0,
    1.12,
    blink=blink(3, 35, 77),
    flap=2 * jump(8, 20) + 2 * jump(23, 36) + 3 * jump(41, 91),
)
for j, q in enumerate([8, 23, 41]):
    sparks(-9 + 5 * j, 0, 0, 9, q, [0.38, 0.47, 0.85, 0.72][j], "afffff")
save()
# 49-52
shot("17", 3)
cam((0, 46, 0), 70, 157 + 11 * E(2, 70), 0.12, 0.04)
sky("1d94ff", "ffe4ac")
clouds(9, -132, 60, 130, "fff4cd")
water(-15, -3200, 25, 97, 1)
dock(day=1)
u = K(0, {(-43, pi / 76, pi / 2, pi - 0.657): 1})
b = jump(20, 32)
robot(
    head=-4 * b,
    smile=1.5 * E(30, 52),
    look=1,
    blink=blink(20, 48),
    up=2 * u,
    extend=-7.8 * E(8, 20),
    wave=1 - E(4, 17),
)
duck(
    2 - 2 * E(-2, 22),
    -15.75 + 120 * u + 6 * jump(22, 34) - 4 * b,
    1,
    1.12,
    blink=blink(34),
    flap=2 * jump(42, 54),
)
sparks(0, 56, 4, 21, 18, 1.12, "fff6cc")
save()
# 52-56 Product proof in solid type.
shot("18", 4)
v = E(0, 90)
cam((0, 1, 0), 102, 224 - 17 * v, 0, 0.055)
sky("080627", "263075", (-0.81 + 1.6 * v, 1, 0.93))
stars(35, -110, -140, 205)


def slide(f, d=1):
    return lambda i: (
        0,
        d
        * (
            130 * (1 - E(f + i * 1.15, f + 10 + i * 1.15))
            - 3 * jump(f + 8 + i * 1.15, f + 16 + i * 1.15)
        ),
        0,
    )


text("EVERY FRAME", 0, 42, 0, 79, "fff1cf", 3, slide(-10), 0.18)
text("RENDERED BY", 0, 27, 0, 79, "fff1cf", 3, slide(-4), 0.18)
text("1024", 0, -3, 0, 80, "ffbc32", 7, slide(12, -1), 0.27)
text("BYTES", 0, -33, 0, 70, "66faff", 5, slide(22, -1), 0.1)
sparks(0, -5, -10, 30, 20, 1.6)
save()
# 56-60 Three of a kind
shot("19", 4)
cam((0, 0, 0), 88, 231 + 14 * E(32, 95))
sky("040922", "3855a8", (-0.66 + 1.35 * E(0, 80), 1, 1))
stars(24, -70, -28, 86)
a = E(-4, 16)
v = E(78, 95)
robot(
    -19,
    -34 + 16 * a - 24 * v + 4 * jump(3, 19),
    -8,
    0.82,
    smile=1.3,
    look=1,
    blink=blink(23, 66),
    on=signal(15),
    wave=0,
    extend=jump(10, 29) * 4,
)
robot(
    19,
    -38 + 20 * E(0, 22) - 27 * v + 5 * jump(6, 22),
    -8,
    0.82,
    blue=True,
    smile=1.3,
    look=-1,
    blink=blink(31, 62),
    on=signal(27),
    extend=-7.8 * E(20, 33),
)
duck(19, 78 - 49 * E(17, 36) + 6 * jump(36, 47) - 27 * v, -6, 0.83, flap=2 * jump(52, 59))
B(0, -55.5, 11, 100, 110, 7, "101a3f")
B(0, -2, 11, 100, 3, 8, "475588")
for i in (-1, 1):
    B(i * 26, -1.5, 17, 11, 7, 6, "ffbc30")
    for j in (-1, 0, 1):
        B(i * 26 + j * 3.5, -3, 20, 2.7, 7, 3, "f08621")
text(
    "BOX", 0, -20, 17, 56, "fff6c9", 5, lambda i: (0, jump(1 + 3 * i, 14 + 3 * i) * 3, 0), 0.06
)
text("3D RAY TRACER", 0, -38, 16, 68, "60edff", 2, bold=0.18)
text("YOUR TURN", 0, -52, 16, 49, "ffca4b", 2, slide(39, -1), 0.14)
save()
