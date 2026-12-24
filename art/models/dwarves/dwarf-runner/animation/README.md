# Dwarf Runner, clips (T172, T191, T196)

Art step 8. The clips replicate the WBC2 unit ADSX, sheet by sheet, on the
shared skeleton. The files are in the Hub under `animation/*`.

```
blender -b -P make_clips.py -- <dwarf-runner.blend of rig.py> <out dir>
blender -b -P export.py     -- <out dir>
blender -b -P verify.py     -- <out dir> <out dir>/A_DwarfRunner_*.fbx
```

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | captured | walk | Loop of 28 frames, 0.93 m: a calm walk with the head up, for when he is slowed. |
| Sprint | captured | sprint | Loop of 20 frames, 3.17 m: 400 cm/s, his balance speed. |
| Attack | `f` | attack | Guard, step in, straight right, left arm swings out. Hit: frame 14. |
| Idle | first frame | idle | WBC2 holds one frame; the breathing is ours. |
| IdleStretch | `a` | idle-stretch | Sprinter's stretch, played now and then. |
| GetUp | none | get-up | From the last pose of Death to standing, for the test keys (T180). Keyed backwards. |
| Death | `d` | death | Thrown forward, knees, face down. Hold the last frame. |

- `clips.json`: frames, fps, loop, hit event, metres per loop, and the
  frame that matches each WBC2 sprite frame.
- Play Walk at `speed / 0.8 m/s` and Sprint at `speed / 4.0 m/s` or the feet slide;
  Unreal picks the nearer one. Both come from `art/pipeline/mocap/`. Older
  versions of `animation/walk`: v001 keyed after WBC2 (T172), v002 a captured angry run (T191).
- Captured heads lean 18 to 45 degrees too far forward on our skeleton: set `head` in
  `Mocap(...)`. `verify.py` fails if the head of the walk leans 10 degrees or more (T196).
- The duration of a WBC2 sprite frame was not found, so the timing is ours.
- Each clip is a table of key poses in `make_clips.py`; change it there, not
  in the blend file.
- When he lies dead, up to about 12 cm of satchel and rope sink in the ground.
