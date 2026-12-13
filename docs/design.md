# Inside 1,024 bytes

Open [Still](../src/box.s) and look for `indices`. Those 36 bytes serve two purposes. macOS reads them as part of the starting CPU state. Later the mesh exporter reads them as the corners of twelve triangles. That reuse frees room for shadows and four samples per pixel.

## Count the bytes

Both files start at offset zero and end at offset 0x400. These counts come from the distances between labels in the assembled objects. The middle three rows begin at `start`, `box` and `render`. The last begins at `write`.

| Region | Still | Motion |
| --- | ---: | ---: |
| Mach-O header, load commands and embedded data | 360 | 360 |
| Input, scene preparation and mode selection | 173 | 165 |
| Binary STL triangle loop | 89 | 93 |
| Camera rays, intersections, shadows and RGB packing | 374 | 358 |
| Output, frame advance where applicable and exit | 28 | 48 |
| **Entire file in bytes** | **1,024** | **1,024** |

The first 360 bytes contain a 32-byte Mach-O header, two 72-byte segment commands and a 184-byte initial thread command. The first segment guards low addresses. The second maps the executable. Inside the thread command, the kernel gets an entry address and the program gets space for constants, triangle indices and the PPM header.

The binary uses the macOS kernel directly for read, write and exit. It has no dynamic library or external renderer. The file size measures disk space. Still reserves 5 MiB on the stack and Motion reserves 6 MiB for work buffers. Both need a compatible OS and CPU.

## Follow a ray

1. **Aim.** At [sample](../src/box.s#L207), the eye, forward, right and down vectors turn a subpixel location into a ray. The renderer visits each combination of quarter and three-quarter offsets along X and Y.
2. **Find the first surface.** At [scan](../src/box.s#L233), SIMD instructions compute where the ray crosses three pairs of parallel planes. It enters a box at the latest of the three near crossings and exits at the earliest far crossing. If entry comes after exit, the ray missed. Keep the closest positive entry across all boxes.
3. **Light the face.** The axis that produced the winning distance selects a brightness weight. Move the ray origin to 0.999999 times the hit distance to avoid hitting the same surface. Reuse the intersection loop toward the light. A blocker [darkens the sample](../src/box.s#L290).
4. **Write RGB.** At [done](../src/box.s#L298), add four weighted samples and pack the result into three bytes. The finished buffer already has its P6 header.

The mesh path skips ray tracing. The [index table](../src/box.s#L39) uses three bits per corner to choose lower or upper bounds along X, Y and Z. Other bits identify the face normal and mark triangle and box boundaries. [The exporter](../src/box.s#L147) emits two triangles per face, even when another box hides it.

## What changes in Motion?

[Motion](../src/motion.s#L70) replaces integer parsing with an in-engine frame loop. Each vector has a base value plus optional sine terms. The same code moves the eye, shifts a box, changes its color or sweeps the light. Two waves a quarter cycle apart make a camera orbit. Boxes stay axis-aligned. See the [shot format](../film/README.md#shot-format) for the exact calculation.

## Rebuild from the listing

Use Python 3.9+ and Clang with an x86-64 assembler. On the tested Mac the Apple command line tools supply Clang. From the repository root run

```sh
python3 tools/rebuild.py
wc -c build/box build/box-motion
cmp build/box bin/box
cmp build/box-motion bin/box-motion
nm -n build/box.o
nm -n build/box-motion.o
file bin/box bin/box-motion
otool -l bin/box
otool -l bin/box-motion
python3 tools/check.py
```

[The build script](../tools/rebuild.py) asks Clang for an x86-64 ELF object as a temporary container. The assembly defines the Mac header itself. The script rejects unresolved relocations and extracts the **entire** `.text` section using its recorded length. It compares the length and every byte against the checked-in file. It never cuts the output down to fit. The Linux target in the assembler command applies only to the intermediate object.

The two `cmp` commands should produce no output. In each `nm` listing look for `start` at 0x168 and `finish` at 0x400. In `otool` look for two LC_SEGMENT_64 commands and one LC_UNIXTHREAD. There is no library loader command.

[Back to BOX](../README.md) · [Make a model](scenes.md)
