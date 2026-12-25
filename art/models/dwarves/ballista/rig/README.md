# Dwarf Ballista, one mesh and its own skeleton (T314)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git.
Metres, wheels 0.75 m, 1.82 m to the bow, facing -Y, loaded at rest.

```
L=<dir with the *-light.glb of model/light>; B="blender -b --factory-startup --python-exit-code 1 -P"
$B join.py   -- $L <out dir> [--draft]                 (13 s)
$B rig.py    -- <out dir> <out dir>
$B verify.py -- <out dir> $L
$B show.py   -- <out dir>/ballista.blend <pictures dir> sheet|closeups|poses|skeleton|game [pixels]
```

- 5,903 triangles, one material: colour 2048 px, normal and ORM 1024 px. The four wheels share
  one part of the picture. 8,414 points in the GLB, more than a dwarf (4,000 to 7,400), because
  of the hard edges of a machine; watch the far versions in step 9.
- A machine cannot use the shared humanoid skeleton. `machine.py` has its 16 bones, limit 35:

```
root
  body                 the carriage; rocks without moving the wheels
    winch              turn about X
    stock              turn about X, on the pivot in the cheeks
      bow_l_01..03     bend about Z; bow_r_01..03 with the opposite sign
      string           middle of the string; slides along Y
      bolt             slides along Y; size 0 hides it
  wheel_fl, _fr, _rl, _rr    + about X rolls forward, 0.375 m radius: 1 m is 153 degrees
```

- Other wheeled machines (Battering Ram, catapults) should keep the names `root`, `body` and `wheel_*`.
- `poses.py` follows the WBC2 shot (`ADNXf.RLE`): the bow closes, the bolt leaves, the bow springs
  wide open. The bolt is gone from that moment until the reload: the game flies its own.
- WBC2 has no fall for the death (`ADNXd.RLE`), only dust and splinters. `wreck` shows that the
  parts can come apart; the owner chooses in step 8.
- The string stretches: from tip to lock it is 1.34 m loaded, 1.13 m drawn and 1.10 m after the
  shot. It is thin and moves fast; loaded could be given the bend of `drawn` in the clips.
- For step 9: `gpu_units.py` measures the ground speed at `ball_l` and `ball_r`, and
  `ue_unit_audit.py` and `check_smooth.py` read `pelvis`. A machine has none of these bones, so
  the scripts need its wheels and `body`. Not in Unreal yet; check that bone size 0 works on the GPU.
