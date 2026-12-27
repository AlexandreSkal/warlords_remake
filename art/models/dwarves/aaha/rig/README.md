# Harpy, one mesh on the shared skeleton, with wings (T561)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git.
Scripts from the Firebat (`../../aafb/rig/`), skeleton and wings as the Daemon (`../../../daemons/daemon/rig/`).
Metres, 1.55 m high, span 2.53 m, facing -Y, claws at 0.

```
B="blender -b --factory-startup --python-exit-code 1 -P"; L=<light-set.glb of model/light>      # bash; zsh needs ${=B}
$B join.py   -- $L <out dir> [--draft]                 (about 1 min; the draft takes seconds)
$B rig.py    -- <out dir> <out dir> [--show]
$B verify.py -- <out dir> $L
$B show.py   -- <out dir>/aaha.blend <pictures dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- 5,972 triangles, limit 6,000: no room for more. One material: colour 2048 px, normal and ORM 1024 px. Both wings share
  one part of the picture. 6,841 points in the GLB, more than other units, for many sharp edges and texture seams.
- **Hands**: the light model has them flat and upright, thumb on top. `join.py` turns them with the forearm to palm down,
  thumb ahead, the rest of the shared skeleton, and bends the claws 48 degrees to the palm. There are no finger bones.
- `ju.charts` smeared the sides of the claws and the thumb came out grey; `layout` in `join.py` gives such faces a place
  of their own, and the script stops if any stretched texture is left.
- **Skeleton**: the 23 bones of `art/pipeline/skeletons/humanoid.json`, same names, parents and axes, and `wing_l_01` to `_04`
  (shoulder, wrist, hand, tip) and `wing_r_*` under `spine_03`: 31, limit 35. Joints in `harpy.py`.
- **Her legs are a bird's**: `calf` runs back to the high heel, `foot` is the thin shank, `ball` the three front toes; the
  hind toe stays on `foot`. At rest the knee is folded. So clips of other units fit trunk, head and arms, but not the legs:
  their turns start from a straight leg.
- `poses.py`: start the clips of step 8 from `make()`. Leg turns are in the world, from rest, + swings back. Wings: (beat, fold)
  for each bone, beat + to her back, which is up when she flies.
- Wing curve: the light wing is flatter than drawn; the poses bend it with bones `_03` and `_04`. Keep that in the clips.
- She never stands in the game: `lift` is the height of the lowest claw.
- Raise the wing root more than about 42 degrees back and it starts to leave the back; `verify.py` measures it.
- The wings do not fold against the body. The hair is stiff on `head` and may brush the wings.
- WBC2: flies lying forward; in the attack she rears and rakes with feet and hands (`rear`, `rake`). `fallen` shows she can lie
  on the ground. Not in Unreal yet.
