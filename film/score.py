"""Hello? Original stereo score and Foley. All sound generated from waveforms."""

import numpy as np, wave

sr = 48000
pi = np.pi
tau = 2 * pi
rng = np.random.default_rng(702)
bus = np.zeros((sr * 60, 2))
echo = np.zeros_like(bus)


def start(d):
    return np.arange(int(sr * d)) / sr


def put(a, x, v=1, p=0, send=0.12):
    i = int(sr * a)
    if i < 0:
        x = x[-i:]
        i = 0
    x = x[: len(bus) - i]
    if not len(x):
        return
    arr = x[:, None] * v * np.sqrt([1 - p, 1 + p])
    bus[i : i + len(x)] += arr
    echo[i : i + len(x)] += arr * send


def env(t, a=0.005, d=0.16):
    return np.minimum(1, t / a) * np.maximum(0, np.minimum(1, (t[-1] - t) / d))


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def tone(a, m, d=0.32, v=0.14, k="mallet", p=0):
    f = hz(m)
    t = start(d + 0.07)
    w = tau * f * t
    e = env(t, 0.004, 0.09)
    if k == "mallet":
        x = (
            np.sin(w + 1.2 * np.sin(w * 2) * np.exp(-t * 34))
            + 0.27 * np.sin(w * 2.001)
            + 0.18 * np.sin(w * 3.99) * np.exp(-t * 17)
        ) * np.exp(-t * 4.1)
    elif k == "bell":
        x = (
            np.sin(w)
            + 0.29 * np.sin(w * 2.005)
            + 0.18 * np.sin(w * 3.01)
            + 0.12 * np.sin(w * 4.93) * np.exp(-t * 9)
        ) * np.exp(-t * 1.95)
    elif k == "bass":
        x = np.tanh(
            1.25 * np.sin(w) + 0.39 * np.sin(2 * w) + 0.14 * np.sin(3 * w + 0.3)
        ) * np.exp(-t * 2.5)
    elif k == "lead":
        x = (
            np.sin(w + 0.15 * np.sin(tau * 5 * t))
            + 0.22 * np.sin(w * 2.001)
            + 0.24 * np.sin(3 * w)
            + 0.08 * np.sin(5 * w)
        ) * np.exp(-t * 1.6)
    elif k == "pad":
        e = env(t, 0.22, 0.45)
        x = (
            np.sin(w)
            + 0.6 * np.sin(0.997 * w)
            + 0.46 * np.sin(2.002 * w)
            + 0.2 * np.sin(w * 3.001)
        ) * 0.52
    elif k == "keys":
        x = (
            np.sin(w + np.exp(-6 * t) * 1.3 * np.sin(w * 1.002))
            + 0.33 * np.sin(w * 2 + 0.1)
            + 0.23 * np.sin(w * 3) * np.exp(-6 * t)
        ) * np.exp(-2.4 * t)
    put(a, x * e, v, p, 0.22 if k in ["bell", "lead", "pad"] else 0.06)


def noise(t, f=3000, low=200):
    n = len(t)
    q = np.fft.rfftfreq(n, 1 / sr)
    z = np.fft.irfft(
        np.fft.rfft(rng.normal(size=n))
        * np.exp(-((q / f) ** 2))
        * (1 - np.exp(-((q / low) ** 2))),
        n,
    )
    return z / (z.std() + 0.00001)


def kick(a, v=0.37):
    t = start(0.32)
    put(
        a,
        (
            np.sin(tau * (54 * t + 2.08 * (1 - np.exp(-56 * t))))
            + 0.09 * noise(t, 4300) * np.exp(-140 * t)
        )
        * np.exp(-t * 14)
        * env(t, 0.001, 0.045),
        v,
        0,
        0,
    )


def snap(a, v=0.13):
    t = start(0.2)
    x = noise(t, 8400, 1100) * (
        np.exp(-t * 26)
        + np.exp(-np.abs(t - 0.017) * 300)
        + 0.51 * np.exp(-np.abs(t - 0.031) * 350)
    )
    put(
        a,
        (x * 0.62 + 0.35 * np.sin(tau * 188 * t) * np.exp(-22 * t)) * env(t, 0.001, 0.04),
        v,
        0.08,
        0.09,
    )


def hat(a, v=0.047, long=False):
    t = start(0.18 if long else 0.078)
    put(
        a,
        noise(t, 15000, 7500) * np.exp(-t * (19 if long else 65)) * env(t, 0.002, 0.03),
        v,
        rng.uniform(-0.35, 0.35),
        0.03,
    )


def click(a, m=50, v=0.19):
    t = start(0.13)
    x = (
        noise(t, 5300, 600) * 0.24
        + np.sin(tau * hz(m) * t)
        + 0.39 * np.sin(tau * hz(m) * 2.34 * t)
    )
    put(a, x * np.exp(-42 * t) * env(t, 0.0005, 0.02), v, 0, 0.08)


def swoop(a, d, f, g, v=0.12, p=0, mode="sine"):
    t = start(d)
    u = t / d
    phase = tau * np.cumsum(f * (g / f) ** u) / sr
    x = np.sin(phase) * 0.8 + 0.23 * np.sin(2 * phase)
    if mode == "air":
        x = noise(t, 2000, 170) * 0.74 + 0.22 * np.sin(phase)
    if mode == "spring":
        x = np.sin(phase + np.sin(tau * 12 * t) * 3.3 * (1 - u)) + 0.27 * np.sin(phase * 2)
    put(a, x * np.sin(pi * u) ** 1.45, v, p, 0.13)


def quack(a, d=0.19, p=0):
    t = start(d)
    u = t / d
    ph = tau * np.cumsum(460 + 294 * np.sin(pi * u**0.48) + 38 * np.sin(70 * t) - 150 * u) / sr
    x = np.tanh(
        1.4 * np.sin(ph)
        + 0.68 * np.sin(ph * 2)
        + 0.6 * np.sin(ph * 3.04)
        + 0.27 * np.sin(ph * 5)
        + 0.09 * noise(t, 4900)
    )
    put(a, x * env(t, 0.022, d * 0.44), 0.203, p, 0.10)


def signal(a, base=74, step=3, p=-0.1):
    for i, m in enumerate((base, base + step, base + 7)):
        t = a + 0.5 * i
        d = 0.24 if i != 2 else 0.69
        swoop(t - 0.025, 0.087, hz(m) / 1.35, hz(m), 0.14, p)
        tone(t + 0.029, m, d, 0.156, "lead", p)
        tone(t + 0.034, m - 12, d, 0.133, "bell", p)
        click(t, m - 26, 0.083)


def splash(a, d=0.75, v=0.11):
    t = start(d)
    put(a, noise(t, 4800, 210) * np.exp(-5 * t / d) * env(t, 0.028, 0.11), v, -0.15, 0.18)
    for i in range(9):
        f = rng.uniform(350, 1300)
        swoop(
            a + rng.uniform(0.03, d * 0.76),
            0.094,
            f,
            1.55 * f,
            v * 0.48,
            rng.uniform(-0.55, 0.55),
        )


# Two-bar motif over D minor, opening out to its relative major at dawn.
chords = {
    "d": (38, [57, 60, 62, 65, 69]),
    "b": (34, [53, 57, 60, 62, 65]),
    "f": (29, [53, 57, 60, 64, 67]),
    "c": (36, [55, 60, 62, 64, 67]),
    "g": (31, [55, 58, 62, 65, 69]),
    "a": (33, [52, 57, 61, 64, 67]),
}
progression = "dbfcdbfcdbga" + "bdc" + "fcdbfcdbfgbcfff"
assert len(progression) == 30
for j, key in enumerate(progression):
    a = 2 * j
    b, ns = chords[key]
    quiet = j in [7, 10, 11, 12, 13, 14, 15]
    dance = 16 <= j <= 25
    for i, m in enumerate(ns):
        tone(a + 0.018 * i, m, 2.38, 0.037 if quiet else 0.052, "pad", (-0.6 + 0.3 * i))
        if j not in [13, 14, 15]:
            tone(
                a + 0.014 * i,
                m + 12 * (j in [12, 28]),
                1.18,
                0.06 if dance else 0.048,
                "keys",
                0.52 - 0.24 * i,
            )
    if j not in [13, 14, 15]:
        for pos, off in (
            [(0, 0), (0.75, 12), (1, 0), (1.5, 7), (1.75, 12)]
            if dance
            else [(0, 0), (0.76, 7), (1.5, 12)]
            if not quiet
            else [(0, 0)]
        ):
            tone(
                a + pos,
                b + off,
                0.41 if off == 0 else 0.19,
                0.23 if not quiet else 0.108,
                "bass",
            )
    if j in [1, 2, 4, 5, 8, 9, 11, 12, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28]:
        for i, idx in enumerate([0, 2, 3, 2, 4, 3, 2, 1]):
            tone(
                a + i * 0.25 + 0.008 * (i % 2),
                ns[idx] + 12,
                0.34,
                0.042 if not dance else 0.065,
                "mallet",
                (0.35 if i % 2 else -0.35),
            )
    if dance or j in [0, 1, 2, 3, 4, 5, 8, 9, 26, 27, 28]:
        for pos in [0, 0.5, 1, 1.5] if dance else [0, 0.75, 1.25]:
            kick(a + pos, 0.31 if dance else 0.225)
        for pos in [0.5, 1.5]:
            snap(a + pos, 0.127 if dance else 0.086)
        for i in range(8):
            hat(a + 0.25 * i, 0.047 if i % 2 else 0.022, i % 4 == 3)
    if dance:
        for i in [1, 3, 6, 7]:
            tone(a + 0.25 * i, ns[1] + 12, 0.16, 0.054, "keys", 0.43)
            tone(a + 0.25 * i, ns[-1] + 12, 0.16, 0.042, "keys", -0.43)
for a, m in [
    (0, 74),
    (0.25, 77),
    (0.5, 81),
    (1.25, 84),
    (1.75, 81),
    (2.5, 77),
    (3, 72),
    (4.5, 69),
    (5, 72),
    (5.75, 76),
    (6.25, 79),
    (6.5, 76),
    (11, 81),
    (11.75, 79),
    (12, 76),
    (23.5, 69),
    (24, 65),
    (25, 62),
]:
    tone(a, m, 0.54, 0.098, "bell", -0.12)
# Motion accents and character dialogue
swoop(0, 0.48, 160, 880, 0.20, 0, "spring")
for t in [0.14, 0.28, 0.54, 1.1, 1.7, 2.6, 3.1, 4, 5.13, 6.2, 7.13]:
    click(t, 55 + int(t * 10) % 20)
swoop(2.65, 0.59, 700, 116, 0.13, 0, "air")
signal(7.625)
swoop(10, 0.8, 800, 210, 0.09, 0, "air")
tone(10.96, 93, 0.95, 0.10, "bell", 0.34)
splash(12.5, 0.8, 0.103)
quack(13.62, 0.19, 0.12)
quack(14.04, 0.25, 0.16)
click(15.5, 49)
swoop(15.7, 0.53, 450, 180, 0.146, -0.12)
click(16.55, 53)
swoop(17.28, 1.23, 83, 1340, 0.145, 0, "spring")
for i in range(9):
    click(17.5 + 0.105 * i, 51 + 3 * i, 0.096)
signal(17 + 40 / 24, 86, 3)
swoop(20.32, 0.66, 1300, 80, 0.20, 0, "spring")
click(21, 37, 0.25)
click(21.54, 76, 0.097)
click(21.96, 76, 0.097)
quack(22.36, 0.34)
swoop(23.29, 0.59, 430, 82, 0.116)
click(23.92, 43)
swoop(25.16, 0.86, 640, 255, 0.096)
signal(27.875, 62, 3, 0.34)
signal(30.25, 74, 3, 0.17)
swoop(31.42, 1.34, 92, 787, 0.116, 0, "air")
for a in [32.5, 36.5, 40.5, 43.5, 45.5, 49, 52, 56]:
    kick(a, 0.33)
    swoop(a - 0.26, 0.36, 240, 1150, 0.087, 0, "air")
for a, m in [
    (32.5, 77),
    (32.75, 81),
    (33, 84),
    (33.75, 81),
    (34.25, 79),
    (34.75, 76),
    (35.25, 72),
    (35.75, 76),
    (36.5, 74),
    (37, 77),
    (37.5, 81),
    (42.5, 84),
    (43, 81),
    (43.75, 79),
    (44, 81),
    (44.25, 84),
    (45, 89),
]:
    tone(a, m, 0.61, 0.135, "lead", 0.04)
    tone(a + 0.04, m + 12, 0.5, 0.057, "bell", -0.32)
swoop(36.71, 1.04, 194, 699, 0.14, 0, "spring")
signal(36.5 + 43 / 24, 74, 3, 0.18)
signal(41.25, 77, 4, -0.25)
for i, m in enumerate([77, 81, 84, 89, 93]):
    tone(43.57 + i * 0.13, m, 0.8, 0.129, "bell")
for t, d in [(45.83, 0.40), (46.46, 0.54), (47.21, 1.34)]:
    swoop(t, d, 195, 736, 0.134, 0, "spring")
    quack(t + 0.04, d * 0.52)
    splash(t, 0.48, 0.079)
swoop(49.01, 1.1, 1280, 93, 0.14)
click(49.99, 42, 0.3)
swoop(49.94, 0.58, 186, 532, 0.13, 0, "spring")
quack(50.77, 0.30)
for i, m in enumerate([65, 69, 72, 77, 81, 84, 89]):
    tone(51.9 + i * 0.16, m, 0.55, 0.124, "mallet", -0.55 + i * 0.16)
    click(51.89 + i * 0.16, m - 18, 0.1)
for a, m in [
    (53.5, 81),
    (54, 84),
    (54.5, 89),
    (55.5, 91),
    (56, 89),
    (56.25, 84),
    (56.5, 81),
    (57, 77),
]:
    tone(a, m, 0.68, 0.122, "bell")
swoop(55.62, 0.61, 122, 628, 0.12, 0, "spring")
signal(56.625, 77, 4)
quack(58.17, 0.26)
for m in (41, 53, 57, 60, 65, 69, 72, 77):
    tone(58.52, m, 1.28, 0.078, "keys", 0.4 if m % 2 else -0.4)
swoop(59.27, 0.63, 780, 123, 0.122, 0, "air")
# Sea ambience and short stereo reflections
for i in range(0, 58, 2):
    t = start(3.45)
    if i < 2 or i > 50:
        continue
    put(
        i,
        noise(t, 2500, 75) * np.sin(pi * t / 3.45) ** 2,
        0.024 if 22 <= i <= 30 else 0.012,
        (-1) ** (i // 2) * 0.7,
        0,
    )
for j, (delay, v) in enumerate(
    [
        (0.083, 0.33),
        (0.146, 0.29),
        (0.25, 0.25),
        (0.375, 0.62),
        (0.5, 0.19),
        (0.75, 0.32),
        (0.931, 0.16),
        (1.125, 0.16),
    ]
):
    n = int(delay * sr)
    bus[n:] += echo[:-n, :: (-1 if j % 2 else 1)] * v
bus *= np.minimum(1, np.arange(len(bus))[::-1] / (sr * 0.18))[:, None]
bus = 0.94 * np.tanh(bus * 1.52)
with wave.open("score.wav", "wb") as w:
    w.setparams((2, 2, sr, 0, "NONE", "NONE"))
    w.writeframes((bus * 32767).astype("<i2").tobytes())
