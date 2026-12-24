# Dwarf Runner, light model (T166)

Art step 6, same method as the Dwarf Infantry (`../../dwarf-infantry/light/`),
whose `bake.py`, `prepare_body.py` and `verify.py` are reused. Files are in the
Hub as `model/light`; nothing heavy is in git. Axes: front +X, up +Z.

| Piece | Triangles | How |
|---|---|---|
| Body | 4,637 | Tripo Smart Low Poly P2, 2,000 quads asked, baked |
| Rope | 464 | `make_light_gear.py`: rings measured on the high model |
| Satchel | 376 | same; straps and buckles are thin boxes, belt loop open |
| **Total** | **5,477** | limit 6,000 |

```
blender -b -P ../../dwarf-infantry/light/prepare_body.py -- <body-light-p2.fbx> <raw dir>
blender -b -P fix_body.py -- <raw dir>/body-light.blend <out dir>
blender -b -P make_light_gear.py -- <satchel|rope> <high.glb> <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P ../../dwarf-infantry/light/verify.py -- <out dir> body satchel rope
```

- `fix_body.py` removes the blue paint on the neck and gives the shirt the
  middle blue of the approved concept, back and front alike.
- In the set the satchel (0.20 of the body height) and the rope (0.235) only
  hang near the belt line. Step 7 puts their loops round the belt, joins the
  pieces and makes one texture.
