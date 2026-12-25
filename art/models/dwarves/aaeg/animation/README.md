# Eagle, clips (T355)

Art step 8. Files are in the Hub under `animation/*` (all VA01). In place, 24 fps. It never stands:
**the height is in the clips** (`pelvis` 2 m above its rest place).

```
./build.sh <dir of rig/body v001> <out dir>       # clips, export, checks; about 15 s
blender -b <out dir>/eagle-clips.blend -P render.py -- <renders> Attack -75,12 -45,38
python3 film.py <out dir> <renders> Attack
```

| Clip | Frames | What it does | WBC2 |
| --- | --- | --- | --- |
| Idle | 76, loop | Two slow shallow beats, the second softer; banks a little and looks round | `Aaeg.rle`: glide with shallow beats |
| Walk | 60, loop | Easy flight, `flySpeed` 340 cm/s | none, between the two |
| Run | 38, loop | Deep beats, `flySpeed` 520 cm/s; balance speed 12 is 513 cm/s, so it plays at 0.99 | `AAEGw.RLE`: wings high, then low with drooping tips |
| Attack | 34 | Rears up, drops on the enemy with wings high and claws ahead, rakes, climbs back with two beats. `hit`: frame 14, claws 0.6 m ahead and 1.1 m up | `AAEGf.RLE`: stands up in the air, claws forward; the drop is ours, for enemies on the ground |
| Death | 54 | Struck, one wing gives way, falls, one small bounce, the wings come down last. `land`: frame 24, for dust and sound | `AAEGd.RLE`: only a puff of dust; the fall is ours |

- No clip could be reused: no other unit has these bones. From the Daemon (T332) comes the method:
  faster down than up, wrist and tip follow the shoulder, half folded on the way up, body thrown
  up by the beat, legs and tail after it, no stop at a key.
- Angles and times were set by eye from the WBC2 sheets, not from filmed birds.

## For steps 9 and 10

In Unreal since T378 (`unreal/units/eagle.json`), which does the first two points.

- No feet on the ground to measure: the import must take the speeds from `flySpeed` in `clips.json`.
- Life bar and click area must go up to it; a shadow on the ground shows where it is.
- In Attack it comes down to 0.7 m; look at it against flying enemies too.
