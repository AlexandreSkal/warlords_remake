# Dwarf Lord, light model (T210)

Art step 6, made from the high detail models (`model/body`, `helmet`, `poleaxe`
v001). Files are in the Hub as `model/light`; nothing heavy is in git. Axes:
front +X, up +Z. `bake.py` and `verify.py` of the Dwarf Infantry
(`../../dwarf-infantry/light/`) are reused.

| Piece | Triangles | How |
|---|---|---|
| Body | 5,000 | `make_light_body.py`: high model closed with voxels and reduced, baked at 2048 px |
| Helm | 604 | `make_light_gear.py`: open dome, cheek plates, nose guard, crest and mane in one tube with five locks |
| Poleaxe | 312 | same: eight-sided haft, socket, two blades |
| **Total** | **5,916** | limit 6,000 |

```
blender -b -P make_light_body.py -- <body high.glb> <out dir> [triangles]
blender -b -P make_light_gear.py -- <helmet|poleaxe> <high.glb> <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P ../../dwarf-infantry/light/verify.py -- <out dir> body helmet poleaxe
```

- Tripo left blue stains on the mail skirt: the approved `views/body` are
  projected there before the bake. Iron is less blue, the skin is not wet, the
  horsehair has the approved blue.
- For step 7, sizes over the body height in `make_set.py`: helm 0.378, poleaxe
  1.06. It also presses head and beard inside the helm and lays the mane on the
  back plate. The hidden hair can be cut away there, which frees triangles.
- The mane lies on the back: weight it to the upper spine at its lower end, or
  it will cut the back plate when the head turns. Shoulder plates follow the
  upper arms.
