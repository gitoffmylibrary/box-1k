# BOX repository

For setup, rendering, exporting and host checks, read [SKILL.md](SKILL.md). The two Mac executables are independent. Keep the 1,024-byte limit per complete file, including headers. The source of truth is the corresponding assembly in `src/`.

- Run `python3 tools/rebuild.py` to assemble into `build/` and compare with `bin/`. A mismatch leaves the rebuilt candidate for inspection. Keep assembly, binaries and SHA256SUMS in sync for intentional changes.
- Run `python3 tools/check.py` for size, header, scene, depth, STL and animation checks. Runtime tests require a compatible Mac.
- Film commands run inside `film/`. Preserve the reference ledger as the record of the original movie. If making another cut, use one engine hash across the whole cut.
- Keep generated frame buffers, meshes, audio and full movies out of Git. Prefer small editable examples with previews derived from actual BOX output.

## BOX 32

The separate VGA demo lives in [box32/](box32/README.md). Keep the complete renderer at 32 bytes and the boot sector separate. Run `python3 box32/check.py` with Clang and QEMU. Use `--static` if only Clang is present. Its checksums live in `box32/SHA256SUMS`. Do not mix VGA point files with the Mac scene formats.
