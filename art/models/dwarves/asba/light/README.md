# Battering Ram, high detail and light model (T404)

Art steps 5 and 6. Files are in the Hub as `model/<part>` and `model/light`; nothing heavy is in git.
`make_high.py` and the shapes come from the Ballista (`../../ballista/light/`), `bake.py` and `verify.py`
from the Dwarf Infantry, `reduce.py` from the Daemon.

| Part | Triangles | Picture |
|---|---|---|
| Frame (`body`) | 2,092 | 2048 px |
| Head | 1,189 | 2048 px |
| Log | 398 | 2048 px |
| Sling, two copies | 2 x 330 | 1024 px, shared |
| Wheel, six copies | 6 x 274 | 2048 px, shared |
| **Total** | **5,983** | limit 6,000 |

```
blender -b --factory-startup -P ../../ballista/light/make_high.py -- <textures> <high dir> body,log,sling,wheel 2048 art/concepts/dwarves/asba/build_parts.py
blender -b --factory-startup -P make_head.py -- <views/head/v001> <high dir>/head-high.glb .0035
blender -b --factory-startup -P make_light.py -- <high dir> <light dir> [part]       (one process per part)
blender -b --factory-startup -P make_light_head.py -- <high dir>/head-high.glb <light dir>
blender -b --factory-startup -P make_set.py -- <light dir> <light dir>/light-set.glb
blender -b -P ../../dwarf-infantry/light/verify.py -- <light dir> body head log sling wheel
```

`verify.py` adds each part once; the total with all copies is the one `make_set.py` prints.

- Frame, log, sling and wheel: the high model is the Blender solid that the approved views were rendered from.
- Head: Tripo made one from the four drawings (Tripo v3.5; task 01a2aeb7-dff3-75a3-91bb-6b92b62359aa, model
  01a2aeb9-20c0-7279-8e8b-f9b07b294db8), but its file server answers 403 (Cloudflare) to the download, also with
  the one HTTP/2 retry its guide allows. Nobody has looked at that model. Do not generate it again: to use it,
  the owner downloads it in Tripo Studio. `make_head.py` makes ours: the left drawing is the relief, the
  front one gives the widths, horns and collar are round shapes, and the drawings colour it. Both sides are equal.
- Parts stay where they sit in the machine: 1 = a wheel diameter (0.68 m), front -Y, ground 0.
  Only `light-set.glb` is in metres with the front to +X.
- For step 7: hubs at y -1.79, -0.68 and 1.51, z 0.5; right wheels are the left one turned half round, never
  mirrored. Slings at y -1.07 and 0.98; ridge pole (the pivot) at z 2.57, log axis at z 1.42. Log and head
  swing together and stay level when both slings turn by the same angle. Before a far swing back, check
  the beard against the front beam.
- The blue halves of the shields are inside out in the solid; `calm()` flattens their relief, or the blue bakes pale.
- Only 17 triangles to spare. Studs and planks of the wheels are only painted; faces under the frame can go when joining.
