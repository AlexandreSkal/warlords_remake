# Titan (Dwarf), high detail and light model (T522, second light version T524, third T528, fourth T539)

Art steps 5 and 6. Files are in the Hub as `model/<piece>` and `model/light`; nothing heavy is in git.
`make_high.py` comes from the Ballista (`../../ballista/light/`), `bake.py` and `verify.py` from the Dwarf Infantry.

| Piece | High | Light | In the group | From |
|---|---|---|---|---|
| King (`body`) | 997,724 | 900 | 1 | Tripo HD v3.5 |
| Shoulder pads (`pads`) | drawn | 296 | 1 pair | `make_pads.py` |
| Bearer | 978,616 | 830 | 4 | Tripo HD v3.5 |
| Helmet | 499,298 | 240 | 1 | Tripo HD v3.1 |
| Throne | 126,924 | 397 | 1 | solid of the approved views |
| Standard | 43,616 | 266 | 1 | solid |
| Pole | 8,544 | 92 | 2 | solid |
| Hammer | 14,124 | 58 | 1 | solid |
| Shield | 24,120 | 82 | 4 | solid |
| **Total** | | **5,989** | | limit 6,000 |

```
npx @gltf-transform/cli copy <tripo raw>.glb <high dir>/<piece>-high.glb                    (body, bearer, helmet)
blender -b --factory-startup -P ../../ballista/light/make_high.py -- <textures> <high dir> throne,standard,pole,hammer,shield 2048 art/concepts/dwarves/atdx/views/build_parts.py
blender -b --factory-startup -P make_light_body.py -- <body|bearer> <high dir>/<piece>-high.glb <light dir>
blender -b --factory-startup -P make_light.py -- <high dir> <light dir> [part,part] [plan]
blender -b --factory-startup -P make_pads.py -- <high dir> <light dir>
blender -b --factory-startup -P make_set.py -- <light dir> <light dir>/light-set.glb
blender -b -P ../../dwarf-infantry/light/verify.py -- <light dir> body pads bearer helmet throne standard pole hammer shield
```

`verify.py` counts each piece once (3,161); the total of the group is the one `make_set.py` prints.

- Tripo's file server lets `curl` download again; from T347 to T505 it gave 403. Three runs, one take each,
  about 120 credits by the reference table (45 + 45 + 30).
- Wood and iron were not sent to Tripo: the solid is exact and its sides match.
- Axes: king, bearer and helmet front +X, widest side 1. The others front -Y, in metres, where they stand in the group.
  `light-set.glb` is in metres, front +X.
- Since v002 (T524) the men are made in the pose of the game: `pose.py` poses the high model (carrying, seated with the
  hammer), then `make_light_body.py` reduces and bakes it. Bending the few faces of the light T-pose arms broke them (v001).
  There is no light T-pose: in step 7 the bones are placed in this pose, joints from `pose.py` (its log prints elbow and wrist).
- `bearer-light.glb` is in metres with his soles at 0; `body-light.glb` is in metres where the king sits in the group.
- The hammer is 1.10 times its piece (owner, T524): `HAMMER` in `pose.py`, applied in `make_set.py`; `hammer-light.glb` keeps the old size.
- Places for step 7 are in `pose.py`: bearers `AT`, `OUT`; pole `POLE`; the king's hips `HIP`, his fist `GRIP`, the haft `HAFT`.
  The approved bearer carries on his right shoulder with rings and shield on the left arm; the men on the other side are him mirrored.
- Since v003 (T528) his right elbow hangs at his side (`ELBOW`) and the hand follows the forearm: `arm(palm=None)` turns it only as far as
  the haft asks (22 degrees). In v002 the hand had a direction of its own, which lifted the elbow and bent the wrist.
- Since v004 (T539) the shoulder pads are a piece of their own: `PAD` in `pose.py` places them, `make_pads.py` draws relief and colour. The right pad is
  the mirror of the left one and shares its picture. `under_pads` presses shoulders and sleeves in below them, and `make_light_body.py` cuts what
  they and the helmet hide, so the king has holes there: never show him without `pads` and `helmet`.
- The throne is `WIDE` (17 cm) wider on each side than the approved views and `model/throne`: `widen` in `pose.py` moves the high and the light one;
  poles and bearers follow. `back_shadow` in `make_light.py` paints the shadow of the great disc round again.
- The king's arms are 14% longer than in Tripo's model and his thighs 13 cm longer, so that he reaches the haft and his shins clear the cushion.
- Size is still open (T518): all this is at 5.6 m. For bearers of 1.40 m scale everything by 0.765 (4.3 m high).
- For step 7: 11 triangles to spare. Faces that can go: the king's back and seat, the wood
  under him. The helmet is open below. The pads must follow the upper arms a little.
- For step 7: at most 35 bones for five men. The four bearers walk in step, so men can share leg bones only when the
  bones sit where both turn; plan this before rigging.
- Known: the king's sash hangs in two ends at his left hip; the end of the bearer's braid is a flat flap; horns, mantle
  and fists are angular up close; the bearers' fingers touch the platform; the strap behind the shield is only painted.
