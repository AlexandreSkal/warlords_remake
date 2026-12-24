# Dwarf Lord, one mesh and skeleton (T212, T219)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing
heavy is in git. Metres, 1.40 m tall (1.54 with the crest), facing -Y, T-pose.

```
blender -b --python-exit-code 1 -P join.py   -- <light-set.glb of model/light> <out dir>
blender -b --python-exit-code 1 -P rig.py    -- <out dir> <out dir>
blender -b --python-exit-code 1 -P free_axe.py -- <out dir> <out dir>
blender -b --python-exit-code 1 -P verify.py -- <out dir>
```

- `join.py` closes both hands, puts the poleaxe in the right one, leans the nose
  guard on the dome, removes what the helm hides of the head and bakes one
  texture set: colour 2048 px, normal and ORM 1024 px. 5,991 triangles, limit
  6,000: there is no room for more. The common parts are in
  `art/pipeline/tools/join_unit.py`, for the next units too.
- The haft is 5.3 cm across instead of 7, or his fingers could not close round it.
  The right hand holds it just above the middle; the end cap is 77 cm below.
- `grip.json` has the line of the haft in both hands. `poses.py` puts the hands on
  it by IK, turned to the angle that bends the wrist least: start the clips of
  step 8 from `make()`.
- `rig.py` builds the shared skeleton (`art/pipeline/skeletons/humanoid.json`) on
  his own joints. Helm on `head`, poleaxe on `hand_r`, both rigid. The mane
  follows the head above and the upper spine at its lower end; the beard does the
  same with the chest. Shoulder plates turn with the upper arms, the skirt follows
  the thighs in part.
- His arms are short and the belly is wide. A two-handed blow works as a sweep at
  the height of the belt, with the haft across the body; with the haft straight
  ahead its end goes through the belly.
- When a shoulder comes far forward, the upper shoulder plate touches the cheek plate.
- `free_axe.py` (T219, `rig/body` v002) moves the poleaxe to its own bone, `weapon_r` under
  `hand_r`, the 24th: it can slide in the hands and fall from them, as in WBC2. The 23
  shared bones do not change. Left alone it follows the hand.
