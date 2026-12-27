# Dragon, high detail and light models (T505)

Art steps 5 and 6. Files are in the Hub as `model/body`, `model/wing` and `model/light`; nothing heavy is in git.
`reduce.py` comes from the Daemon, `bake.py` and `verify.py` from the Dwarf Infantry, `show.py` from the Eagle.

| Piece | High | Light | Picture |
|---|---|---|---|
| Body with legs and tail | 721,692 | 3,760 | 2048 px |
| Two wings | 927,472 each | 2 x 1,100 | 2048 px, shared; the left one is the mirror |
| **Total** | | **5,960** | limit 6,000 |

```
blender -b --factory-startup -P make_body.py -- <views/body/v001> <dir>/body-high.glb .0010
blender -b --factory-startup -P make_wing.py -- <views/wing/v001> <dir>/wing-high.glb .0014
blender -b --factory-startup -P make_light.py -- <body|wing> <dir>/<piece>-high.glb <dir>
blender -b --factory-startup -P make_set.py -- <dir> <dir>/light-set.glb
blender -b --factory-startup -P ../../dwarf-infantry/light/verify.py -- <dir> body wing
./look.sh <model.glb> <out prefix> game top front:1000:3 ...
```

Body and wing do not depend on each other: run them side by side, about 2 minutes in all. Each high model takes up
to 5 GB of memory. A larger voxel (.0016, .002) is enough for a try.

- **Not from Tripo.** Its file server still answered 403 to an old export (2026-12-27). Nothing was generated, no credit
  spent. The shapes are modelled on the approved drawings, as for the head of the Battering Ram (T404).
- `shape.py`: every shape is a distance field, the drawings colour the skin that closes round it. The trunk has the
  outline of the left view and the width of the top view; legs, horns, spikes and claws are round bars measured on the
  left, front and back views; the bones of the wing are those of `wing_solid.py` (T500).
- `verify.py` counts the wing once; the total with both is the one `make_set.py` prints.
- Pieces: front +X, up +Z, body 1 long with its origin in the chest; wing 1 long with its origin at the shoulder.
  `light-set.glb` is in metres: span 5.6, nose to tail 3.55.

For step 7:
- The body is the same on both sides, corner by corner. Shoulder of the right wing at (0.191, -0.204, 0.028) m, the left one mirrored.
- Each wing is a closed piece whose root ends inside the body. In `make_set.py` the rear of the wing stands up to
  0.18 m further out than in the drawing from above: its last finger went through the thigh.
- The feet turn a little outwards: the inner toe is the front one. Left and front view both show three toes side by side.
- Team colour: the blue of the arm and of the outer half of the four fingers, painted in the picture.
- Known up close: seen from straight ahead the eyes are darker than drawn; horns and claws are slightly angular.
