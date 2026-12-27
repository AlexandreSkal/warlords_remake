# Harpy, high detail and light models (T542)

Art steps 5 and 6. Files are in the Hub as `model/body`, `model/wing` and `model/light`; nothing heavy is in git.
`reduce.py` comes from the Daemon, `bake.py` and `verify.py` from the Dwarf Infantry, `look.sh` from the Dragon.

| Piece | Light | Picture |
|---|---|---|
| Body | 4,098 | 2048 px |
| Two wings | 2 x 937 | 2048 px, shared; the left one is the mirror |
| **Total** | **5,972** | limit 6,000 |

```
npx @gltf-transform/cli copy <tripo raw>.glb <high dir>/<piece>-high.glb
B="blender -b --factory-startup --python-exit-code 1 -P"
$B make_light.py -- <body|wing> <high dir>/<piece>-high.glb <light dir>       # side by side, about 25 s
$B make_set.py -- <light dir> <light dir>/light-set.glb                       # or <high dir> <out.glb> high
$B ../../dwarf-infantry/light/verify.py -- <light dir> body wing
../../aadr/light/look.sh <model.glb> <out prefix> game top front ...
```

- Both high models are Tripo HD v3.5 from the approved views, one take each.
- Tripo made the wing 10% taller than its view: `make_set.py` corrects it. `wing-light.glb` alone still has the height of Tripo.
- Between the feather tips the bake finds nothing or grey sides: `fill_near` and `clean_rim` give them the nearest orange. The
  wing has sharp edges from 35 degrees on, because smooth rims shone grey; that costs some points in the game.
- `verify.py` counts the wing once; the total with both is the one `make_set.py` prints.
- Pieces are 1 long, front +X, up +Z, her left +Y. `light-set.glb` is in metres, claws at 0: height 1.55, span 2.53, arms 1.56.

For step 7:
- The body is the same on both sides, corner by corner. The wing root enters the back at (-0.07, +-0.10, 1.20) m, under the hair; the
  hair touches the wings.
- The wings are flatter than drawn: bend them with their bones. One edge pair of the wing has more than two faces.
- Hands: backs to the front, turn the wrists. Knees are bent and the claws hang, as in the views.
- Own skeleton: arms and bird legs of a person, and wings, so neither the humanoid nor the bird one alone.
- Team colour: the blue garment, painted in the picture.
