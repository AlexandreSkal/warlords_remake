# Dwarven Smith, clips (T217)

Art step 8. The clips follow the WBC2 unit ADBX on the shared skeleton. The files
are in the Hub under `animation/*`.

```
blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body: dwarven-smith.blend, grip.json> <out dir>
blender -b --python-exit-code 1 -P export.py     -- <out dir>
blender -b --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_DwarvenSmith_*.fbx
blender -b <out dir>/dwarven-smith-clips.blend -P render.py -- <renders> <clip> -90,30 -45,30
python3 film.py <out dir> <renders>
```

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | `w`, captured | walk | Loop of 24 frames, about 0.77 m. Both arms swing with the hammers. |
| Jog | captured | jog | Loop of 15 frames, 1.25 m: 200 cm/s. |
| Sprint | captured | sprint | Loop of 20 frames, 3.03 m: 364 cm/s, hammers as in the jog: the run of the match (T324). |
| Idle | first frame | idle | A hammer hangs in each hand; the breathing is ours. |
| Attack | `f` | attack | Right hammer over the head, steps in with the left foot, blow down in front. 36 frames, `hit`: frame 16. |
| IdleInspect | `a` | idle-inspect | Lifts the right hammer to his face and looks it over; played now and then. |
| Death | `d` | death | Struck, arms fly up, knees, falls on his face. Hold the last frame. |

- Walk and Jog use the captured motion of the Dwarf Infantry (same build, same
  speed) with the head level; the arms follow the captured wrists but are solved
  again for the hammers. Play them at `speed / 0.77 m/s` and `speed / 2.0 m/s`
  or the feet slide.
- WBC2 gives him one sledgehammer and a building plan. Ours has two short hammers
  (owner, T190): the left one is the counterweight of the blow, and he looks at
  his hammer where the original reads the plan.
- In WBC2 the hammer flies off when he dies. Here both are part of the one mesh
  and end flat on the ground in his hands.
- When he lies dead, the front of the apron sinks up to about 11 cm in the ground:
  he would float on it otherwise.
- No clip for building work (owner, 2026-12-24: follow the original). WBC2 has no
  sheet for it: the manual says the unit disappears while building, then reappears
  and announces the job is done. No GetUp
  clip either: the Infantry and the Runner have one for the Unreal test keys.
- The duration of a WBC2 frame was not found, so the timing is ours.
- Each clip is a table of key poses in `make_clips.py`; change it there, not in the blend.
- Sprint is the captured run of the Dwarf Runner with a stride for his own speed in the
  match (`content/mechanics/move-speed.json`, T324); only the arms are his own.
  WBC2 has no sheet for it.
