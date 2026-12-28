# The fire of the Dragon, concept (T581)

In the Hub as `vfx/concept` v001 of `dwarves/aadr`. The owner refused the fire of T536: artificial, and it does not fit the mouth.

## What was wrong, measured

- **The head does not point where the fire goes.** In the clip `Attack` the mouth looks 57 to 68 degrees down while the fire
  leaves (frames 18 to 32) and sweeps 24 degrees to both sides. The jet goes 19 degrees down to a target at 8 m. They are 41 degrees apart.
- The mouth moves up to 30 cm meanwhile; the game knows only one place, and the film of gas starts pale and thin before it. So a gap is seen.
- The mouth opens only 20 to 23 cm. The jet was drawn some 3 m wide soon after it.
- One soft orange cloud, wide in the air. War for Westeros (trailer of August 2026, 0:32 and 0:36, and the Steam pictures) does the opposite: thin,
  dense and straight out of the mouth, and it swells only where it strikes, into crisp billows with dark creases.

## The effect

| Moment | What is seen | Size |
| --- | --- | --- |
| 1 Breath drawn | The throat glows, some sparks at the lips | |
| 2 Birth | A thin jet between the jaws, a ragged head of flame at its front | 17 cm at the lips |
| 3 Strike | A tight knot of billows where it meets the ground | about 1.5 m |
| 4 Strongest | Billows roll forward and aside, black smoke from their tops | about 4.3 m; it hurts within 3 m around, so 6 m |
| 5 Stop | The jet tears off from the mouth, its tail flies on, the billows go dark red and turn to smoke | |
| 6 Left behind | Black earth with embers, small flames at the rim, one body that burns on | about 4.5 m |

## For the Unreal stage

1. Turn neck and head in `Attack` so that the mouth looks along the jet from frame 18 to 32: `guide.py` does it for one frame
   (`neck_02` 40 %, `head` the rest). Sweep less, or let the jet sweep with it.
2. The start of the jet is the throat (joint of `jaw`), not a point before the snout. The place by frame can be a small table made from the clip.
3. Two films of gas in place of one: a jet that is thin all the way, and a burst on the ground seen from above, with sharp billows.
   The burst is the small addition to `UWarEffects`: a new film on the kinds of card that exist.
4. A small light and glow at the mouth, one frame before the jet.

Not tried in Unreal; the pictures show the aim, and whether the billows can be so sharp is only known there.

## Files

- `guide.py`: real model with the mouth on the line of the fire, plain jet and bodies; needs `dragon-clips.blend`
  (`~/Projects/warlords-media/backups/clips-blend-2026-12-27/`, or `../../../../models/dwarves/aadr/animation/build.sh`).
- Prompts: `moment` and `battle` + `fire.txt` + `burst.txt`; `mouth` + `fire.txt`; `other-moments.txt` for 1, 2, 3, 5 and 6, edits of moment 4.
  Images, in the order named there: guide, guide without fire, approved picture, and a crop of the Steam picture of War for Westeros, only for
  how fire behaves. `burst.txt` also had an earlier try of the battle as image 5. That try and the crop are not kept.
- `make_sheet.py`: joins the moments and writes the measures on the mouth.
