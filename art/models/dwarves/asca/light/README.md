# Catapult, high detail and light model (T501)

Art steps 5 and 6. Files are in the Hub as `model/<part>` and `model/light`; nothing heavy is in git.
`make_high.py` comes from the Ballista (`../../ballista/light/`), `bake.py` and `verify.py` from the Dwarf Infantry.

| Part | High | Light | Picture |
|---|---|---|---|
| Chassis (`body`) | 1,177,192 | 1,454 | 2048 px |
| Throwing arm (`arm`) | 126,648 | 481 | 1024 px |
| Counterweight (`weight`) | 880,616 | 811 | 2048 px |
| Sling | 28,816 | 526 | 1024 px |
| Ball | 7,052 | 144 | 1024 px |
| Winch | 13,204 | 532 | 1024 px |
| Wheel, four copies | 12,104 each | 4 x 502 | 2048 px, shared |
| **Total** | | **5,956** | limit 6,000 |

```
blender -b --factory-startup -P ../../ballista/light/make_high.py -- <textures> <high dir> body,arm,weight,sling,ball,winch,wheel 2048 art/concepts/dwarves/asca/build_machine.py
blender -b --factory-startup -P make_light.py -- <high dir> <light dir> [part] [plan]      (one process per part; under a minute together)
blender -b --factory-startup -P make_set.py -- <light dir> <light dir>/light-set.glb
blender -b -P ../../dwarf-infantry/light/verify.py -- <light dir> body arm weight sling ball winch wheel
```

`verify.py` adds each part once; the total with all wheels is the one `make_set.py` prints.

- The high model is the Blender solid that the approved views were rendered from. Tripo was not used: its file
  server still answered 403 to an old export on 2026-12-26, and the solid is exact. No credit was spent.
- Parts stay where they sit in the machine: 1 = a wheel diameter (0.70 m), front -Y, ground 0.
  Only `light-set.glb` is in metres with the front to +X.
- For step 7, places in wheel diameters (y, z): arm turns on the main axle at (-0.50, 2.95); the counterweight hangs
  from the cross pin of the arm at (-1.38, 3.272); the sling from the ring at (2.74, 2.53); ball centre (2.795, 1.014);
  winch axle (0.68, 1.07); wheel hubs at y -1.38 and 1.38, z 0.50. Right wheels are the left one turned half round, never mirrored.
- The hangers of the counterweight close round the pin of the arm: turn the weight on the pin, not on the peg.
- Only 44 triangles to spare. Flat rivets are painted; those of the caps, wheels, arm and stone frame are shape.
  Faces that one part hides from another are still there and can go when joining, if the wreck does not show them.
