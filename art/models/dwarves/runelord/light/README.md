# RuneLord, light model (T211)

Art step 6, made from the high detail models (`model/body` and `model/staff`
v001). Files are in the Hub as `model/light`; nothing heavy is in git. Axes:
front +X, up +Z. `bake.py` and `verify.py` of the Dwarf Infantry
(`../../dwarf-infantry/light/`) are reused.

| Piece | Triangles | How |
|---|---|---|
| Body | 5,550 | `make_light_body.py`: high model closed with voxels and reduced, baked at 2048 px |
| Staff | 324 | `make_light_staff.py`: eight-sided shaft, cut block, one outline per wing, baked at 1024 px |
| **Total** | **5,874** | limit 6,000 |

```
blender -b -P make_light_body.py -- <body high.glb> <out dir> [triangles]
blender -b -P make_light_staff.py -- <staff high.glb> <out dir>
blender -b -P make_set.py -- <out dir>/body-light.glb <out dir>/staff-light.glb <set.glb>
blender -b -P ../../dwarf-infantry/light/verify.py -- <out dir> body staff
```

- Colours are pulled to `views/body` v001: sash less blue, mail lighter and
  warmer. The dark irises, lost in the reduction, are painted back.
- The slope of the normal picture is limited: where thumb and finger nearly touch,
  the ray met the wrong surface and left grey patches.
- For step 7: staff 1.23 of the body height, grip at its middle wrap. The shaft is
  0.057 of the body height across: slim it there if the hand cannot close. The
  sash ends, the hem and the three braids hang free: give the ends the weights of
  the hips and thighs and look at them in the walk. The tablet lies over the
  middle braid; braids and tablet follow the chest.
