# Axe Woman, clips (T609, T612, T614, T700)

Art step 8, on the shared skeleton plus `weapon_r` (axe), `weapon_l` (standard), six bones for the banner and three for the half
cape. The scripts come from the Dwarf Hero (T588), whose notes hold here too: `../../dwarf-hero/animation/README.md`. The files are in
the Hub under `animation/*`. All clips are in place, 24 fps.

```
blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <rig v004 dir> <out dir> [<clip> ...]
blender -b --factory-startup --python-exit-code 1 -P export.py     -- <out dir>
blender -b --factory-startup --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_AxeWoman_*.fbx
blender -b <out dir>/axe-woman-clips.blend -P render.py -- <renders dir> <clip> -90,30 -45,30 45,30      # Convert: 0,30 -45,30 45,30
python3 film.py <out dir> <renders dir> [<clip> ...]
```

| Clip | WBC2 sheet | What it does |
| --- | --- | --- |
| Idle | `f`, frame 1 | Standard on the ground, the axe hanging at her side. Loop of 72 frames. |
| Walk | `w` | Captured motion, loop of 24 frames, 72 cm/s. |
| Run | none | Captured motion, loop of 18 frames, 417 cm/s: plays at 1.01 for the 421 cm/s of the match. |
| Attack | `f` | Captured one-handed blow over the shoulder, the standard planted. 43 frames, `hit`: frame 24. |
| Convert | `c` | Loop of 72 frames while she converts (T614), the keys of the Dwarf Hero (T608): lifts the standard, leans it 40 degrees over her head to her right, sweeps it to her left and plants it again. The top reaches 2.89 m. The legs stay. |
| Death | `d` | Both pieces leave her hands, she drops on her knees and falls on her face. 52 frames, hold the last. |

- `LEG`, `ANKLE`, `BALL` and `DROP` in `make_clips.py` are measured on her. Play Walk and Run at
  `speed / strideMetres * seconds` (`clips.json`) or the feet slide.
- The standard leans outward so that the banner leaves her face free; in the wind-up of Attack it still hides it from the front left.
- `cape_sim.py`: the half cape as three hinged pieces with two angles each, moved by weight, wind and her body and stopped by the coat.
  It is baked into the clips, so Unreal needs no cloth simulation.
- `verify.py` differs from the Dwarf Hero's in the limits of Death (highest point under 0.56 m, not 0.52, without the cape) and in the
  checks of the cape (how much is inside her, and no jumps).
- The WBC2 reference is the Dwarf Hero's unit, ADHX: she has none of her own. `-vs-wbc2` films hold WBC2 art: media folder only, never git.
- T700: all six again on the new body. Points of the cape inside her: 12% more than in the T-pose allowed, 10 before (Attack, frame 4: not to be seen).
- In Unreal: `unreal/units/dwarf-hero-axe-woman.json`; play with `?Body=axe-woman` or the layout "The Axe Woman".
