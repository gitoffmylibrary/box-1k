from pathlib import Path
import subprocess, sys, concurrent.futures, struct, hashlib, time


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


engine = "f32d855d8cb44835a6b08a29d3deea3ce3beb659262f45b8d33b5c7c5b6a46db"


def run(job):
    scene, start, end, out = job
    assert sha("../bin/box-motion") == engine
    path = Path("shots") / (scene + ".box")
    data = path.read_bytes()
    raw = Path("tests") / (out.name + ".input")
    raw.write_bytes(struct.pack("<ii", start, end) + data[8:])
    t = time.time()
    with raw.open("rb") as src, out.open("wb") as dst:
        subprocess.run(["../bin/box-motion"], stdin=src, stdout=dst, check=True)
    assert out.stat().st_size == (end - start) * 2764816, (out, out.stat().st_size)
    print(out, round(time.time() - t, 1), flush=True)
    if out.parent.name == "frames":
        out.with_suffix(".proof").write_text(
            " ".join([engine, sha(path), sha(raw), sha(out), str(start), str(end)])
        )


def go(args):
    jobs = []
    for arg in args:
        if ":" in arg:
            s, frames = arg.split(":")
            for f in map(int, frames.split(",")):
                jobs.append((s, f, f + 1, Path("tests") / f"{s}_{f}.ppm"))
        else:
            path = Path("shots") / (arg + ".box")
            N = struct.unpack_from("<i", path.read_bytes(), 4)[0]
            for f in range(0, N, 12):
                jobs.append((arg, f, min(N, f + 12), Path("frames") / f"{arg}_{f:03d}.ppm"))
    with concurrent.futures.ThreadPoolExecutor(7) as pool:
        list(pool.map(run, jobs))


if __name__ == "__main__":
    go(sys.argv[1:])
