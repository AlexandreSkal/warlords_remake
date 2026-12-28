# Titan (Dwarf), clips (T559)

Art step 8. Files are in the Hub under `animation/*`. The editable `titan-clips.blend`, with all six clips, is in
`~/Projects/warlords-media/backups/clips-blend-2026-12-27/`. In place, 24 fps, 5.6 m high.

```
./build.sh <dir of rig/body v002> <out dir>       # clips, export, checks; seconds
./films.sh <out dir> <renders>                    # films, sheets and the films beside WBC2; about a minute
blender -b <out dir>/titan-clips.blend -P render.py -- <renders> Attack -50,30 frames=1,9,13 near=0,-.1,2.85,1.9      # a closer look
```

| Clip | Frames | What it does | WBC2 |
| --- | --- | --- | --- |
| Idle | 72, loop | Breathing under the weight; king and bearers look about, each in his own time | `ATDX.RLE`: dead still |
| Walk | 24, loop | All four in step, throne level; `walkSpeed` 145 cm/s, for when it is slowed | `ATDXw.RLE` |
| Run | 14, loop | The same at a run, banners streaming; 450 cm/s. Balance speed 11 is 488: plays at 1.08 | the same sheet |
| Attack | 26 | The king lifts the hammer before his face, leans forward with it, lowers it; the men brace. `release`: frame 13 | `ATDXf.RLE`; the bracing is ours |
| Death | 58 | Front men fall on their faces, the throne crashes and stays, rear men on their backs, the king slumps. `land`: frame 22 | none, ours |
| Burst | 58 | Struck, the king lifts the hammer; an orb of lightning (`orb`: frame 7) grows round him, lifts the throne off the shoulders and shakes it, the men go down; it draws in for two frames and bursts. `burst`: frame 28, the group is hidden from 29 | `ATDXd.RLE` bursts in brown dust; the lightning is ours |

- **The death in the game is Burst**, `animation/death` v003 (VA03): it bursts, in an orb of lightning, because the magic of its attack will be
  lightning too (owner, 2026-12-27; T565). Death (VA01, falls) and the first burst (VA02, dust) are not used.
- No clip was reused: no other unit has this skeleton. The scripts come from the Firebat (`../../aafb/animation/`).
- **Needs `rig/body` v002**: in v001 the iron cone and the bar ends of the standard were weighted to the banners and stretched.
  Same mesh and bones, only weights. A small blue fleck on each side of that cone comes from the bake of step 7.
- Feet: `planted` rolls the boot over the outline of its sole, so nothing slides. The balance of speed also holds at 4.3 m high
  (Run 344 cm/s, plays at 1.42), if the owner chooses that size: scale the clips and `walkSpeed` by 0.765.
- `verify.py` allows more stretch than `rig/verify.py` (16 cm): 18 in Walk, Run and Burst, 22 in Death, at knees and trousers. No tear was seen.
- Leaning back is not possible: the wings of the helmet meet the throne. So the blow throws the king forward.
- In Death the poles pass through the shoulders of the men as the throne falls.

## For steps 9 and 10

In Unreal since T571 (`unreal/units/titan-dwarf.json`), 6.0 m high (`size` 1.07, T594; 4.3 m before). At that size the magic leaves 0.45 m in front and
2.1 m up (`leaves` in `content/mechanics/missile-flight.json`).

- `release` is frame 13 of 26 (`contact` of `content/mechanics/attack-rate.json`); the middle of the hammer is then 0.56 m in front and 2.72 m up. 1.04 s, the game's blow at Speed 11 is 1.0 s.
- The lightning is in Unreal since T582 (`lightning` in `unreal/NOTES.md`, "Effects"). There **no pieces fly** (owner, 2026-12-27): ten balls of
  lightning do, and open rings on the ground. The film of VA03 still shows the pieces. What follows is how the film was made: `orb.py` draws it in Blender and `orb_film.py` adds the glow. It is the look to reach in Unreal:
  - Orb: a ball whose light is a moving web of veins (thin places of a noise, `plasma`), brighter at its edge, over a hot core; radius 0.25 to 1.85 m, 0.75 m
    just before the burst, then out to 4.3 m. Arcs crawl on it and jump to the standard, the horns, the pole spikes and the ground, new ones every 2 frames.
  - Burst: one white frame, a flash on each bearer, 13 bolts and a ring over the ground, sparks, burnt pieces of throne, poles and standard, a burnt mark, lightning that creeps for 0.7 s, thin smoke.
  - No man comes apart (owner, 2026-12-24): only wood and iron fly.
- After `burst` everything waits 8 m under the ground, so it is gone even if the game does not hide it.
- `ball_l` and `ball_r` do not exist here: `walk_speeds` in the unit's file takes them from `walkSpeed`.
