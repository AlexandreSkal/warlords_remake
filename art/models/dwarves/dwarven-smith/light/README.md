# Dwarven Smith, light model (T206)

Art step 6, same method as the Dwarf Infantry (`../../dwarf-infantry/light/`),
whose `bake.py`, `prepare_body.py` and `verify.py` are reused. Files are in the
Hub as `model/light`; nothing heavy is in git. Axes: front +X, up +Z.

| Piece | Triangles | How |
|---|---|---|
| Body | 4,648 | Tripo Smart Low Poly P2, 2,000 quads asked, baked; `fix_body.py` |
| Cap | 530 | `make_light_gear.py`: rings measured on the high model, open inside |
| Tongs | 308 | same: two bars, ring, rivet plates |
| Hammer, two of them | 2 x 174 | same: eight-sided haft, box with cut edges |
| **Total** | **5,834** | limit 6,000 |

```
blender -b -P ../../dwarf-infantry/light/prepare_body.py -- <body-light-p2.fbx> <raw dir>
blender -b -P fix_body.py -- <raw dir>/body-light.blend <high body.glb> <out dir>
blender -b -P make_light_gear.py -- <cap|hammer|tongs> <high.glb> <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P ../../dwarf-infantry/light/verify.py -- <out dir> body cap hammer hammer tongs
```

- `fix_body.py` closes the holes Tripo left (192 open edges, 6 left, none in
  sight) and gives the shirt the blue of the approved concept, back and front.
- For step 7, sizes in `make_set.py`: cap 0.176 (height x 0.88, 7 degrees back),
  hammer and tongs 0.27 of the body height. Both hands use the same hammer. The hair
  under the cap can be cut away there, which frees triangles.
