# Dwarf Berserker, clips (T242)

Art step 8, after the WBC2 unit ADJX, on the shared skeleton. The files are in the
Hub under `animation/*`. All clips are in place, 24 fps.

```
blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body v001: dwarf-berserker.blend> <out dir>
blender -b --python-exit-code 1 -P export.py     -- <out dir>
blender -b --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_DwarfBerserker_*.fbx
blender -b <out dir>/dwarf-berserker-clips.blend -P render.py -- <renders dir> <clip> -90,30 -45,30
python3 film.py <out dir> <renders dir> [<clip> ...]
```

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | `w` | walk | Loop of 21 frames, 0.875 m: 100 cm/s, his balance speed. Bent low, one blade after the other comes ahead. |
| Jog | none | jog | Loop of 15 frames, 1.25 m: 200 cm/s, the charge. |
| Idle | first frame | idle | Hunched, right foot ahead, blades low in front; the breathing is ours. |
| Attack | `f` | attack | Left backhand (frame 12), right backhand, then the right blade back across (frame 33). 44 frames, `hit`: frame 22 (WBC2: 14 of 25). Both feet stay. |
| IdleClash | `a` | idle-clash | Rises to his full height, strikes the blades together (frame 30), looks round, sinks back; played now and then. |
| Death | `d` | death | Thrown on his back, arms over his head, the knees come up once more. Hold the last frame. |

- Walk and Jog take body and legs from the captured motion of the Dwarf Infantry and
  the Dwarven Smith; the bend, the turn of the shoulders and the arms are keyed.
  Play them at `speed / 1.0 m/s` and `speed / 2.0 m/s` or the feet slide.
- Arms are given by direction and the hand never bends: a bent wrist would push the
  blade into the fist (`../rig/README.md`).
- The attack looks like three cuts but has one `hit`, as in WBC2. The first and last
  cuts could get their own sound; `clips.json` does not name them.
- The duration of a WBC2 frame was not found, so the timing is ours. Attack takes 1.8 s
  at normal speed, longer than the 1.0 to 1.4 s of the pipeline.
- Lying dead, the back cloth sinks about 1 cm in the ground.
- No GetUp clip: only the Infantry and the Runner have one, for the Unreal test keys.
- Each clip is a table of key poses in `make_clips.py`; change it there, not in the blend.
