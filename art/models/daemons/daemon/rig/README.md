# Daemon, one mesh and skeleton (T309)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing
heavy is in git. Metres, 2.60 m to the skull and 3.89 m to the wing claws, span
4.62 m, facing -Y, T-pose.

```
blender -b --python-exit-code 1 -P join.py   -- <dir with the *-light.glb of model/light> <out dir> [--draft] [--shape]
blender -b --python-exit-code 1 -P rig.py    -- <out dir> <out dir> [--show]
blender -b --python-exit-code 1 -P verify.py -- <out dir>
```

- `join.py` puts the wings where `../light/make_set.py` has them (accepted by the
  owner), closes the right hand round the whip, half closes the left one and bakes
  one texture set: colour 2048 px, normal and ORM 1024 px. 5,995 triangles, limit
  6,000: there is no room for more. Flat places of the body pay for the hands, as
  for the Minotaur (T308). 4,588 points in the GLB.
- Both wings use the same place in the picture, so nothing painted on one of them
  can differ from the other.
- `rig.py` builds the shared skeleton (`art/pipeline/skeletons/humanoid.json`) on
  his own joints and adds twelve bones, **35 in all, exactly the limit**:
  `wing_l_01` to `_03` and `wing_r_01` to `_03` under `spine_03` (root, wrist with the
  claw, outer half of the fan), `whip_01` to `whip_06` under `hand_r` (the lash; the
  handle is stiff in the hand). Clips of other units must get keys for these.
- Belt and gold mask are stiff on the pelvis, the cloth follows both thighs.
- `poses.py`: start the clips of step 8 from `make()`; `grip.json` has the line of the
  handle. He never stands in the game (owner, T244), so `lift` raises him.
- For the clips: beat the wings down from the wrist (`_02`), not from the root. With
  the root more than about 12 degrees forward the shoulder comes through the
  wing skin; `verify.py` measures it.
- The straight lash reaches 1.8 m from the fist. In the pose `strike` (lowest foot
  1.4 m up) its tip is 85 cm above the ground: the attack must dive lower to hit it.
- Not in Unreal yet (step 9). Check there that the extra bones import and that the
  far versions keep the wings.

## Longer lash (T332), `rig/body` v002

`longer_lash.py <dir of v001> <out dir>` changes only the lash: 2.0 to 2.7 m from the first joint, 1.35 times
as thick, four sides and 19 rings instead of six and 13, and softer weights, so it bends as a curve and not in six
straight pieces. Same 35 bones, 5,989 triangles, same texture. Body and wings are untouched. The straight lash now
reaches 2.5 m from the fist. The clips of T332 need this version.
