# Harpy, clips (T563)

Art step 8. Files are in the Hub under `animation/*`. The editable `harpy-clips.blend`, with all five clips, is in
`~/Projects/warlords-media/backups/clips-blend-2026-12-27/`. In place, 24 fps. She never stands: **the height is in the clips**
(`pelvis` 1.25 m above its rest place, about 2.05 m up).

```
./build.sh <dir of rig/body v001> <out dir>       # clips, export, checks; seconds
blender -b <out dir>/harpy-clips.blend -P render.py -- <renders> Attack -70,8 -45,38
python3 film.py <out dir> <renders> Attack
python3 versus.py <checkout with reverse-engineering/extracted> <renders> Attack      # after film.py; beside the WBC2 sheet
```

| Clip | Frames | What it does | WBC2 |
| --- | --- | --- | --- |
| Idle | 60, loop | Lies on the air, two shallow beats, looks round; body 50 degrees forward | `Aaha.rle`, there flatter |
| Walk | 44, loop | Easy flight, `flySpeed` 300 cm/s | none, ours |
| Run | 34, loop | Deep beats from a high V to under the belly; `flySpeed` 450 cm/s, balance speed 9 is 444 | `AAHAw.RLE` |
| Attack | 34 | Rears with the wings high, throws both feet forward, then right and left claws rake while the wings beat down. `hit`: frame 16 | `AAHAf.RLE`; the drop of 0.4 m is ours: she only strikes what is on the ground |
| Death | 54 | Struck, thrown back, falls on her front with the wings streaming up, one small bounce, the wings come down last. `land`: frame 23 | none; `AAHAd.RLE` is only a cloud, no body |

- No clip was reused: her bird legs and wings are not those of another unit. Scripts from the Firebat (`../../aafb/animation/`).
- In Attack and Death the arms turn by quaternions between keys; by directions the upper arm spun 53 degrees in one frame.
- Raise the wing root no more than about 43 degrees (`beat` of the first bone): it leaves the back. `verify.py` measures it.
- Angles and times were set by eye from the WBC2 sheets.

## For steps 9 and 10

In Unreal since T566 (`unreal/units/harpy.json`).

- At the hit the feet are 1.1 m ahead and 1.15 m up. A match keeps her up to 0.8 m from the edge of her enemy, so her body
  there is narrow (radius 40): with 60 her feet stopped short of a Berserker, now they pass by his head.
- Take the speeds from `flySpeed` in `clips.json` (`fly_speeds`, see `unreal/units/firebat.json`). Life bar and click area go up to her.
