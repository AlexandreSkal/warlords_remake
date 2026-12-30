# Barbarian: join, rig and clips (T638)

Made with the kit of the Humans (`art/models/humans/kit`, T607); `KIT_UNITS` tells it where the units of another race are.
Measures: `unit.py`. Key poses: `../animation/keys.py`. From `art/models/humans/kit`:

```
export KIT_UNITS=<repo>/art/models/barbarians
blender -b --factory-startup -P join.py -- barbarian <media>/art/barbarians/barbarian/model/light/v001 <joined>
blender -b --factory-startup -P rig.py -- barbarian <joined> <rig>
blender -b --factory-startup -P make_clips.py -- barbarian <rig> <clips>
blender -b --factory-startup -P export.py -- barbarian Barbarian <clips>
blender -b --factory-startup -P verify.py -- barbarian <rig> <clips> <rig>/SK_Barbarian.fbx <clips>/A_*.fbx     # RESULT passed
```

- 5,950 triangles, 25 bones: the shared skeleton, `weapon_r` (spear), `weapon_l` (shield, its bar in his fist).
- The throw: `release` in `clips.json` is the frame the spear leaves him. Until `gone` ends, `weapon_r` has scale 0.001; the spear that
  flies is the missile of the game. The import into Unreal has to keep that scale track.
- The flaps of the loincloth get their weights from their place alone (`swing`): smoothed ones let the lining through the leather.

Added to the kit here: `fit` (light pieces that come 1 long), `tilt` (a shield in the fist), `tint` (colour in `legs` and `rigid`),
`tuck` (thigh behind a flap), `gone` (a thrown piece) and its checks, `KIT_UNITS`.
