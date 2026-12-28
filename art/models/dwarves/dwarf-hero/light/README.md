# Dwarf Hero, light model (T579)

Art step 6, made from the high detail models (`model/body`, `standard`, `hammer`, `headband`, each v001). Files are in
the Hub as `model/light`; nothing heavy is in git. `bake.py` and `verify.py` of the Dwarf Infantry are reused.

| Piece | Triangles | How |
|---|---|---|
| Body | 5,150 | `make_light_body.py`: high model closed with voxels and reduced, baked at 2048 px |
| Standard | 492 | `make_light_gear.py`: planned faces, the cloth from the functions of the approved views, 1024 px |
| Hammer | 150 | same |
| Head band | 188 | same |
| **Total** | **5,980** | limit 6,000 |

```
blender -b --factory-startup -P make_light_body.py -- <body high.glb> <out dir> [triangles] [mesh]
blender -b --factory-startup -P make_light_gear.py -- <high dir> <out dir> [piece,piece] [plan]
blender -b --factory-startup -P ../high/make_set.py -- <out dir> <set.glb> [head] light
blender -b --factory-startup -P ../../dwarf-infantry/light/verify.py -- <out dir> body standard hammer headband
```

- Put right from the high model: the edge down the middle of the golden plate is rounded off, the steel is darker, the sash has
  the blue of the banner, the two dark spots on the brow are painted out.
- The standard is baked with its parts moved apart and rays from 4.5 cm outside. With 1 cm they began inside the folds, met the
  wrong side of the cloth and left dark patches.
- Known fault: a speck of mail, about 5 mm, on the edge of the back plate behind his left arm. Not seen at game size.
- For step 7: he is 1.50 m, the standard 2.30 m (left hand), the hammer 1.10 m (right hand). The head band needs `FIT` of
  `../high/make_set.py` (1.13 deeper, 1.03 wider). The golden fins and shoulder plates lie over the arms: they follow the
  chest, look at them with the arms raised. Only 20 triangles are free: joining must not add any beyond that.
