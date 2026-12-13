<h1 align="center">BOX</h1>

<p align="center"><strong>A 1,024-byte ray tracer for macOS and a 32-byte 3D point-cloud renderer for VGA.</strong></p>

<p align="center">
  <a href="box32/README.md">Run BOX 32</a> ·
  <a href="src/box.s">Still source</a> ·
  <a href="src/motion.s">Motion source</a> ·
  <a href="SKILL.md">Agent guide</a> ·
  <a href="docs/design.md">Inside the engine</a> ·
  <a href="film/README.md">Render the film</a> ·
  <a href="LICENSE">MIT License</a>
</p>

<p align="center">
  <img width="18%" src="docs/images/hello.png" alt="A little robot under the word HELLO?">
  <img width="18%" src="docs/images/duck.png" alt="A yellow rubber duck on the night sea">
  <img width="18%" src="docs/images/beacon.gif" alt="The sun rises as the camera moves around a striped lighthouse">
  <img width="18%" src="docs/images/heart.png" alt="A blue robot sends a pink heart">
  <img width="18%" src="docs/images/perch.png" alt="The duck lands on the robot">
</p>

<p align="center"><em>Hello?</em> · 19 shots · 1,440 frames · One BOX Motion executable drew every frame, even the lettering.</p>

## One more thing · BOX 32

We made *Cattle Drive*, a 24-second stop-motion short, with [BOX 32](box32/README.md). This 32-byte 3D point-cloud renderer projects each colored point onto a VGA screen. We posed the cast 111 times and ran the same binary once per pose.

<p align="center">
  <a href="box32/images/arrival.png"><img width="32%" src="box32/images/arrival.png" alt="An alien arrives in a flying saucer"></a>
  <a href="box32/README.md"><img width="32%" src="box32/images/beam.gif" alt="A tractor beam lifts a calf out of a valley"></a>
  <a href="box32/images/getaway.png"><img width="32%" src="box32/images/getaway.png" alt="The calf makes a getaway in the saucer"></a>
</p>

```text
b0 13 cd 10 fa bc 1e 01 1f 59 5b 58 f6 fb 98 69
f8 40 01 58 f6 fb 98 93 88 a1 60 7e e2 ec f4 9f
```

That’s the [entire renderer](box32/v32.bin), including its constants. The [loader](box32/boot0.s) clears AX before entry. Models, the virtual PC and stop-motion timing are separate. With Python 3 and QEMU installed, run `python3 box32/demo.py` to reproduce the pasture frame and check its VGA hash.

[Read the assembly](box32/v32.s) · [Run the demo](box32/README.md#render-your-first-frame) · [Make a model](box32/README.md#make-a-model)

## How much fits in a kilobyte?

BOX started with a bet. Could an agent with no knowledge of the renderer make a model, light it, and export a real mesh using a program that fits in 1 KiB? The first agent built a [579-box lighthouse island](examples/island.scene). Another built a [waving robot](examples/robot.scene). They inspired a [one-minute short film](film/README.md).

The trick is to give the renderer just one shape. Two corners define a box. A list of boxes can become a computer, a garden, or a character. The same geometry drives both the ray tracer and the STL exporter.

| Build | Input | Output |
| --- | --- | --- |
| [Still](src/box.s) | Text scene | 1024 × 1024 RGB image or STL |
| [Motion](src/motion.s) | Binary shot | 720 × 1280 RGB sequence or first-pose STL |

**Each Mac build is 1,024 bytes, including its executable header, with zero linked libraries.** Both include perspective, four samples per pixel, hard shadows and mesh export. Motion trades the text parser for a clock and animation curves. The byte count includes the complete executable. Models, assembly listings, audio and development tools are separate.

## Verify the 1 KiB build

```sh
git clone https://github.com/gitoffmylibrary/box-1k.git
cd box-1k
wc -c bin/box bin/box-motion
shasum -a 256 -c SHA256SUMS
```

Expect **1,024 bytes per file**, 2,048 total, and two successful checksum checks. To check the source yourself with Clang and Python 3.9+, run `python3 tools/rebuild.py`. It extracts each complete assembled section and compares it byte for byte with the corresponding executable. [See the byte budget and inspection steps.](docs/design.md)

## Render your first scene

On a compatible Mac, run directly from the checkout. BOX needs no package installation or external rendering libraries.

```sh
mkdir -p out
./bin/box < examples/camera.scene > out/camera.ppm
./bin/box stl < examples/camera.scene > out/camera.stl
sips -s format png out/camera.ppm --out out/camera.png
```

The last command converts the finished image for viewing. To build your own model, edit the numeric rows in [cube.scene](examples/cube.scene) using the [scene guide](docs/scenes.md). For an automated test, run `python3 tools/check.py`.

| Host | Can run BOX? |
| --- | --- |
| macOS on Apple Silicon | Yes, through Rosetta. Tested on this configuration. |
| macOS on Intel | Targets x86-64 with SSE4.1. Native hardware remains unverified. |
| Linux, Windows, iOS, Android | No native builds. Scene files and source are portable text. |

The two Mac binaries are unsigned and use macOS system calls directly. Use trusted input files. BOX Motion assumes well-formed data. [Agents can start here.](SKILL.md)

## Still gallery

Click a scene name to inspect the model. Each PNG preserves the pixels from BOX.

| [Pocket camera](examples/camera.scene) | [Desktop](examples/desktop.scene) |
| :---: | :---: |
| ![Orange camera with a stepped lens](docs/images/camera.png) | ![A smiling CRT and a cactus on a stack of books](docs/images/desktop.png) |
| 165 boxes | 132 boxes |
| **[Spring garden](examples/spring.scene)** | **[Lighthouse island](examples/island.scene)** |
| ![Cherry blossoms above a red bridge and waterfall](docs/images/spring.png) | ![Lighthouse, keeper's house and a boat](docs/images/island.png) |
| 388 boxes | 579 boxes |

## Limits of the 1 KiB builds

BOX draws axis-aligned boxes with flat colors. There is no general mesh importer or editor UI. Export produces twelve triangles per box, including hidden faces where parts touch. The renderer tests each ray against the scene, so dense scenes take longer.

For a closer look, follow [one ray through the assembly](docs/design.md) or [reproduce the lighthouse shot](film/README.md) with the included data.
