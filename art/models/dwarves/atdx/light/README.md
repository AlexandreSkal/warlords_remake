# Titan (Dwarf), high detail and light model (T522)

Art steps 5 and 6. Files are in the Hub as `model/<piece>` and `model/light`; nothing heavy is in git.
`make_high.py` comes from the Ballista (`../../ballista/light/`), `bake.py` and `verify.py` from the Dwarf Infantry.

| Piece | High | Light | In the group | From |
|---|---|---|---|---|
| King (`body`) | 997,724 | 1,200 | 1 | Tripo HD v3.5 |
| Bearer | 978,616 | 830 | 4 | Tripo HD v3.5 |
| Helmet | 499,298 | 240 | 1 | Tripo HD v3.1 |
| Throne | 126,924 | 397 | 1 | solid of the approved views |
| Standard | 43,616 | 266 | 1 | solid |
| Pole | 8,544 | 92 | 2 | solid |
| Hammer | 14,124 | 58 | 1 | solid |
| Shield | 24,120 | 82 | 4 | solid |
| **Total** | | **5,993** | | limit 6,000 |

```
npx @gltf-transform/cli copy <tripo raw>.glb <high dir>/<piece>-high.glb                    (body, bearer, helmet)
blender -b --factory-startup -P ../../ballista/light/make_high.py -- <textures> <high dir> throne,standard,pole,hammer,shield 2048 art/concepts/dwarves/atdx/views/build_parts.py
blender -b --factory-startup -P make_light_body.py -- <body|bearer> <high dir>/<piece>-high.glb <light dir>
blender -b --factory-startup -P make_light.py -- <high dir> <light dir> [part,part] [plan]
blender -b --factory-startup -P make_set.py -- <light dir> <light dir>/light-set.glb
blender -b -P ../../dwarf-infantry/light/verify.py -- <light dir> body bearer helmet throne standard pole hammer shield
```

`verify.py` counts each piece once (3,165); the total of the group is the one `make_set.py` prints.

- Tripo's file server lets `curl` download again; from T347 to T505 it gave 403. Three runs, one take each,
  about 120 credits by the reference table (45 + 45 + 30).
- Wood and iron were not sent to Tripo: the solid is exact and its sides match.
- Axes: king, bearer and helmet front +X, widest side 1. The others front -Y, in metres, where they stand in the group.
  `light-set.glb` is in metres, front +X.
- The pose in `make_set.py` is only for looking. For step 7: heights king 1.90, bearer 1.83, helmet 0.80 m across; the
  approved bearer carries on his right shoulder with rings and shield on the left arm, the men on the other side are
  him mirrored; bearers at x 0.67 and -0.93, 0.915 from the middle; the king's hips 0.14 behind the middle.
- Size is still open (T518): all this is at 5.6 m. For bearers of 1.40 m scale everything by 0.765 (4.3 m high).
- For step 7: 7 triangles to spare. Faces that can go: the king's back and seat, his crown under the helmet, the wood
  under him. The helmet is open below. Fists are still open. The mantle domes must follow the upper arms.
- For step 7: at most 35 bones for five men. The four bearers walk in step, so men can share leg bones only when the
  bones sit where both turn; plan this before rigging.
- Known: the king's sash hangs in two ends at his left hip; the end of the bearer's braid is a flat flap; horns, mantle
  and hands are angular up close; the strap behind the shield is only painted.
