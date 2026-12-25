# Dwarf Crossbow, clips (T215)

Art step 8. The clips follow the WBC2 unit ADMX on the shared skeleton. The files
are in the Hub under `animation/*`.

```
blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body: dwarf-crossbow.blend, grip.json> <out dir>
blender -b --python-exit-code 1 -P export.py     -- <out dir>
blender -b --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_DwarfCrossbow_*.fbx
blender -b <out dir>/dwarf-crossbow-clips.blend -P render.py -- <renders> <clip> -90,30 -45,30
python3 film.py <out dir> <renders>
```

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | `w`, captured | walk | Loop of 24 frames, 0.77 m. Crossbow at the hip in one hand, left arm swings. |
| Jog | captured | jog | Loop of 15 frames, 1.25 m: 200 cm/s. |
| Sprint | captured | sprint | Loop of 20 frames, 3.02 m: 363 cm/s, crossbow as in the walk: the run of the match (T324). |
| Idle | first frame | idle | Crossbow hangs in the right hand; the breathing is ours. |
| Attack | `f` | attack | Steps in, aims, shoots, kick, lowers it. 42 frames, `release`: frame 17. |
| IdleInspect | `a` | idle-inspect | Sights into the air, then looks the crossbow over; played now and then. |
| Death | `d` | death | Struck, arms fly up, knees, falls on his face. Hold the last frame. |

- Walk and Jog use the captured motion of the Dwarf Infantry (same build, same
  speed) with the head level; only the arms are his own. Play them at
  `speed / 0.77 m/s` and `speed / 2.0 m/s` or the feet slide.
- WBC2 shoots with one arm stretched out. Ours aims with both hands, as the rig was
  made for. WBC2 releases on frame 12 of 24 (last u16 of the fight record in `ADMX.ani`).
- In WBC2 the crossbow flies off when he dies. Here it is part of the one mesh and
  ends flat on the ground in his hand.
- The string has no bone, so it does not move: the left hand sliding back on the
  stock after the shot only suggests loading. The bolt is for the engine, at `release`.
- No GetUp clip: the Infantry and the Runner have one for the Unreal test keys.
- The duration of a WBC2 frame was not found, so the timing is ours.
- Each clip is a table of key poses in `make_clips.py`; change it there, not in the blend.
- Sprint is the captured run of the Dwarf Runner with a stride for his own speed in the
  match (`content/mechanics/move-speed.json`, T324); the back is held calmer and more upright (`calm`, `upright`), or the quiver would cut the hat.
  WBC2 has no sheet for it.
