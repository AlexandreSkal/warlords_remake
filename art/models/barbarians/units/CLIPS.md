# Clips of the Barbarian, Reaver and Thrall (T648)

Body and arms are captured motion in every clip (`art/pipeline/mocap/`); the keys in `../<unit>/animation/keys.py` only carry what is in
the hands. What each clip shows is in `../<unit>/animation/notes.txt`. From `art/models/humans/kit`, `<dir>` holding `<unit>.blend` and `grip.json` of `rig/body`:

```
export KIT_UNITS=<repo>/art/models/barbarians
blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- reaver <dir> <dir>/clips
blender -b --factory-startup --python-exit-code 1 -P export.py -- reaver Reaver <dir>/clips
blender -b --factory-startup --python-exit-code 1 -P verify.py -- reaver <dir> <dir>/clips <dir>/clips/A_*.fbx      # RESULT passed
blender -b <dir>/clips/reaver-clips.blend -P render.py -- <dir>/r Attack -90,30 -45,30; python3 film.py reaver <dir>/clips <dir>/r
```

- **WBC2 says what a unit does, not how it moves** (owner, 2026-12-29): its few stiff frames are a limit of 2002. Take the deed from the sheet and
  make the gesture anew from captured motion: a guard with bent knees, a leap with a spin for the great axe, a roar where WBC2 lays the axe down.
- **The spear of the Barbarian is thrown over the shoulder** (owner, 2026-12-29). `OVERHAND` in his keys makes `verify.py` check it: from the
  moment it is drawn back until it leaves, the hand is above the shoulder and passes above the head.
- The shield stays close to the body, elbow bent, and the Thrall steps short into his blow (owner, 2026-12-29): `wide` of `Take` narrows a captured
  stance; `other` of a clip gives the second piece keys of its own, so that the shield closes in at his side in the throw. `side` of `Mocap` brings the feet
  of a stance together.
- `turn` of a key: the piece turns with the chest, for a deed that spins round. In the leap of the Reaver the left hand lets go while he spins
  and takes the shaft again before the blow.
- `Take` in `captured.py` starts and ends a captured deed on the first frame of `Idle`, feet stepping over one after the other.
- The Thrall has no building clip: in WBC2 he disappears while he builds.
- Limits wider than those of the Humans, because captured blows and falls are faster than keyed ones: `LIMITS` in the keys (metres a frame of
  arms and trunk, wrist, spin) and `stretch` in `rig/unit.py`. The Thrall's is .19 m: the cloth between his thighs spreads in the step of the blow.
- The spiked ball of the great axe is 28 cm across, so the axe cannot lie flat (`ball` in `rig/unit.py`).
- Known: no fingers in the light rigs, so the Thrall strikes with a half open hand.
