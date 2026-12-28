# Dwarf Hero, one mesh and skeleton (T583)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git. Metres, 1.50 m tall,
facing -Y, T-pose. The light body is made again with 4,800 triangles: closing the hands costs about 330.

```
blender -b --factory-startup -P ../light/make_light_body.py -- <model/body glb> <light dir> 4800
blender -b --factory-startup -P ../high/make_set.py -- <light dir with the other *-light.glb> <light dir>/light-set.glb light
blender -b --factory-startup --python-exit-code 1 -P join.py   -- <light dir> <out dir> [--shape]
blender -b --factory-startup --python-exit-code 1 -P rig.py    -- <out dir> <out dir>
blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir>
blender -b --factory-startup -P show.py -- <out dir>/dwarf-hero.blend <picture dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- `join.py` fits the head band to his head (in `model/light` it stood 1 cm to his left and loose at the brow), closes both
  hands, slims both hafts to 4.9 cm and bakes one texture set: colour 2048 px, normal and ORM 1024 px. 5,978 triangles,
  limit 6,000. Its UV pieces are the old ones: `ju.charts` used 3% of the picture here and blurred everything.
- The hammer is held 17 cm from its lower end, as in the concept; higher, the haft goes through the forearm when raised.
  The standard is held at 0.84 m, just under its loose tail: with the hand at that height its spike stands on the ground.
- `rig.py`: the 23 shared bones, `weapon_r` under `hand_r` for the hammer and `weapon_l` under `hand_l` for the standard,
  origin at the grip, +Y to the head, +Z to the front. Both can slide or fall. `weapon_l` is new: not tried in Unreal yet.
- The breast plate is stiff on the chest, its shoulder caps go half with the arms. Skirt and cloths follow the thighs in part.
- For step 8: start from `poses.make()`. His arms are short (0.41 m): keep the standard hand within 0.43 m of the middle.
  `banner.py` (T588, `rig/body` v002) adds six bones so that the banner waves, 31 in all. Seen from his left front it hides the face: lean the pole outward.
