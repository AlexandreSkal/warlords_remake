# Dragon, clips (T510)

Art step 8. Files are in the Hub under `animation/*` (all VA01; Attack VA02, T586). In place, 24 fps. It never stands:
**the height is in the clips** (`pelvis` 2 m above its rest place, as the Eagle).

```
./build.sh <dir of rig/body v001> <out dir>       # clips, export, checks; seconds
blender -b <out dir>/dragon-clips.blend -P render.py -- <renders> Attack -70,8 -45,38
python3 film.py <out dir> <renders> Attack
python3 versus.py <checkout with reverse-engineering/extracted> <renders> Attack      # beside the WBC2 sheet
```

| Clip | Frames | What it does | WBC2 |
| --- | --- | --- | --- |
| Idle | 96, loop | Two slow shallow beats of 2 s, the second softer; banks a little, looks round, the tail sways | `Aadr.rle`: the same shallow glide |
| Walk | 72, loop | Easy flight, `flySpeed` 400 cm/s | none, between the two |
| Run | 52, loop | Deep beats: a high V, then the wings hang with drooping tips; `flySpeed` 580 cm/s, balance speed 14 is 571 | `AADRw.RLE` |
| Attack | 44 | Wings back and high while it draws breath, then thrown ahead, open to the enemy; neck and head come down onto the line of the fire and hold still there with the mouth wide open; one beat to recover | `AADRf.RLE`; the open mouth is ours |
| Death | 66 | Struck, rears up and roars, tips to its right, falls with the wings streaming up, one small bounce, the wings come down last. `land`: frame 30, for dust and sound | `AADRd.RLE`: only a cloud of pieces; the fall is ours |

- `dragon-clips.blend` of T586 is kept as `~/Projects/warlords-media/backups/clips-blend-2026-12-27/dragon-clips-T586.blend`.
- No clip could be reused: no other unit in the Hub had these bones. The method and scripts are the Eagle's
  (`../../aaeg/animation/`): waves for the beats, few keys for Attack and Death.
- `wing()` sets the three fingers that cross the skin from the arm and hand, so the skin at the thigh neither
  stretches nor cuts the leg. `droop` in Run needs its extra slack there.
- Angles and times were set by eye from the WBC2 sheets.

## For steps 9 and 10

- **The fire is not in the clips, but the head is made for it (T586).** From frame 17 to 37 `hold()` in `make_clips.py` turns `neck_01`, `neck_02` and
  `head` so that the mouth looks along the jet, to a target 8 m ahead, and its corner stays within 12 cm of one place, 1.02 m in front and 2.67 m
  up. That place is `leaves` in `content/mechanics/missile-flight.json`: change the two together; `verify.py` measures both. `fire` frame 18
  starts it, `fireEnd` frame 37 stops it.
- In Unreal the fire leaves on frame 18, pours for 0.37 s and does the damage when its front arrives (`UWarEffects::Pour`). At Speed 14 a blow lasts 0.85 s, so the clip plays
  at about twice its speed. The next breath follows 0.3 s after the last.
- Take the speeds from `flySpeed` in `clips.json` (`fly_speeds`, see `unreal/units/eagle.json`). Life bar and click area go up to it.
- In Run the wing tips come down to about 0.7 m over the floor.
