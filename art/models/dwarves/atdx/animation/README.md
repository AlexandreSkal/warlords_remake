# Titan (Dwarf), clips (T559)

Art step 8. Files are in the Hub under `animation/*`. The editable `titan-clips.blend`, with all six clips, is in
`~/Projects/warlords-media/backups/clips-blend-2026-12-27/`. In place, 24 fps, 5.6 m high.

```
./build.sh <dir of rig/body v002> <out dir>       # clips, export, checks; seconds
./films.sh <out dir> <renders>                    # films, sheets and the films beside WBC2; half a minute
blender -b <out dir>/titan-clips.blend -P render.py -- <renders> Attack -50,30 frames=1,9,13 near=0,-.1,2.85,1.9      # a closer look
```

| Clip | Frames | What it does | WBC2 |
| --- | --- | --- | --- |
| Idle | 72, loop | Breathing under the weight; king and bearers look about, each in his own time | `ATDX.RLE`: dead still |
| Walk | 24, loop | All four in step, throne level; `walkSpeed` 145 cm/s, for when it is slowed | `ATDXw.RLE` |
| Run | 14, loop | The same at a run, banners streaming; 450 cm/s. Balance speed 11 is 488: plays at 1.08 | the same sheet |
| Attack | 26 | The king lifts the hammer before his face, leans forward with it, lowers it; the men brace. `release`: frame 13 | `ATDXf.RLE`; the bracing is ours |
| Death | 58 | Front men fall on their faces, the throne crashes and stays, rear men on their backs, the king slumps. `land`: frame 22 | none, ours |
| Burst | 28 | The throne shakes more and more, the king holds his hammer up, all is heaved off the shoulders. `burst`: frame 20 | `ATDXd.RLE`: a cloud of brown dust and splinters, no body |

- **The death is still to be chosen**: Death is `animation/death` v001 (VA01), Burst is v002 (VA02).
- No clip was reused: no other unit has this skeleton. The scripts come from the Firebat (`../../aafb/animation/`).
- **Needs `rig/body` v002**: in v001 the iron cone and the bar ends of the standard were weighted to the banners and stretched.
  Same mesh and bones, only weights. A small blue fleck on each side of that cone comes from the bake of step 7.
- Feet: `planted` rolls the boot over the outline of its sole, so nothing slides. The balance of speed also holds at 4.3 m high
  (Run 344 cm/s, plays at 1.42), if the owner chooses that size: scale the clips and `walkSpeed` by 0.765.
- `verify.py` allows more stretch than `rig/verify.py` (16 cm): 18 in Walk and Run, 22 in Death, at knees and trousers. No tear was seen.
- Leaning back is not possible: the wings of the helmet meet the throne. So the blow throws the king forward.
- In Death the poles pass through the shoulders of the men as the throne falls.

## For steps 9 and 10

- `release` is frame 13 of 26 (`contact` of `content/mechanics/attack-rate.json`); the middle of the hammer is then 0.56 m in front and 2.72 m up. 1.04 s, the game's blow at Speed 11 is 1.0 s.
- The magic of the attack, the dust and splinters of Burst and the blasts of a dying titan (`combat/titans` in the mechanics map) are effects, not made yet. The cloud in the film is painted by `film.py`.
- After `burst` everything waits 8 m under the ground, so it is gone even if the game does not hide it.
- `ball_l` and `ball_r` do not exist here: give the speeds from `walkSpeed` (see `fly_speeds` in `unreal/units/griffon.json`).
