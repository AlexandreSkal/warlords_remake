# Griffon, high detail and light models (T504)

Art steps 5 and 6. Files are in the Hub as `model/body`, `model/wing` and `model/light`; nothing heavy is in git.
Metres, front +X, up +Z, left +Y, standing on 0. `reduce.py` of the Daemon, `bake.py` and `verify.py` of the Dwarf
Infantry and `show.py` of the Eagle are reused.

| Piece | High | Light |
|---|---|---|
| Body with tail | 885,900 | 3,820, 2048 px |
| Left wing; the right one is its mirror | 934,764 | 2 x 1,080, 2048 px |
| **Total light** | | **5,980**, limit 6,000 |

```
uv run --with numpy,pillow,scipy,scikit-image python3 shape_body.py <views/body/v001> <character/v001/sheet.png> <work> 3.4
uv run --with numpy,pillow,scipy,scikit-image python3 shape_wing.py <views/wing/v001> <work> 3
blender -b --factory-startup -P paint.py -- <work> body|wing <out>/<piece>-high.glb
blender -b --factory-startup -P make_light.py -- body|wing <out>/<piece>-high.glb <out>
blender -b --factory-startup -P make_set.py -- <out> <set.glb> [light|high]
blender -b --factory-startup -P ../../dwarf-infantry/light/verify.py -- <out> body wing
```

- Not from Tripo: its file server still answers 403 to downloads on this machine (2026-12-27, one old export tried).
  Nothing was generated, no credit spent. The shape is ours, from the approved drawings: outline from the left view,
  widths from front, back and the view from above of VA02; every point takes its colour from the drawings that see it.
- This way works for any animal with good four sides and a view from above; the numbers in `shape_body.py` are the Griffon's.
- `verify.py` counts the wing once; `make_set.py` prints the total with both.
- `Stretch` of `reduce.py` only knows -1 to 1: `make_light.py` halves the body while it reduces it.

Known: the drawings disagree a little (ankle bands 2 cm higher in the side view, hind paws wider in the front view),
so the bands are soft at the corners; soles and the inside of the legs have stretched colours.

For step 7: three closed pieces; the wings end inside the shoulders. Wing root at (0.19, 0.09, 1.06), raised 6 and
pitched 5 degrees (`make_set.py`). It needs a skeleton of its own: four legs, neck, jaw if the beak opens in the
attack (it is closed and one piece here), tail, wings in three parts as in `aaeg/rig/bird.py`.
