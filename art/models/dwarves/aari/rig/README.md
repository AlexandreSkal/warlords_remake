# Griffon, one mesh and its own skeleton (T507)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git.
Metres, span 3.46 m, 2.28 m long, 1.50 m to the top of the mane, facing -Y, wings spread, paws on the floor at rest.

```
B="blender -b --factory-startup --python-exit-code 1 -P"; L=<light-set.glb of model/light>
$B join.py   -- $L <out dir> [--draft]                 (20 s)
$B rig.py    -- <out dir> <out dir>
$B verify.py -- <out dir> $L
$B show.py   -- <out dir>/griffon.blend <pictures dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- 5,988 triangles, limit 6,000: no room for more. One material: colour 2048 px, normal and ORM 1024 px; 4535 points in
  the GLB. Both wings share one part of the picture, so nothing painted on one of them can differ from the other.
- **The beak opens.** `join.py` cuts it along the painted mouth line and closes both halves with a dark red inside, 48
  triangles; the faces of the wing roots hidden in the body pay for them. Closed, it looks like `model/light`. No tongue.
- `ju.charts` with its usual `bend` of .5 smeared the legs, which are tubes; .7 does not. `join.py` checks it.
- The humanoid skeleton does not fit four legs and wings. `griffon.py` has its 32 bones, limit 35, with the shared
  names where the part is the same:

```
root
  pelvis               lifts and tilts the whole animal
    spine_01, spine_02      waist, chest
      neck_01, head, jaw    neck_01 moves most of the mane; jaw + opens the beak
      wing_l_01..04         shoulder, elbow, wrist, tip feathers; wing_r_01..04
      upperarm_l, lowerarm_l, hand_l     front leg; same on the right
    tail_01..03
    thigh_l, calf_l, foot_l, ball_l      hind leg, ball = the paw; same on the right
```

- Wings: + about X raises, on both sides; about Y and Z the right wing takes the opposite sign. `poses.py` hides that:
  start the clips of step 8 from its `make()`. Legs: + swings back, on every joint.
- It never stands in the game, so `lift` of a pose raises `pelvis`; 2 m is the choice of the Eagle.
- WBC2 (`Aari.rle`, `AARIf.RLE`): front paws gathered forward, hind legs trailing; in the attack the beak opens and the
  front paws strike in turn. `strike` is the left paw. `fallen` shows it can lie on the ground.
- Wings do not fold against the body: the feathers are one surface.
- Other winged animals with four legs can use the same bones: change the joints in `griffon.py` and the places in `rig.py`.
- For step 9: the ground speed cannot come from the feet; see `fly_speeds` in `unreal/units/eagle.json`. Not in Unreal yet.
