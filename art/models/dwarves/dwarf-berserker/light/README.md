# Dwarf Berserker, light model (T227)

Art step 6, made from the high detail models (`model/body`, `helmet`, `blade`
v001). Files are in the Hub as `model/light`; nothing heavy is in git. Axes:
front +X, up +Z. `bake.py` and `verify.py` of the Dwarf Infantry
(`../../dwarf-infantry/light/`) are reused.

| Piece | Triangles | How |
|---|---|---|
| Body | 5,040 | `make_light_body.py`: high model closed with voxels and reduced, baked at 2048 px |
| Helmet | 410 | `make_light_gear.py`: closed dome with rim, three spikes; the eye slit is only in the picture |
| Blade, twice | 244 each | same: open guard, solid blade, three spikes, baked at 1024 px; the right one is mirrored |
| **Total** | **5,938** | limit 6,000 |

```
blender -b -P make_light_body.py -- <body high.glb> <out dir> [triangles]
blender -b -P make_light_gear.py -- <helmet|blade> <high.glb> <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P ../../dwarf-infantry/light/verify.py -- <out dir> body helmet blade blade
```

- **No head**: the closed helmet always hides it, so `make_light_body.py` presses
  it flat into a lid at the neck. `model/body` v001 keeps the head.
- Colours pulled to the approved views: Tripo made iron and cloth bluer.
- For step 7, sizes over the body height with the head in `make_set.py`: helmet
  0.258 long, rim at 0.838; blade 0.40 long, from 0.272 along the arm.
- The blade is 1.45 times thicker front to back than in its views, or the forearm
  does not fit; its outline is unchanged. The bracer is pressed into the hollow
  in the set only: do the same when joining.
- Weights: blade to the forearm bone, shoulder plates to the upper arm, helmet to
  the head. Front and back cloth hang free: hips and thighs, look at them in the
  walk. The slit low in the front cloth is a real hole, as in the high model.
