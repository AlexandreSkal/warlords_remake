# RuneLord, one mesh and skeleton (T214)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing
heavy is in git. Metres, 1.40 m tall, facing -Y, T-pose.

```
blender -b --python-exit-code 1 -P join.py   -- <dir with the *-light.glb of model/light> <out dir>
blender -b --python-exit-code 1 -P rig.py    -- <out dir> <out dir>
blender -b --python-exit-code 1 -P free_staff.py -- <out dir> <v002 dir>
blender -b --python-exit-code 1 -P verify.py -- <v002 dir>
blender -b <out dir>/runelord.blend -P film.py -- <out dir>/grip.json <picture dir> 600 [pose ...]
```

- `join.py` closes the right hand round the staff, half closes the left one,
  removes the ceiling of the hollow under the mail (no ray from outside gets
  there) and bakes one texture set with `art/pipeline/tools/join_unit.py`: colour 2048 px, normal and ORM
  1024 px. 5,954 triangles, limit 6,000. `--shape` stops before the bake.
- The staff is slimmer than in `model/light`: shaft 7 cm across instead of 8,
  5.4 cm at the leather wrap. The wrap is 29 cm long: both hands fit on it.
- `rig.py` builds the shared skeleton (`art/pipeline/skeletons/humanoid.json`)
  on his own joints. Staff rigid on `hand_r` (on `weapon_r` since v002). Beard, braids, tablet and hair
  follow the head above and the trunk below; mail skirt and both ends of the sash
  follow the thighs in part. `--show` paints these groups.
- `grip.json` has the line of the staff in both hands. `poses.py` uses it to put
  the hands on the staff by IK: start the clips of step 8 from its poses.
  Standing, the staff rests on the floor with the right hand at 0.815 m.
- His arms are short: with both hands on the staff, the left shoulder must come
  forward (`clavicle_l`), and the trunk turns to his right.
- The runes are only orange in the colour picture; there is no glow map yet.
- `free_staff.py` (T218, `rig/body` v002) gives the staff the bone `weapon_r` under
  `hand_r`: origin where the hand closes, +Y to the head of the staff, +Z to its
  rune. He drops it when he dies, as in WBC2. 24 bones; the 23 shared ones and
  `skeletons/humanoid.json` do not change. Not tested in Unreal yet.
