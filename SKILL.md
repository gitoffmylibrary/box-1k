---
name: box-1k
description: Create editable 3D box scenes, render stills or animated shots, and export binary STL with the BOX 1 KiB macOS executables. Also run BOX 32 VGA point models. Use for BOX models, size verification and demo films.
---

# Using BOX from an agent

Use the checkout containing this file. For a fresh install, run the following in the directory where you keep projects.

```sh
git clone https://github.com/gitoffmylibrary/box-1k.git
cd box-1k
```

Run all remaining commands from the repository root. No plugin installation or global PATH changes are needed. Keep the executable and source together if you want to run the verification tools.

## For the 32-byte VGA renderer

Use [BOX 32](box32/README.md) for point scenes. Run `python3 box32/demo.py` from the root with QEMU on PATH, then inspect `out/box32/pasture.ppm` and the VGA hash. For custom points, use `python3 box32/demo.py --model path/to/model.points`. Only the renderer is 32 bytes. Use the disposable guest, never a physical drive. The remaining instructions apply to the two 1 KiB Mac builds.

## Check the host

```sh
uname -sm
wc -c bin/box bin/box-motion
shasum -a 256 -c SHA256SUMS
```

Run the binaries on macOS x86-64 with SSE4.1, or on Apple Silicon with Rosetta. On other systems you can still write scenes, inspect source and run the static checks. Clearly identify any render you could not execute. On a Mac, Git normally preserves the executable bits. For a trusted archive that lost them, run `chmod +x bin/box bin/box-motion`. If macOS policy blocks unsigned executables, report the blocker.

## Run an isolated test

Choose a fresh output directory and remember its path if your shell resets between calls.

```sh
out=$(mktemp -d)
echo "$out"
./bin/box < examples/cube.scene > "$out/cube.ppm" &&
./bin/box stl < examples/cube.scene > "$out/cube.stl" &&
wc -c "$out/cube.ppm" "$out/cube.stl"
```

Expect 3,145,745 and 1,284 bytes. Use regular files for input and output. A filename passed as an argument selects STL and still waits for stdin. The tool does no interactive prompting.

## Make something

1. Copy [cube.scene](examples/cube.scene) into the output directory. The first row gives the camera as eye, forward, right and down XYZ triples. Keep it for a roughly 100-unit subject at the origin. Y is up and +Z faces the camera.
2. Write one solid per remaining row as `xmin ymin zmin xmax ymax zmax R G B`. Use signed decimal integers, strict min < max and RGB 0–255. Keep the file below 65,536 bytes. Avoid comments, coincident surfaces and cameras inside objects. See [scene recipes](docs/scenes.md).
3. Render and export using the same commands with the new path. To inspect a still, convert it with `sips -s format png "$out/cube.ppm" --out "$out/cube.png"`. Check framing, shadows and visible depth.
4. For N boxes verify 12N triangles and 84 + 600N STL bytes. A camera-only change should leave STL identical. Return the editable scene, render, mesh and any limitations you encountered.

For animation use the [Motion instructions](film/README.md) and the supplied trusted shots. Motion uses a different input format. Never feed it text scenes or arbitrary binary files.

## If the task is to audit BOX

Run `python3 tools/rebuild.py` with Clang, then `python3 tools/check.py`. The checks distinguish host-independent file tests from execution tests. Report skipped checks. [Design notes](docs/design.md) explain the file layout and size accounting.
