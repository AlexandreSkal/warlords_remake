# Motion capture sources (T182)

Small files made by `art/pipeline/tools/mocap.py` from free libraries. They
hold world turns from the shared T-pose and travel in leg lengths, so any unit
on `skeletons/humanoid.json` can use them (see the Dwarf Infantry's
`animation/make_clips.py`).

| File | Source | License |
| --- | --- | --- |
| `heavyset-walk.json` | 100STYLE, `Heavyset_FW`, frames 566-7086 | CC BY 4.0 |
| `swing-shoulders-walk.json` | 100STYLE, `SwingShoulders_FW`, frames 416-7683 | CC BY 4.0 |
| `overhand-throw.json` | Quaternius Universal Animation Library 2, `OverhandThrow` | CC0 1.0 |
| `lying-to-standing.json` | Quaternius Universal Animation Library 2, `LayToIdle` | CC0 1.0 |
| `fall-back.json` | Quaternius Universal Animation Library, `Death01` | CC0 1.0 |

**The game credits must name** "The 100STYLE Dataset - Ian Mason"
(https://ianxmason.github.io/100style, CC BY 4.0) and say it was changed.

- 100STYLE has 100 walking styles (Proud, Strutting, Angry, Old, March...):
  https://zenodo.org/record/8127870. The zip is 1.4 GB; single files can be
  read with HTTP ranges. `Frame_Cuts.csv` gives the useful frames.
- Quaternius 1 and 2 (90 clips, sword, shield, deaths, `LayToIdle`):
  https://opengameart.org/content/universal-animation-library
- CMU (mocap.cs.cmu.edu) may be used in sold products, but not resold as data.
- Do not use Bandai Namco's set: non-commercial, no derivatives.
