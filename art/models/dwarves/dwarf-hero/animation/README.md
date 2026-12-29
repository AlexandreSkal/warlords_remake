# Dwarf Hero, clips (T588)

Art step 8, after the WBC2 unit ADHX, on the shared skeleton plus `weapon_r` (hammer), `weapon_l` (standard) and six
bones for the cloth of the standard. The files are in the Hub under `animation/*`. All clips are in place, 24 fps.

```
blender -b --factory-startup --python-exit-code 1 -P ../rig/banner.py -- <dir of rig/body v001> <rig v002 dir>
blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <rig v002 dir> <out dir> [<clip> ...]
blender -b --factory-startup --python-exit-code 1 -P export.py     -- <out dir>
blender -b --factory-startup --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_DwarfHero_*.fbx
blender -b <out dir>/dwarf-hero-clips.blend -P render.py -- <renders dir> <clip> -90,30 -45,30 45,30      # Convert: 0,30 -45,30 45,30
python3 film.py <out dir> <renders dir> [<clip> ...]
```

| Clip | WBC2 sheet | What it does |
| --- | --- | --- |
| Idle | `f`, frame 1 | Standard on the ground, the hammer hanging at his side as in the concept. Breathing and wind are ours. Loop of 72 frames. |
| Walk | `w` | Loop of 24 frames, 78 cm/s, captured motion, the standard carried upright. |
| Run | none | Loop of 18 frames, 452 cm/s, captured motion: the run of the match (421 cm/s at Speed 8, up to about 690 levelled). |
| Attack | `f` | One-handed blow over the shoulder, body and right arm from captured motion (`one-hand-chop.json`); the standard stays planted and gives with him. 43 frames, `hit`: frame 24. |
| Convert | `c` | Loop of 72 frames while he converts (T608): lifts the standard, leans it 40 degrees over his head to his right, sweeps it to his left at arm's length and plants it again. The top reaches 2.89 m. The legs stay. |
| Death | `d` | Both pieces leave his hands, he drops on his knees and falls on his face. 52 frames, hold the last. |

- The banner (`banner_sim.py`): four springs in the triangle and a chain of two links for the loose end, moved by the
  motion of the pole and by wind (`wind` of each clip: steady, gust). It is baked into the clips, so Unreal needs no cloth
  simulation; for loops it runs until the end meets the start. The ground, the hand and the pole stop it.
- The hammer is carried where it balances, 35 cm above the grip of the rig (`slide`), arm hanging, head low in front; in
  Walk and Run the arm swings with the captured one. The hold stays the same in the blow (owner, v003):
  `move` keeps the hand out at his right, so that the half metre of haft behind it passes beside his hip, and `free` gives the
  arm back to the carrying pose sooner than the body.
- Attack: `CHOP` stretches the captured blow (four frames) to seven, or the arm jumps; `arm` and `wrist` bring the hammer
  straight ahead and lower than the axe at the tree. `Sword_Attack` of the same library turns the chest 180 degrees and would tear out the standard.
- `RIDE` in `make_clips.py`: the pole follows only a fifth of the turn of the chest, or the banner sweeps over his face.
- Play Walk and Run at `speed / strideMetres * seconds` (`clips.json`) or the feet slide.
- Not made: sheet `a` (looks around) and sheet `s` (raises the hammer to cast; the game has no hero spells yet).
- The timing is ours: the duration of a WBC2 frame was not found.
- `-vs-wbc2` films hold WBC2 art: media folder only, never git.
- In Unreal (T593): Walk 81 and Run 434 cm/s as imported, so Run plays at 0.97 for his 421. A group goes at the pace of its slowest:
  beside infantry (333) Run plays at 0.77, beside siege and the Runelord (286) at 0.66 and beside Berserkers (250) at 0.58, a slow run
  under the 0.75 of the standard. The feet do not slide. A jog of about 270 cm/s would close the gap; Walk only plays under about 190.
