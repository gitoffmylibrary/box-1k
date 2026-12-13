# Write a BOX scene

The first line sets the camera. Every following line adds one opaque box. This is the complete [cube and plinth](../examples/cube.scene) example.

```text
150 100 200 -150 -100 -200 72 0 -54 20 -84 27
-40 -40 -40 40 40 40 206 122 55
-70 -50 -70 70 -40 70 255 255 255
```

## Camera

| XYZ triple | Sample | What it means |
| --- | --- | --- |
| Eye | 150 100 200 | Camera location |
| Forward | −150 −100 −200 | Direction to the center of the view |
| Right | 72 0 −54 | From the center to the right edge |
| Down | 20 −84 27 | From the center to the lower edge |

Each ray starts at the eye and follows **forward + u × right + v × down**. Both u and v range from −1 to 1. Set forward to target minus eye. For an undistorted view choose mutually perpendicular vectors with equal-length right and down. Increasing the lengths of right and down together widens the view.

Try replacing the first row with `0 0 300 0 0 -300 110 0 0 0 -110 0` for a front view. For the opposite three-quarter view, use `-150 100 200 150 -100 -200 72 0 54 -20 -84 27`. Neither changes the mesh.

## Geometry

```text
xmin ymin zmin xmax ymax zmax R G B
```

- Separate signed ASCII integers with spaces and end each row with a newline. Use an ASCII minus sign. Comments, decimal points and labels are unsupported.
- Keep each minimum below the corresponding maximum. Use RGB values of 0 through 255. To move the orange cube up ten units, change its Y values from −40 and 40 to −30 and 50.
- Use modest coordinates. The engine evaluates rays with single-precision floats. Keep the eye outside all solids. In an exact depth tie the first box wins.
- Include the camera and at least one box. Keep the complete input under 65,536 bytes. The parser checks triple counts and some syntax, but assumes sensible ranges.

## Outputs

The default output is a binary P6 PPM. Any extra command-line argument switches to binary STL. Use `stl` for clarity. STL stores coordinates, outward-facing triangles and unit normals. It has no camera or material information. Each box is an independent shell. If you need a single printable surface, union touching parts in a mesh editor first.

Both modes use stdin and stdout. Redirect regular files because the executable reads once and writes once per image or mesh. Check exit codes and file sizes. Failure can be silent. A rejected scene can return 1 and a failed write can return 255.

| Example | Boxes | Triangles | STL bytes |
| --- | ---: | ---: | ---: |
| [Cube and plinth](../examples/cube.scene) | 2 | 24 | 1,284 |
| [Robot](../examples/robot.scene) | 42 | 504 | 25,284 |
| [Desktop](../examples/desktop.scene) | 132 | 1,584 | 79,284 |
| [Camera](../examples/camera.scene) | 165 | 1,980 | 99,084 |
| [Spring](../examples/spring.scene) | 388 | 4,656 | 232,884 |
| [Island](../examples/island.scene) | 579 | 6,948 | 347,484 |
