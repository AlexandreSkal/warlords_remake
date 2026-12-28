# Dwarf Hero, high detail (T575)

Art step 5. Files are in the Hub as `model/<piece>` v001; nothing heavy is in git.

| Piece | Triangles | From |
|---|---|---|
| Body | 996,776 | Tripo HD v3.5, multiview, task `01a2ba06-2462-72d5-86c1-1a55be4a11f4`, one take, 45 credits by the reference table |
| Standard | 176,000 | Blender solid of the approved views |
| Hammer | 6,528 | solid |
| Head band | 9,796 | solid |

```
npx @gltf-transform/cli copy <tripo raw>.glb <high dir>/body-high.glb
blender -b --factory-startup -P ../../ballista/light/make_high.py -- <textures> <high dir> standard,hammer,headband 2048 art/concepts/dwarves/dwarf-hero/views/build_parts.py
blender -b --factory-startup -P make_set.py -- <high dir> <set.glb> [head]
blender -b --factory-startup -P show.py -- <glb> <out prefix> <+X or -Y> [name:side:up:zoom ...]
```

- Axes: body front +X, widest side 1; the others front -Y, in metres. `make_set.py` brings all to metres, front +X, him 1.50 m high.
- The head came out deeper than drawn (0.217 m at the brow): the band must be 1.13 deeper and 1.03 wider, `FIT` in `make_set.py`.
- For the light model: a faint edge runs down the middle of the golden plate, front and back. It is in the mesh, not in the
  normal picture: smooth it. The steel is nearly white, make it as dark as the hammer; the sash to the blue of the banner (#2F5FA8).
  The two dark spots on his brow lie just above the band.
