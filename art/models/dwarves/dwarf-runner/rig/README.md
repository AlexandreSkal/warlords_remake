# Dwarf Runner, one mesh and skeleton (T169)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing
heavy is in git. Metres, 1.40 m tall (provisional, same as the Infantry),
facing -Y, T-pose.

```
blender -b -P join.py   -- <dir with the *-light.glb of model/light> <out dir>
blender -b -P rig.py    -- <out dir>/runner-joined.blend <out dir>
blender -b -P verify.py -- <out dir>
```

- `join.py` hangs satchel and rope on the belt by their loops, joins all in
  one mesh and bakes the three texture sets into one of 2048 px.
- `rig.py` builds the shared skeleton (`art/pipeline/skeletons/humanoid.json`,
  T168) on the Runner's own joints. Weights are computed on a closed copy of
  the body, because heat weighting fails on the open game mesh. Beard and hair
  are rigid with the head. The loops stay on the belt and the pieces ride on
  the thighs, or a raised knee would swallow them.
- `verify.py` checks limits, bones, axes, weights, the FBX, and that satchel
  and rope stay outside the trousers with the knee raised 65 degrees.
- Height is the constant `HEIGHT` in `join.py`; the joint positions in
  `rig.py` are for 1.40 m.
