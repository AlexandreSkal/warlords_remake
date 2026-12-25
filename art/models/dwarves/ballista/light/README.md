# Dwarf Ballista, high detail and light model (T311)

Art steps 5 and 6. Files are in the Hub as `model/<part>` and `model/light`; nothing heavy is
in git. `bake.py` and `verify.py` of the Dwarf Infantry (`../../dwarf-infantry/light/`) are reused.

| Part | Triangles | Picture |
|---|---|---|
| Carriage (`body`) | 1,303 | 2048 px |
| Stock | 436 | 1024 px |
| Bow with string | 720 | 1024 px |
| Winch | 336 | 1024 px |
| Wheel, four copies | 4 x 744 | 2048 px, shared |
| Bolt | 132 | 1024 px |
| **Total** | **5,903** | limit 6,000 |

```
blender -b --factory-startup -P make_high.py -- <textures> <high dir> [part]    (textures: see build_front.py)
blender -b --factory-startup -P make_light.py -- <high dir> <light dir> [part]  (one process per part: 20 s together)
blender -b --factory-startup -P make_set.py -- <light dir> <light dir>/light-set.glb
blender -b -P ../../dwarf-infantry/light/verify.py -- <light dir> body stock bow winch wheel bolt
```

`verify.py` adds each part once; the total with four wheels is the one `make_set.py` prints.

- The high detail model is the Blender solid that the approved views were rendered from.
  Tripo was tried on the carriage (task 01a2aaf7-4e1f-7827-89ef-bbf12a4f4432): the sides came
  out well, but it closed the open floor and added two posts, because four side views cannot
  show the inside of a machine. The other parts were not sent.
- Parts stay where they sit in the machine: 1 = a wheel diameter (0.75 m), front -Y, ground 0.
  Only `light-set.glb` is in metres with the front to +X.
- For step 7: hubs at y -1.12 and 1.13, z 0.5; the right wheels are the left one turned half
  round, never mirrored. The winch turns about y 1.42, z 1.16. The string goes from the bow
  tips to the lock in one piece with rings at the hook, so one bone there can pull it. The
  crank handles stand up at rest. A machine has no shared skeleton: its bones are still to be decided.
- 97 triangles to spare. Faces hidden inside their own part are already gone; under the
  carriage (cross beams, axle beams) more can go when joining.
