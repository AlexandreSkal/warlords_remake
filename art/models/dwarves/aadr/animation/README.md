# Dragon, clips (T510)

Art step 8. Files are in the Hub under `animation/*` (all VA01). In place, 24 fps. It never stands:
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
| Attack | 44 | Wings back and high while it draws breath, then thrown ahead, open to the enemy; the neck goes down, the mouth opens and sweeps a little; one beat to recover | `AADRf.RLE`; the open mouth and the sweep are ours |
| Death | 66 | Struck, rears up and roars, tips to its right, falls with the wings streaming up, one small bounce, the wings come down last. `land`: frame 30, for dust and sound | `AADRd.RLE`: only a cloud of pieces; the fall is ours |

- No clip could be reused: no other unit in the Hub had these bones. The method and scripts are the Eagle's
  (`../../aaeg/animation/`): waves for the beats, few keys for Attack and Death.
- `wing()` sets the three fingers that cross the skin from the arm and hand, so the skin at the thigh neither
  stretches nor cuts the leg. `droop` in Run needs its extra slack there.
- Angles and times were set by eye from the WBC2 sheets.

## For steps 9 and 10

- **The fire is not in the clips.** Effect at the mouth (bones `head` and `jaw`), along -Y of `head`, 34 to 43 degrees down:
  `fire` frame 18 starts it, `hit` frame 21 is the damage, `fireEnd` frame 32 stops it.
- In Unreal (T525) a cone of fire leaves on frame 18, from the mouth, 1.3 m in front and 2.4 m up (table `leaves` of
  `content/mechanics/missile-flight.json`), pours for 0.55 s and does the damage when its front arrives (`UWarEffects::Pour`). At Speed 14 a blow lasts 0.85 s, so the clip plays
  at about twice its speed. The next breath follows 0.3 s after the last.
- Take the speeds from `flySpeed` in `clips.json` (`fly_speeds`, see `unreal/units/eagle.json`). Life bar and click area go up to it.
- In Run the wing tips come down to about 0.7 m over the floor.
