# Griffon, clips (T509)

Art step 8, on the Griffon's own skeleton (`../rig/griffon.py`). Files are in the Hub under `animation/*` (VA01 of each
slot). In place, 24 fps. It never stands: **the height is in the clips** (`pelvis` 2 m above its rest place).

```
./build.sh <dir of rig/body v001> <out dir>       # clips, export, checks; about 15 s
blender -b <out dir>/griffon-clips.blend -P render.py -- <renders> Attack -75,12 -45,38     (frames=1,2,3: split a clip over processes)
python3 ../../aaeg/animation/film.py <out dir> <renders> Attack
```

| Clip | Frames | What it does | WBC2 |
| --- | --- | --- | --- |
| Idle | 84, loop | Hangs on two shallow beats, the second softer; legs loose, tail swings, looks round | `Aari.rle`: shallow beats, hardly moves |
| Walk | 66, loop | Easy flight, `flySpeed` 380 cm/s | none, between the two |
| Run | 44, loop | Deep beats, tail straight behind, legs paddle a little; `flySpeed` 570 cm/s, balance speed 14 is 571 cm/s | `AARIw.RLE`: two beats, tail straight behind |
| Attack | 32 | A blow with the left paw (`swipe`, frame 10), then a harder one with the right paw and the beak open (`hit`, frame 17), a wing beat under each. At the hit the paw is 1.7 m ahead and 1.2 m up | `AARIf.RLE`: the same two blows and beats; the drop is ours, for enemies on the ground |
| Death | 58 | Struck, tips to its left, falls nose down, one small bounce, the wings come down last. `land`: frame 25. Hold the last frame | `AARId.RLE`: only a cloud; the fall is ours |

- No clip fits from another unit: none has these bones. Method and code from the Eagle (`../../aaeg/animation/`).
- Angles and times were set by eye from the WBC2 sheets, not from filmed animals.

## In Unreal (T514)

- The ground speed comes from `flySpeed` in `clips.json`; see `fly_speeds` in `unreal/units/griffon.json`.
- One blow at Speed 14 lasts 0.85 s, so Attack plays 1.5 times faster than in the film. Frame 17 of 32 is in the
  `contact` table of `content/mechanics/attack-rate.json`. Only `hit` deals damage; `swipe` is for a sound.
- In Attack the body drops 1.4 m. Against another Griffon the two overlap for a moment, wings over wings; it reads well.
- Its body for clicks and the life bar reaches 3.6 m; a wing raised in Attack passes over the bar. The cloud of WBC2 at its death belongs to the effects.
