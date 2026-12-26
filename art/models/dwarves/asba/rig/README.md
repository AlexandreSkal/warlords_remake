# Battering Ram, one mesh and its own skeleton (T426)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git.
Method and scripts from the Ballista (`../../ballista/rig/`). Metres, wheels 0.68 m, facing -Y.

```
L=<dir with the *-light.glb of model/light>; B="blender -b --factory-startup --python-exit-code 1 -P"
$B join.py   -- $L <out dir> [--draft]                 (about 70 s; the draft takes seconds)
$B rig.py    -- <out dir> <out dir>
$B verify.py -- <out dir> $L
$B show.py   -- <out dir>/asba.blend <pictures dir> sheet|closeups|poses|skeleton|game [pixels]
```

- 5,983 triangles, one material: colour 2048 px, normal and ORM 1024 px. The six wheels share one
  part of the picture, the two slings another.
- A machine cannot use the shared humanoid skeleton. `machine.py` has its 18 bones, limit 35; nothing bends,
  every loose piece is stiff on one bone:

```
root
  wheel_fl, _fr, _ml, _mr, _rl, _rr    + about X rolls forward, 0.34 m radius: 1 m is 169 degrees
  body                                 beams, spikes, axles; rocks without moving the wheels
    frame_f, frame_m, frame_r          a pair of posts with shields; + about X leans forward, on its feet
      pole (under frame_f)             ridge pole with claws and the rope turns round it
        sling_f, sling_r               ropes and knot; + about X swings to the rear
          log (under sling_f)          with the rope turns round it
            head                       can shake at the blow or come off
            ends_f, ends_r             loose rope ends, trail behind the log
```

- `poses.swing(deg)` turns both slings and turns the log back, so it stays level on its arc: key these, never the
  place of the log. -36 (blow) to +32 (drawn back) degrees moves it 63 cm; `verify.py` finds log, head and rope ends
  free of the frame from -38 to +38. Past that the log cuts a frame.
- `poses.lean(deg)` folds the three frames forward with the pole level, for the wreck of step 8.
- WBC2 (`ASBAf.RLE`): only the log swings, frame and wheels stay still. Its death (`ASBAd.RLE`) is only dust and splinters.
- In the wreck, wheels come off and the stub axles stay on the frame.
