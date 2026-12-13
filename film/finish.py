"""Verify every shot and frame, then package the RGB streams with original sound."""

import subprocess, struct, hashlib, csv, sys
from pathlib import Path
from render import engine, sha

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("Hello-BOX.mp4")
assert sha("../bin/box-motion") == engine and Path("../bin/box-motion").stat().st_size == 1024
files = []
nf = 0
allsha = hashlib.sha256()
with open("ledger.csv", "w") as log:
    w = csv.writer(log)
    w.writerow(
        [
            "first_frame",
            "last_frame_inclusive",
            "shot",
            "shot_start",
            "shot_end_exclusive",
            "executable_sha256",
            "shot_sha256",
            "input_range_sha256",
            "ppm_batch_sha256",
        ]
    )
    for s in sorted(Path("shots").glob("*.box")):
        data = s.read_bytes()
        n = struct.unpack_from("<i", data, 4)[0]
        for start in range(0, n, 12):
            end = min(n, start + 12)
            file = Path("frames") / f"{s.stem}_{start:03d}.ppm"
            proof = file.with_suffix(".proof").read_text().split()
            assert proof == [
                engine,
                sha(s),
                hashlib.sha256(struct.pack("<ii", start, end) + data[8:]).hexdigest(),
                sha(file),
                str(start),
                str(end),
            ], file
            payload = file.read_bytes()
            assert len(payload) == (end - start) * 2764816
            assert all(
                payload[j : j + 16] == b"P6\n720 1280\n255\n"
                for j in range(0, len(payload), 2764816)
            )
            allsha.update(payload)
            files.append(file)
            w.writerow([nf, nf + end - start - 1, s.name, start, end] + proof[:4])
            nf += end - start
assert nf == 1440
print(nf, len(files), allsha.hexdigest(), flush=True)
cmd = [
    "ffmpeg",
    "-loglevel",
    "error",
    "-y",
    "-f",
    "image2pipe",
    "-c:v",
    "ppm",
    "-framerate",
    "24",
    "-i",
    "-",
    "-i",
    "score.wav",
    "-c:v",
    "libx264",
    "-crf",
    "14",
    "-preset",
    "medium",
    "-pix_fmt",
    "yuv420p",
    "-threads",
    "6",
    "-c:a",
    "aac",
    "-b:a",
    "256k",
    "-movflags",
    "+faststart",
    "-metadata",
    "title=Hello? | BOX",
    "-metadata",
    "comment=Rendered by BOX Motion / 1024 bytes / " + engine,
    str(out),
]
with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
    for f in files:
        p.stdin.write(f.read_bytes())
    p.stdin.close()
    assert p.wait() == 0
