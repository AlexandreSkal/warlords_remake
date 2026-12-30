# Reaver and Thrall: join and rig (T643)

Made with the kit of the Humans (`art/models/humans/kit`); measures in `../reaver/rig/unit.py` and `../thrall/rig/unit.py`.
From `art/models/humans/kit`, `<dir>` being one working folder for each unit:

```
export KIT_UNITS=<repo>/art/models/barbarians
blender -b --factory-startup --python-exit-code 1 -P join.py -- reaver <media>/art/barbarians/reaver/model/light/v001 <dir>
blender -b --factory-startup --python-exit-code 1 -P rig.py -- reaver <dir> <dir>
blender -b --factory-startup --python-exit-code 1 -P verify.py -- reaver <dir> --rig <dir>/SK_Reaver.fbx     # RESULT passed
blender -b --factory-startup --python-exit-code 1 -P poses.py -- reaver <dir> <dir>/p scale=3.7              # look at them
```

- Reaver: 1.90 m, 5,835 triangles, 24 bones (the shared skeleton and `weapon_r`). The great axe is 1.95 m long and belongs to the
  right hand; the left hand is closed for the same shaft, so clips with two hands have to bring it there. Hair is rigid on the head.
- Thrall: 1.85 m, 5,831 triangles, 23 bones, no piece. A tool for building would need a piece and a new rig version.
- Known: in a deep squat the front flap of the Thrall goes into the thighs. Look at it when a clip kneels.

Added to the kit here: `slice` in `unit.py` (width of the slice that finds the middle of a limb; light arms have few vertices),
`verify.py --rig` (a rig without clips) and `poses.py`.
