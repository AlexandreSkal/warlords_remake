# Human Peasant, one mesh and skeleton (T303)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing
heavy is in git. Metres, 1.70 m tall, facing -Y, T-pose.

```
blender -b --python-exit-code 1 -P join.py   -- <dir with the *-light.glb of model/light> <out dir> [--draft] [--shape]
blender -b --python-exit-code 1 -P rig.py    -- <out dir> <out dir> [--show]
blender -b --python-exit-code 1 -P verify.py -- <out dir>
```

- `join.py` closes the right hand round the hammer, half closes the left one and
  bakes one texture set: colour 2048 px, normal and ORM 1024 px. 5,992
  triangles, limit 6,000: there is no room for more. Trousers hidden high under
  the tunic and the smallest folds of the legs pay for the hands.
- Tripo gave each hand five fingers and a thumb. `four_fingers()` takes one away;
  the high and light models in the Hub still have it. The right thumb is a
  little longer, or it did not reach the handle.
- The hammer is held as in `concept/option-a`: hand near the middle of the handle,
  the point along the fingers. A blow lands with the point; for the flat face the
  hand must turn over.
- The texture has new, large pieces (`charts()` in `art/pipeline/tools/join_unit.py`):
  4,567 points in the GLB instead of 10,180.
- `rig.py` builds the shared skeleton (`art/pipeline/skeletons/humanoid.json`) on
  his own joints. Hammer rigid on `hand_r`. The low half of the open sleeves
  follows the arm only in part and folds beside the chest when the arm hangs.
- Tunic, jerkin and knife follow both thighs, mixed over the middle. The trousers
  under them are thinner, so that a step does not push them through.
- `poses.py`: start the clips of step 8 from `make()`; `grip.json` has the line of
  the handle.
