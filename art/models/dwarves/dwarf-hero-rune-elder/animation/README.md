# Rune Elder, clips (T617, T700)

Art step 8. The six clips of the Dwarf Hero (`../../dwarf-hero/animation/README.md`) on his body, robe and rod; files in the Hub under
`animation/*`. In place, 24 fps. Commands as in `../../dwarf-hero-axe-woman/animation/README.md`, with `rune-elder.blend`.

- Run takes short quick steps (15 frames): a long one tears the robe. The robe bones are turned from the legs in every frame (`../rig/robe.py`).
- `verify.py` allows the foot 2.1 cm a frame against the ground in Run, 2.0 elsewhere.
- Play Walk and Run at `speed / strideMetres * seconds` (`clips.json`).
