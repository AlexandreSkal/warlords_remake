# Firebat, clips (T541)

Art step 8. Files are in the Hub under `animation/*`. The editable `firebat-clips.blend`, with all six clips, is in `~/Projects/warlords-media/backups/clips-blend-2026-12-27/`. In place, 24 fps. It never stands:
**the height is in the clips** (`pelvis` 2 m above its rest place, as the Eagle and the Dragon).

```
./build.sh <dir of rig/body v002> <out dir>       # clips, export, checks; seconds
blender -b <out dir>/firebat-clips.blend -P render.py -- <renders> Attack -70,8 -45,38
python3 film.py <out dir> <renders> Attack
python3 versus.py <checkout with reverse-engineering/extracted> <renders> Attack      # after film.py; beside the WBC2 sheet
```

| Clip | Frames | What it does | WBC2 |
| --- | --- | --- | --- |
| Idle | 54, loop | Two quick shallow beats, the second softer; sways off its line, looks round | `AAFB.RLE`: high U to low V |
| Walk | 42, loop | Easy flight, `flySpeed` 400 cm/s | none, between the two |
| Run | 38, loop | Deep beats, the tips close over the back and then under the belly; `flySpeed` 580 cm/s, balance speed 14 is 571 | `AAFBw.RLE` |
| Attack | 34 | Wings high, dives to 1.4 m, head down, mouth open, spits while the wings are still up; one deep beat lifts it back | `AAFBf.RLE`; the dive is ours: its range is 0 and most enemies stand on the ground |
| Death | 50 | Struck, falls with the wings streaming up, one small bounce, the wings come down last. `land`: frame 21 | none, ours |
| Burst | 27 | Struck, shuts itself in its wings, shakes, is thrown open and bursts. `burst`: frame 20 | `AAFBd.RLE`: a ball of fire and embers, no body |

- **The death in the game is Burst** (owner, 2026-12-27), `animation/death` v002 (VA02). Death, v001 (VA01), is not used: import `Burst` as the death clip.
- No clip was reused: no other unit has this skeleton. The method and scripts are the Dragon's (`../../aadr/animation/`).
- The fire in the films of Attack and Burst is a stand-in that `film.py` paints from `content/effects/fire-lick.png`.
  It is not in the GLB or FBX. The real effects belong to the VFX track.
- Angles and times were set by eye from the WBC2 sheets.

## For steps 9 and 10

In Unreal since T546 (`unreal/units/firebat.json`), at 0.585 of the size of the blend since T560 (`size` there; span 1.69 m, same height of flight), without the fire of the attack and of the burst.

- `fire` frame 12: the ball leaves the mouth, about 0.5 m in front and 1.4 m up at the size of the game. `hit` frame 15 is the damage.
- After `burst` the clip holds the body 4 m under the ground, so it is gone even if the game does not hide it. Start the
  ball of fire on that frame, at the body, about 2.2 m up; 2.7 m wide in the film.
- Take the speeds from `flySpeed` in `clips.json` (`fly_speeds`, see `unreal/units/dragon.json`). Life bar and click area go up to it.
