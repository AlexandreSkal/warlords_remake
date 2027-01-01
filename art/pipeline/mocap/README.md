# Motion capture sources (T182)

Small files made by `art/pipeline/tools/mocap.py` from free libraries. They
hold world turns from the shared T-pose and travel in leg lengths, so any unit
on `skeletons/humanoid.json` can use them (see the Dwarf Infantry's
`animation/make_clips.py`).

| File | Source | License |
| --- | --- | --- |
| `heavyset-walk.json` | 100STYLE, `Heavyset_FW`, frames 566-7086 | CC BY 4.0 |
| `swing-shoulders-walk.json` | 100STYLE, `SwingShoulders_FW`, frames 416-7683 | CC BY 4.0 |
| `proud-walk.json` | 100STYLE, `Proud_FW`, frames 497-6181 | CC BY 4.0 |
| `angry-run.json` | 100STYLE, `Angry_FR`, frames 443-3013, straightened (`mocap.py run`) | CC BY 4.0 |
| `swing-shoulders-run.json` | 100STYLE, `SwingShoulders_FR`, frames 438-4238, straightened | CC BY 4.0 |
| `long-run.json` | Quaternius Universal Animation Library, `Jog_Fwd_Loop` | CC0 1.0 |
| `overhand-throw.json` | Quaternius Universal Animation Library 2, `OverhandThrow` | CC0 1.0 |
| `one-hand-chop.json` | Quaternius Universal Animation Library 2, `TreeChopping_Loop` (a blow with one hand, feet planted) | CC0 1.0 |
| `lying-to-standing.json` | Quaternius Universal Animation Library 2, `LayToIdle` | CC0 1.0 |
| `fall-back.json` | Quaternius Universal Animation Library, `Death01` | CC0 1.0 |
| `athlete-run.json` | CMU 16_45, run (T648) | CMU, see below |
| `leaning-run.json` | CMU 16_55, run (T648) | CMU, see below |
| `easy-run.json` | CMU 35_20, run (T648) | CMU, see below |
| `slip-back.json` | CMU 90_18, falls on the back (T648) | CMU, see below |
| `big-hook.json` | Quaternius Universal Animation Library 2, `Melee_Hook` and `Melee_Hook_Rec` (T648) | CC0 1.0 |
| `fight-stand.json` | Quaternius Universal Animation Library, `Sword_Idle`, on guard with bent knees, a loop (T648) | CC0 1.0 |
| `brute-stand.json` | Quaternius Universal Animation Library 2, `Zombie_Idle_Loop`, a heavy stoop, a loop (T648) | CC0 1.0 |
| `leap-chop.json` | Quaternius Universal Animation Library 2, `Sword_Regular_C`, spins round in a leap and chops as he lands (T648) | CC0 1.0 |
| `lean-back.json` | Quaternius Universal Animation Library 2, `Idle_Shield_Break`, chest out, leaning back, arms wide (T648) | CC0 1.0 |
| `knocked-back.json` | Quaternius Universal Animation Library 2, `Hit_Knockback` (T648) | CC0 1.0 |
| `sword-combo.json` | Quaternius Universal Animation Library 2, `Sword_Regular_Combo`: thrust, cut across, step and chop (T668) | CC0 1.0 |
| `fall-on-face.json` | CMU 90_16, frames 260 to 500, rears up and falls on his face; `ground=1 cut=26,52,14 straight=1`, because the actor leapt (T668) | CMU, see below |
| `bat-swing.json` | CMU 124_07, swing of a baseball bat with both hands, frames 960 to 1220, `face=70`; the blow lands near row 14 (T727) | CMU, see below |
| `knees-then-face.json` | CMU 77_16, frames 440 to 100 backwards (`back=1`): a man who gets up from his belly, so he drops to his knees and goes over on his face (T727) | CMU, see below |
| `beast-roar.json` | CMU 55_28, frames 5500 to 6400, sinks and roars with both arms up, as a gorilla (T727) | CMU, see below |
| `big-steps-walk.json` | 100STYLE, `BigSteps_FW`, frames 311-5603, straightened (`mocap.py run`) (T727) | CC BY 4.0 |

**The game credits must name** "The 100STYLE Dataset - Ian Mason"
(https://ianxmason.github.io/100style, CC BY 4.0) and say it was changed.

- 100STYLE has 100 walking styles (Proud, Strutting, Angry, Old, March...):
  https://zenodo.org/record/8127870. The zip is 1.4 GB; single files can be
  read with HTTP ranges. `Frame_Cuts.csv` gives the useful frames.
- Quaternius 1 and 2 (90 clips, sword, shield, deaths, `LayToIdle`):
  https://opengameart.org/content/universal-animation-library
- `art/pipeline/tools/captured.py` plays these files on a unit and sets the
  soles on the ground; used by the Dwarf Infantry and the Dwarf Runner (T191).
- 100STYLE runs (`_FR`) were captured in a small room, nearly all in curves, and most
  are slow (about 1.8 leg lengths a cycle); `Angry_FR` is the fast one.
- 100STYLE heads and necks lean 18 to 45 degrees further forward than ours, because the
  rest pose of that skeleton has a straight neck. Give `head=` to `Mocap` to level them (T196).
- CMU (mocap.cs.cmu.edu) may be used in sold products, but not resold as data.
  The credits must say: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from
  NSF EIA-0196217." We read the BVH release of B. Hahne (GitHub `una-dinosauria/cmu-mocap`) with `mocap.py part <file.bvh> <first> <last> <out.json> "<credit>"`.
- Do not use Bandai Namco's set: non-commercial, no derivatives.
