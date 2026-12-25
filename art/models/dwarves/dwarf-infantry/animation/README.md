# Dwarf Infantry, clips (T179, T182, T185, T189)

Art step 8, tier 1. The clips replicate the WBC2 unit ADIX, sheet by sheet,
on the shared skeleton, except Walk, Jog, Attack, Death and GetUp: body and legs come from
motion capture (`art/pipeline/mocap/`), the arms with the gear are ours. The
files are in the Hub under `animation/*`.

```
blender -b -P make_clips.py -- <dwarf-infantry-t1.blend of rig/body> <out dir>
blender -b -P export.py     -- <out dir>
blender -b -P verify.py     -- <out dir> <out dir>/A_DwarfInfantry_*.fbx
```

`render_compare.py` and `film.py` make the films and contact sheets.

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | captured | walk | Loop of 24 frames, 0.77 m, shoulders swing 44 degrees. |
| Jog | captured | jog | Loop of 15 frames, 1.25 m (200 cm/s), shield up. |
| Sprint | captured | sprint | Loop of 20 frames, 3.02 m (363 cm/s), shield up: the run of the match (T324). |
| Idle | first frame | idle | WBC2 holds one frame; the breathing is ours. |
| Attack | captured | attack | The WBC2 blow with the whole body: turns, steps in, chops to the ground. 38 frames, hit: frame 19. |
| IdleShield | `a` | idle-shield | Knocks the axe on the shield, played now and then. |
| Death | captured | death | Hit, sinks, falls on his back. Hold the last frame. |
| GetUp | captured | get-up | From the end of Death to Idle, for the test key 2 in Unreal. |

- `clips.json`: frames, fps, loop, hit event, metres per walk loop, and the
  frame that matches each WBC2 sprite frame.
- Play Walk at `speed / 0.77 m/s`, Jog at `speed / 2.0 m/s` and Sprint at `speed / 3.63 m/s`
  or the feet slide; the nearest one is right.
- The duration of a WBC2 sprite frame was not found, so the timing is ours.
- In WBC2 the axe, shield and hat fly off when he dies. Here they are part of
  the one mesh, so the fall was chosen to look right with the gear in hand.
- Each clip is a table of key poses in `make_clips.py`; change it there, not
  in the blend file.
- Sprint is the captured run of the Dwarf Runner with a stride for his own speed in the
  match (`content/mechanics/move-speed.json`, T324); the back is held calmer and more upright, or the shield would swing behind him.
  WBC2 has no sheet for it.
