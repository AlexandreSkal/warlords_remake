# Eagle, high detail and light models (T345)

Art steps 5 and 6. Files are in the Hub as `model/body`, `model/wing` and
`model/light`; nothing heavy is in git. Pieces: front +X, up +Z. `reduce.py` of
the Daemon and `bake.py`, `verify.py` of the Dwarf Infantry are reused.

| Piece | Triangles | How |
|---|---|---|
| Body with legs | 3,400 | Tripo HD, `make_light_body.py`, 2048 px |
| Two wings | 2 x 1,176 | Tripo HD of the left one, `make_light_wing.py`, 2048 px; the right one is its mirror with the same picture |
| Tail | 224 | `make_light_tail.py`: outline and colours of the approved top view, 1024 px; no high model |
| **Total** | **5,976** | limit 6,000 |

```
blender -b -P art/concepts/dwarves/aaeg/views/solid.py -- <character/v001> <solid dir> none
blender -b <solid dir>/solid.blend -P piece_views.py -- <views/body/v001> <pieces dir>
blender -b -P make_light_body.py -- <body high.glb> <pieces dir> <out dir>
blender -b -P make_light_wing.py -- <wing high.glb> <pieces dir> <out dir>
blender -b -P make_light_tail.py -- <character/v001/sheet.png> <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P ../../dwarf-infantry/light/verify.py -- <out dir> body wing tail
blender -b -P show.py -- <model.glb> <out prefix> front top game ...
```

- Tripo got each piece in its own pictures: on the whole bird the wings and the
  tail are edge-on and the body is only 170 px wide.
- `colours.py` brings the colours of Tripo back to those pictures. Its ranges
  are wide on purpose: narrow ones darken the feather rims and wash them out.
- `verify.py` counts the wing once; `make_set.py` prints the total with both.
- Sizes and places in `make_set.py` come from `solid.py`. The wing root is
  bent 0.022 of the span into the shoulder.

For step 7:
- The bird needs its own skeleton: wings in three parts, tail, legs, neck.
- The wings are separate closed pieces that end inside the body; so is the tail.
- One edge of the wing has more than two faces (a feather gap).
- The face follows the accepted side views and is plainer than in VA02.
