# Dwarf Ballista, clips (T316)

Art step 8, after the WBC2 unit ADNX, on the machine's own skeleton of `rig/body` (16 bones,
`../rig/machine.py`). The files are in the Hub under `animation/*`. All clips are in place, 24 fps.

```
B="blender -b --factory-startup --python-exit-code 1 -P"
$B make_clips.py -- <dir of rig/body: ballista.blend> <out dir>
$B export.py     -- <out dir>
$B verify.py     -- <out dir> <out dir>/A_Ballista_*.fbx
blender -b <out dir>/ballista-clips.blend -P render.py -- <renders> <clip> -90,30 -45,30
python3 film.py <out dir> <renders> [<clip> ...]
```

Everything takes half a minute with one render process per clip.

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Idle | stand, 1 frame | idle | Loop of 72 frames. WBC2 stands dead still; ours only creaks under the pull of the bow. |
| Walk | `w` | walk | One turn of the wheels in 38 frames, 149 cm/s: its balance speed (3). |
| Run | `w` | run | One turn in 19 frames, 298 cm/s, for bonuses and slopes; more rattle. |
| Attack | `f` | attack | The winch turns in four pulls and the bow closes; the bolt leaves and the bow springs wide open; three pulls load it again. 51 frames, `release`: frame 32. |
| Death | `d` | death | Struck, the front axle breaks, then the rear one; the wheels come off, the left limb of the bow breaks and the bolt slides off, head in the ground. 60 frames, still from about frame 40. Hold the last frame. |

- In WBC2 only the wheels move when it rolls. The small rattle of the carriage is ours.
- WBC2 shoots on frame 11 of 16 and is loaded again at once; the visible reload is ours. It lasts
  2.08 s, the game's 2.1 s for speed 3; the game waits its extra 1.35 s in Idle before the next shot.
- The bolt has size 0 from `release` until frame 46: the game flies its own from there.
- WBC2 has no wreck, only dust and splinters: that cloud belongs to the effects in Unreal.
- No clip of another unit fits: they are for the humanoid skeleton.
- **Step 9**: speed is measured from the feet at import and there are none. Take `rollSpeed` of
  `clips.json`; play at `speed / rollSpeed` or the wheels slide. Check that bone size 0 works on the GPU,
  and add the Ballista to the contact table of `attack-rate.json` (frame 32 of 51).
- The string is up to 30 cm shorter a side drawn than loaded (T314); it is thin and does not show.
