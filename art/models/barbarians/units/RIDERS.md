# Rider and Titan: join and rig (T651)

Kit of the Humans (`art/models/humans/kit`); measures in `../rider/rig/unit.py` and `../titan-barbarian/rig/unit.py`.
From `art/models/humans/kit`, `<dir>` one working folder a unit, `<light>` = `<media>/art/barbarians/<unit>/model/light/v001`:

```
export KIT_UNITS=<repo>/art/models/barbarians
b() { <repo>/agents/with-ram.py blender -- blender -b --factory-startup --python-exit-code 1 "$@"; }
b -P join.py -- <unit> <light> <dir> --foot
b -P rig.py -- <unit> <dir> <dir>
b -P ride.py -- <unit> <dir> <light>/horse-light.glb <dir>/ride      # the Titan: wing-light.glb beside the horse
b -P check_rig.py -- <unit> <Name> <dir>/ride                        # RESULT passed
```

- Rider: 5,922 triangles, 35 bones. `fold` is wide (.027) to stay under 6,000: small folds of boots and shins are merged.
- Titan: 5,981 triangles, 35 bones. Wings 2.4 m each, level at rest, rooted at the shoulders; he sits behind them.
  `without` in `RIDE` names the six bones of the rider that are left out to make room for the six of the wings.
- Wing bones: +Y to the tip, +Z out of the upper side; a turn about X lifts or lowers the wing.

Clips, from the same folder (`ride_clips.py` writes `<dir>/clips`):

```
b -P ride_clips.py -- <unit> <dir>/ride <dir>/clips
b -P export.py -- <unit> <Name> <dir>/clips
b -P ride_verify.py -- <unit> <dir>/clips <dir>/clips/A_*.fbx        # RESULT passed
b <dir>/clips/<unit>-clips.blend -P render.py -- <dir>/film <Clip> -90,30 -45,30 scale=4.6     # 7.0 for the Titan
python3 film.py <unit> <dir>/clips <dir>/film
```

- What each unit does its own way: `../<unit>/animation/keys.py`; what each clip is: `notes.txt` beside it.
- No sheets of WBC2 (`sheets={}`): the clips are not made after its sprites (owner), so there is no film beside them.
