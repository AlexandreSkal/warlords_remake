# Dwarf Infantry, clips (T179)

Art step 8, tier 1. The clips replicate the WBC2 unit ADIX, sheet by sheet,
on the shared skeleton. The files are in the Hub under `animation/*`.

```
blender -b -P make_clips.py -- <dwarf-infantry-t1.blend of rig/body> <out dir>
blender -b -P export.py     -- <out dir>
blender -b -P verify.py     -- <out dir> <out dir>/A_DwarfInfantry_*.fbx
```

`render_compare.py` and `film.py` make the films and contact sheets.

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | `w` | walk | Loop of 20 frames, 0.8 m. |
| Idle | first frame | idle | WBC2 holds one frame; the breathing is ours. |
| Attack | `f` | attack | Axe over the shoulder, step in, chop to the ground. Hit: frame 14. |
| IdleShield | `a` | idle-shield | Knocks the axe on the shield, played now and then. |
| Death | `d` | death | Arms fly up, knees, face down. Hold the last frame. |

- `clips.json`: frames, fps, loop, hit event, metres per walk loop, and the
  frame that matches each WBC2 sprite frame.
- Play Walk at `speed / 0.96 m/s` or the feet slide.
- The duration of a WBC2 sprite frame was not found, so the timing is ours.
- In WBC2 the axe, shield and hat fly off when he dies. Here they are part of
  the one mesh, so they stay on him.
- Each clip is a table of key poses in `make_clips.py`; change it there, not
  in the blend file.
