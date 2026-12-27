# Firebat, high detail and light models (T523)

Art steps 5 and 6. Files are in the Hub as `model/body`, `model/wing` and `model/light`; nothing heavy is in git.
`reduce.py` comes from the Daemon, `bake.py` and `verify.py` from the Dwarf Infantry, `look.sh` from the Dragon.

| Piece | High | Light | Picture |
|---|---|---|---|
| Body | 985,024 | 2,996 | 2048 px |
| Two wings | 745,926 each | 2 x 1,000 | 2048 px, shared; the left one is the mirror |
| **Total** | | **4,996** | limit 6,000 |

```
npx @gltf-transform/cli copy <tripo raw>.glb <high dir>/<piece>-high.glb
blender -b --factory-startup -P make_light.py -- <body|wing> <high dir>/<piece>-high.glb <light dir>
blender -b --factory-startup -P make_set.py -- <light dir> <light dir>/light-set.glb
blender -b --factory-startup -P ../../dwarf-infantry/light/verify.py -- <light dir> body wing
../../aadr/light/look.sh <model.glb> <out prefix> game top front ...
```

Body and wing do not depend on each other: run them side by side, about a minute.

- Both high models are Tripo HD v3.5 from the four approved views, one take each (about 90 credits by the reference table).
- Tripo turned the red a little pink and the blue violet. `make_light.py` moves them to the median of the views by
  adding, not multiplying: these reds have hardly any green, and a factor painted the snout yellow.
- `verify.py` counts the wing once; the total with both is the one `make_set.py` prints.
- Pieces are 1 long. Body: front +X, up +Z. Wing: upper side +X, tip +Y, leading edge +Z.
  `light-set.glb` is in metres, front +X: span 2.6, snout to tail 1.03, 0 at the middle of the body.

**Present shape (T529):** the owner asked for a slimmer body and larger wings. `slim.py` makes that set (`model/light` v002) from
the one above: body behind the neck 0.80 as wide and high, wings 1.15 from the shoulder, span 2.88 m. Only `light-set.glb`
exists in this shape, not the loose pieces.

```
blender -b --factory-startup --python-exit-code 1 -P slim.py -- <light-set.glb v001> <light-set.glb v002>
```

For step 7:
- The body is the same on both sides, corner by corner. The end of the right arm is inside the body at (0.115, -0.117, 0.008) m.
- Only the arm enters the body. The inner edge of the skin ends beside it with a small gap, as in the approved views;
  close it when joining if it shows while the wing beats.
- One arm, one finger and a thumb in each wing. No legs and no tail. The mouth is closed and one piece with the head;
  the attack of WBC2 spits fire, so decide there whether it opens.
- Team colour: the blue spindle on the back, painted in the picture.
- Known up close: the outlines of belly and snout are slightly angular.
