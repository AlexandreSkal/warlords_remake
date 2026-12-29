# Dwarf Lord, clips (T219)

Art step 8, after the WBC2 unit ADGX, on the shared skeleton plus `weapon_r`. The
files are in the Hub under `animation/*`. All clips are in place, 24 fps.

```
blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body v002: dwarf-lord.blend, grip.json> <out dir>
blender -b --python-exit-code 1 -P export.py     -- <out dir>
blender -b --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_DwarfLord_*.fbx
blender -b <out dir>/dwarf-lord-clips.blend -P render.py -- <renders dir> <clip> -90,30 -45,30      # Convert: 0,30 -45,30
python3 film.py <out dir> <renders dir> [<clip> ...]
```

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | `w` | walk | Loop of 24 frames, 0.75 m (75 cm/s). The shoulders turn far with every step and take the poleaxe along. |
| Jog | `w` | jog | Loop of 15 frames, 1.26 m (201 cm/s). WBC2 has only the walk. |
| Sprint | own | sprint | Loop of 20 frames, 3.23 m: 387 cm/s: the run of the match, for the Lord (333 cm/s; it fits up to about 580). |
| Idle | `f`, frame 1 | idle | Poleaxe across the belly in both hands; the breathing is ours. |
| Attack | `f` | attack | Back past the left shoulder, over the head, hangs behind him, then down in front with a bent back. 45 frames, `hit`: frame 24 (WBC2: 13 of 16). |
| IdleLean | `a` | idle-lean | Lets the poleaxe slide through his hand until it stands on the ground, leans on it and looks around; played now and then. |
| Convert | `c` | convert | Loop of 72 frames while he converts (T615): the left hand lets go, the right one lifts the poleaxe upright before his chest, leans it 46 degrees to his right and brings it back over the middle and down. Its top reaches 2.19 m. The legs stay. |
| Death | `d` | death | The arms fly up, the poleaxe leaves them, he drops on his knees and falls on his face. Hold the last frame. |

- Walk and Jog use the captured motion of the Dwarf Infantry and the Dwarven Smith,
  the end of Death starts from the Smith's. Play them at `speed / 0.75 m/s` and
  `speed / 2.01 m/s` or the feet slide.
- The hands slide along the haft: `r` and `l` in the key tables say where they are.
  How far a hand is turned round the haft is found by the script, not keyed.
- Needs `rig/body` v002 (`../rig/free_axe.py`): in v001 the poleaxe is fixed to the
  right hand at the middle of the haft, and a blow straight ahead goes through the belly.
- Our haft is longer than the one in WBC2, so his reach and the space he takes
  when dead are larger: the poleaxe ends about 1.3 m in front of him.
- Lying dead, the front of the skirt sinks 2.5 cm in the ground, or he would float on it.
- The duration of a WBC2 frame was not found, so the timing is ours.
- Convert: in sheet `c` the axe head turns edge-on while it leans to his right; ours turns less, so that the blades stay in sight.
- Sprint is the captured run of the Dwarf Runner with a stride for his own speed in the
  match (`content/mechanics/move-speed.json`, T324); the back is held calmer, or the poleaxe would swing round behind him.
  WBC2 has no sheet for it.
