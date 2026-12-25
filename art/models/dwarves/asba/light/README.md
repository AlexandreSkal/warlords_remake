# Battering Ram, high detail and light models (T352)

Art steps 5 and 6. Files go to the Hub as `model/<part>` and `model/light`; nothing heavy is in
git. `bake.py`, `verify.py` of the Dwarf Infantry, shapes of the Ballista's `make_light.py` and
`calm` of the Daemon's `reduce.py` are reused.

| Part | High detail from | Triangles | Picture |
|---|---|---|---|
| Chassis (`body`) | solid | 2,244 | 2048 px |
| Log | solid | 376 | 2048 px |
| Sling, two copies | solid | 2 x 306 | 1024 px |
| Wheel, six copies | solid | 6 x 298 | 2048 px, shared |
| Head | Tripo HD | open: 980 left | 2048 px |

```
blender -b --factory-startup -P make_high.py -- <textures> <high dir> [part]    (textures: see build_parts.py)
blender -b --factory-startup -P make_light.py -- <high dir> <light dir> [part]
blender -b --factory-startup -P make_set.py -- <light dir> <light dir>/light-set.glb
blender -b -P ../../dwarf-infantry/light/verify.py -- <light dir> body log sling wheel head
blender -b -P ../../aaeg/light/show.py -- <model.glb> <out prefix> game ...     (front of the parts is its `right`)
```

- The solid that the approved views were rendered from is the high detail model, as for the
  Ballista: Tripo closes the open floor of a machine. Only the head goes to Tripo.
- Parts stay where they sit in the machine: 1 = a wheel diameter (0.68 m), front -Y, ground 0.
  Only the set is in metres with the front to +X.
- For step 7: hubs at y -1.79, -0.68, 1.51 and z 0.5; the right wheels are the left one turned
  half round, never mirrored. Log and head move together; the slings hang from the pole at
  z 2.57, y -1.07 and 0.98, and bend under the pole and at the lashing.
