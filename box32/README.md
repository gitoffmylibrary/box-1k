# BOX 32

**A perspective point renderer in 32 bytes of 16-bit x86.** It sets VGA mode 13h, divides two coordinates by depth, writes a palette index for each point and halts. That is enough to photograph a stop-motion film.

<p align="center">
  <img src="images/beam.gif" width="512" alt="A flying saucer lifts a spotted calf out of a valley at sunset">
</p>

<p align="center"><em>Cattle Drive</em> · Five seconds of original BOX 32 captures</p>

[Assembly](v32.s) · [32-byte binary](v32.bin) · [Loader](boot0.s) · [Editable scenes](scenes.py) · [Checksums](SHA256SUMS)

## Every byte

```text
b0 13 cd 10 fa bc 1e 01 1f 59 5b 58 f6 fb 98 69
f8 40 01 58 f6 fb 98 93 88 a1 60 7e e2 ec f4 9f
```

The renderer needs no linked libraries. It expects a real-mode x86 PC with BIOS video services, a VGA framebuffer and a prepared stack segment. **The 32 bytes count the renderer alone.** The separate 512-byte [boot sector](boot.bin) loads it and the model. Python prepares data and captures a virtual PC. QEMU provides the PC. Neither tool supplies the projected image.

Use the disposable virtual machine below. The binary takes over the stack, disables interrupts and halts the guest. It has no input checks. Keep it off physical disks.

## Render your first frame

From the repository root, use Python 3.9+ and QEMU with `qemu-system-i386` on PATH. The Python tools use only the standard library. Tested on Apple silicon running macOS with QEMU 11.1.4 and software emulation. Linux hosts with the same tools should work but haven't been tested here.

If you need QEMU, use `brew install qemu` on macOS with Homebrew or `sudo apt install qemu-system-x86` on Debian or Ubuntu. Then run the demo from the repository root.

```sh
python3 box32/demo.py
```

Open [the expected picture](images/pasture.png) and compare it with `out/box32/pasture.ppm`. The PNG shows the film crop. The PPM contains the full QEMU screen, normally doubled to 640 × 400. The runner also saves the unscaled 320 × 200 palette indices in `pasture.vga` and the packed model in `pasture.points`. It checks the CPU halt state and compares the VGA SHA-256 with the original film capture. If the guest boots slowly, add `--wait 5`.

| [Arrival](images/arrival.png) | [Pasture](images/pasture.png) | [Getaway](images/getaway.png) |
| :---: | :---: | :---: |
| ![Alien pilot](images/arrival.png) | ![Tractor beam](images/pasture.png) | ![Calf at the controls](images/getaway.png) |
| A05 · 7,883 points | C12 · 9,930 points | H06 · 9,161 points |

```sh
python3 box32/demo.py --scene arrival
python3 box32/demo.py --scene getaway
python3 box32/demo.py --model out/box32/pasture.points --out out/replay
```

Each invocation boots a temporary disk image with networking disabled. Each picture takes one execution. The 24-second short used 111 distinct poses. We set poses and hold times outside the binary. The guest has no animation clock, lighting, mesh export or depth buffer. For those features, use [BOX Motion](../film/README.md).

## Make a model

The model begins directly after the renderer. A little-endian unsigned 16-bit point count precedes the records. The included loader reads 127 sectors, leaving room for 1 to 10,831 points after the code and count.

| Record offset | Type | Meaning |
| --- | --- | --- |
| 0 | unsigned byte | Z, from 1 to 127 |
| 1 | unsigned byte | VGA palette index |
| 2 | signed 16-bit little-endian | Y, positive down |
| 4 | signed 16-bit little-endian | X, positive right |

The pixel is `(160 + trunc(X/Z), 100 + trunc(Y/Z))`. The signed divisions truncate toward zero. X/Z must truncate to −128 through 127 and Y/Z to −100 through 99. The runner rejects out-of-range records. Later points overwrite earlier ones, so put distant points first.

For a small editable example, run this from the root. The two squares have the same world-space size. The farther one appears smaller.

```sh
mkdir -p out
python3 - <<'PY'
from pathlib import Path
import struct

points = []
for z, color, center in [(80, 11, -2400), (40, 14, 1200)]:
    for y in range(-960, 961, 40):
        for x in range(-960, 961, 40):
            points.append(struct.pack("<BBhh", z, color, y, x + center))
Path("out/squares.points").write_bytes(struct.pack("<H", len(points)) + b"".join(points))
PY
python3 box32/demo.py --model out/squares.points
```

For a character, see the three recipes in `model()` at the end of [scenes.py](scenes.py). That helper samples surfaces, multiplies lateral coordinates by 96 and sorts by decreasing Z. A changed scene will naturally have a different reference hash. Use `--model` with your own packed file for custom renders.

## Where the last byte went

1. The loader places the code at `1000:0100` with SS equal to CS. The renderer sets SP to its last two bytes. Each `POP` reads a word and advances the input cursor.
2. The last instruction, `HLT` (F4), also supplies the low byte of the video segment. The final 9F completes the word 9FF4h. The store uses a larger displacement so that `9FF4:7E60` addresses the same center pixel as `A000:7DA0`.
3. The first instruction sets only AL. **AH must already be zero.** The loader explicitly clears AX. This saves one renderer byte relative to the 33-byte variant while moving work into the loader. We make no claim that 32 bytes is the theoretical minimum.

## Verify

```sh
wc -c box32/v32.bin
(cd box32 && shasum -a 256 -c SHA256SUMS)
python3 box32/check.py --static
python3 box32/check.py
```

Both checks use Clang targeting i386 ELF to compare the assembled code and boot sector with the shipped files. The full check also boots four guests to test signed division, boundary coordinates, overwrite order and all three original VGA hashes. The model, loader, test code, audio and movie editing tools are outside the renderer budget.
