# Firebat, one mesh and its own skeleton (T527, T529)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git.
Method and scripts from the Dragon (`../../aadr/rig/`). Metres, span 2.88 m, 1.03 m long, facing -Y, belly on the floor at rest and the finger tips 6 cm lower.

```
B="blender -b --factory-startup --python-exit-code 1 -P"; L=<light-set.glb of model/light v002>
$B join.py   -- $L <out dir> [--draft]                 (under a minute; the draft takes seconds)
$B rig.py    -- <out dir> <out dir>
$B verify.py -- <out dir> $L
$B show.py   -- <out dir>/aafb.blend <pictures dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- 5,026 triangles, one material: colour 2048 px, normal and ORM 1024 px; 2,544 points. Both wings share one part of the picture.
- **The mouth opens**, for the ball of fire. `join.py` parts the skin along the painted mouth and puts a dark red palate and
  floor inside, 32 triangles more with the cut. No tongue and no teeth. The jaw is short: tested to 32 degrees.
- **The gap between skin and body is closed**: `reach` pulls the inner edge of the skin into the body, at most 4.9 cm. All
  other points are where the light model has them.
- The numbers in `firebat.py` and the weights in `rig.py` were set on the first light model (T527). `../light/slim.py` carries them to the
  present shape: to change it again, change `SLIM` or `GROW` there, then `FLOOR` and `SPAN` in `firebat.py`.
- The humanoid skeleton does not fit. `firebat.py` has its 18 bones, limit 35, with the shared names where the part is the same:

```
root
  pelvis                    lifts and tilts the whole bat
    spine_01                chest
      neck_01, head, jaw    jaw: + about X opens
        ear_l, ear_r        + about X tips them forward
      wing_l_01             arm, shoulder to elbow; wing_r_* the same
        wing_l_02           forearm
          wing_l_03         hand, with the claw
            wing_l_04       outer half of the outer arm
            wing_l_05       the one finger, and the skin near it
```

- Wings: + about X raises, on both sides; about Y and Z the right wing takes the opposite sign. `poses.py` hides that:
  start the clips of step 8 from its `make()`.
- Wings up is the hardest pose for the skin: its rear corner beside the body stretches 7.3 cm (limit 8). Do not raise the arm more
  than `up` does; raise forearm and hand instead.
- The bat never stands in the game, so `lift` raises `pelvis`; 2 m is the choice made for the Eagle (T319).
- WBC2 has no fall, it bursts in a ball of fire. `fallen` shows it can also lie on the ground; the owner chooses in step 8.
- Wings do not fold against the body. Not in Unreal yet.
