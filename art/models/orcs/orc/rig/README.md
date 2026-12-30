# Orc: join and rig (T668)

Made with the kit of the Humans (`art/models/humans/kit`); measures in `unit.py`. `<in>` holds `body-light.glb` (Hub, `model/light`) and `sword-light.glb`
(`../light/make_sword.py`); `<dir>` is a working folder. From `art/models/humans/kit`:

```
export KIT_UNITS=<repo>/art/models/orcs
blender -b --factory-startup --python-exit-code 1 -P join.py -- orc <in> <dir>
blender -b --factory-startup --python-exit-code 1 -P rig.py -- orc <dir> <dir>
blender -b --factory-startup --python-exit-code 1 -P verify.py -- orc <dir> --rig <dir>/SK_Orc.fbx     # RESULT passed
blender -b --factory-startup --python-exit-code 1 -P poses.py -- orc <dir> <dir>/p scale=2.5            # look at them
```

- 5,967 triangles, 24 bones: the shared skeleton and `weapon_r`. 1.90 m in the T-pose, 1.85 m in his stoop.
- The other bodies of the race (Orc Hero, rider of the Wolfrider, Ogre, Giant) take this file as their start: `trunk`, `pit` and `broad` are what a
  barrel of a body needs.
- Added to the kit here: `pit` (how high and how far out the chest follows the arm; else the belt went up with it) and `thumb_at`
  (where along the grip the thumb lies; a short grip has the guard where it was).
