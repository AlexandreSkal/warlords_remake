# Dragon, one mesh and its own skeleton (T506)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git.
Method and scripts from the Eagle (`../../aaeg/rig/`). Metres, span 5.6 m, 3.55 m long, facing -Y, wings spread,
claws of the hind feet on the floor at rest.

```
B="blender -b --factory-startup --python-exit-code 1 -P"; L=<light-set.glb of model/light>
$B join.py   -- $L <out dir> [--draft]                 (under a minute; the draft takes seconds)
$B rig.py    -- <out dir> <out dir>
$B verify.py -- <out dir> $L
$B show.py   -- <out dir>/aadr.blend <pictures dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- 5,992 triangles, one material: colour 2048 px, normal and ORM 1024 px; 4,514 points in the GLB. Both wings share one part of the picture.
- **The mouth opens.** The light body was closed all round. `join.py` parts the skin along the painted mouth and puts a
  dark palate and floor inside, 32 triangles more. Shut, it looks as before. There is no tongue and no teeth inside, only the painted ones.
- The humanoid skeleton does not fit. `dragon.py` has its 34 bones, limit 35, with the shared names where the part is the same:

```
root
  pelvis                    lifts and tilts the whole dragon
    spine_01                chest
      neck_01, neck_02, head, jaw      jaw: + about X opens, tested to 32 degrees
      wing_l_01             arm, shoulder to wrist; wing_r_* the same
        wing_l_02           hand: hook and front finger; the other fingers hang on it
          wing_l_03         outer half of the front finger
          wing_l_04..06     the three fingers across the skin, 06 beside the thigh
      upperarm_l, lowerarm_l, hand_l   foreleg; same on the right
    tail_01..03
    thigh_l, calf_l, foot_l            hind leg, toes included; no `ball` bone
```

- Wings: + about X raises, on both sides; about Y and Z the right wing takes the opposite sign. `poses.py` hides that:
  start the clips of step 8 from its `make()`.
- When the hand sweeps forward (`fire`), turn finger 06 back by almost as much, or the skin at the body stretches.
- The dragon never stands in the game, so `lift` raises `pelvis`; 2 m is the choice made for the Eagle (T319). With the
  wings down the tips are then 0.7 m over the floor.
- WBC2: a slow shallow glide (`Aadr.rle`), deep beats (`AADRw.RLE`), and in the attack (`AADRf.RLE`) wings back and high, then thrown
  forward while the neck goes down. Its death is only a cloud of pieces (`AADRd.RLE`), no fall. `fallen` shows it can also
  lie on the ground; the owner chooses in step 8.
- Wings do not fold against the body; `draw` is as far as they were tested. Not in Unreal yet.
