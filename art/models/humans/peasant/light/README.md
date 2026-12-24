# Human Peasant, light model (T297)

Art step 6, made from the high detail models (`model/body` and `model/hammer`
v001). Files are in the Hub as `model/light`; nothing heavy is in git. Axes:
front +X, up +Z. `bake.py` and `verify.py` of the Dwarf Infantry
(`../../../dwarves/dwarf-infantry/light/`) are reused.

| Piece | Triangles | How |
|---|---|---|
| Body | 5,700 | `make_light_body.py`: high model closed with voxels and reduced, baked at 2048 px |
| Pick hammer | 296 | `make_light_hammer.py`: eight-sided handle, head in eleven sections, baked at 1024 px |
| **Total** | **5,996** | limit 6,000 |

```
blender -b -P make_light_body.py -- <body high.glb> <out dir> [triangles]
blender -b -P make_light_hammer.py -- <hammer high.glb> <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P ../../../dwarves/dwarf-infantry/light/verify.py -- <out dir> body hammer
```

- The blue is pulled to `views/body` v001; Tripo made it brighter.
- `smart_project` folds some faces onto others, which painted a blue notch on the
  hem of the jerkin; `folded()` finds them and gives them their own place.
- For step 7: hammer 0.26 of the body height long (about 44 cm for 1.70 m, read
  from `concept/option-a`), handle 0.11 of its length across; close the hand
  round it. The total has 4 triangles to spare: faces hidden in the fist or
  under the skirt can go when joining.
- The sleeves are open tubes and the skirt hangs free: sleeves follow the upper
  arm, the skirt hips and thighs; look at armpits and hem in the walk. The knife
  follows the hips.
