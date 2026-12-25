# Eagle, one mesh and its own skeleton (T351)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git.
Metres, span 2.60 m, 0.88 m long, facing -Y, wings spread, toes on the floor at rest.

```
B="blender -b --factory-startup --python-exit-code 1 -P"; L=<light-set.glb of model/light>
$B join.py   -- $L <out dir> [--draft]                 (40 s)
$B rig.py    -- <out dir> <out dir>
$B verify.py -- <out dir> $L
$B show.py   -- <out dir>/eagle.blend <pictures dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- 5,976 triangles, one material: colour 2048 px, normal and ORM 1024 px. 4,496 points in the GLB
  (8,047 before `ju.charts` made larger UV pieces). Both wings share one part of the picture.
- The humanoid skeleton does not fit a bird. `bird.py` has its 24 bones, limit 35, with the shared
  names where the part is the same, so scripts that look for `pelvis`, `foot_*` or `ball_*` find them:

```
root
  pelvis               lifts and tilts the whole bird
    spine_01           chest
      neck_01, head
      wing_l_01..04    shoulder, elbow, wrist, tip feathers; wing_r_01..04
    tail               raise, tilt; tail_l and tail_r open and close the fan
    thigh_l, calf_l, foot_l, ball_l    ball = the three front toes; same on the right
```

- Wings: + about X raises, on both sides; about Y and Z the right wing takes the opposite sign.
  `poses.py` hides that: start the clips of step 8 from its `make()`.
- Other birds can use the same bones: change the joints in `bird.py`.
- The bird never stands in the game, so `lift` of a pose raises `pelvis`; 2 m is our choice (T319).
- WBC2 (`Aaeg.rle`, `AAEGf.RLE`, `AAEGd.RLE`): shallow slow beats; in the attack it stands up in the
  air, wings high, claws forward, tail down; its death is only a puff of dust, no fall. `fallen`
  shows it can also lie on the ground; the owner chooses in step 8.
- Wings do not fold against the body: the feathers are one surface. `dive` is as far as they were tested.
- For step 9: the ground speed cannot come from the feet, as `gpu_units.py` does it. Not in Unreal yet.
