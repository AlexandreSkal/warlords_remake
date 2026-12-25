# Daemon, light model (T302)

Art step 6, made from the high detail models (`model/body` and `model/wing`
v001). Files are in the Hub as `model/light`; nothing heavy is in git. Axes:
front +X, up +Z. `bake.py` and `verify.py` of the Dwarf Infantry
(`../../../dwarves/dwarf-infantry/light/`) are reused; `reduce.py` holds what
body and wing share.

| Piece | Triangles | How |
|---|---|---|
| Body | 4,200 | `make_light_body.py`: high model closed with voxels and reduced, baked at 2048 px |
| Two wings | 2 x 780 | `make_light_wing.py`: the left one, reduced the same way, baked at 2048 px; the right one is its mirror with the same picture |
| Whip | 236 | `make_light_whip.py`: six sides, twenty rings, colour from `views/whip` v001, 1024 px |
| **Total** | **5,996** | limit 6,000 |

```
blender -b -P make_light_body.py -- <body high.glb> <out dir> [triangles]
blender -b -P make_light_wing.py -- <wing high.glb> <out dir> [triangles]
blender -b -P make_light_whip.py -- <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P ../../../dwarves/dwarf-infantry/light/verify.py -- <out dir> body wing whip
```

`verify.py` counts the wing once; `make_set.py` prints the total with both.

- The Tripo whip is twice too thick and has holes, so the light one is not made
  from it.
- The red of the wings follows the body; the blues are pulled to the views.
- For step 7: sizes and places are at the top of `make_set.py`: wing 1.04 of the
  body height, from `with-wings.png` of `concept/body` v001. The whip is 1.0 of
  the body height, judged from the battle picture of VA05.
- The owner found the wings of v001 too far apart (T306). Since v002 their roots
  sit between the shoulder blades, 0.07 of the body height apart (was 0.25), sunk
  into the back, and the wings lean back 12 degrees; span 1.78 (was 2.0). This
  place wins over the picture of the concept. Deeper than `SINK` .022 the
  shoulder comes through the wing skin.
- For step 7: wings and whip need bones the shared skeleton does not have.
  Both wings can share one place in the joined picture. The whip rings are evenly spaced to bend.
