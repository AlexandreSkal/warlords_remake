# Titan of the Orcs (T676)

The rider, his gear and the standard on the stone lizard of the Basilisk (`minotaurs/basilisk`, `model/body`): one mesh, one material, 34 bones.
Frame of all scripts: metres, the lizard looks along -Y, +X is its left, 0 is the ground. The game shows him twice as large (`size` in `unreal/units/titan-orc.json`).
The heavy files are in `~/Projects/warlords-media/`, one folder for each version in the Hub.

The high body and harness v003 were refused (2026-12-30): what to mend is in `tasks/T676-*.md`, "Where it stopped". The parts between the steps are in
`~/Projects/warlords-media/art/orcs/titan-orc/work/`.

## From nothing to the game

1. `high/`: the high parts. Only the rider and one skull are from Tripo; everything else is made by script from their pictures.
   - `swatch.py` cuts iron, leather, hide and bone out of the rider, so that beast and rider wear the same things.
   - `harness.py`: saddle cloth, straps, six iron sheets laid on the skin of the lizard, and the bone grip.
   - `make_standard.py`, `set_skull.py`: poles, cords, banner and the two skulls.
   - `seat.py`: seats the rider out of the T-pose, lets the skirt fall, closes what Tripo never saw (shoulders under the plates, flanks, breeches), and writes
     `seated.npz`: how much each point follows each bone of the rider.
   - `put.py`: where each part goes. The light model reads the same table.
2. `light/make_light.py -- <high> <out> 2048`: one mesh under 6000 triangles, baked from the high parts. 4.1 GB.
3. `rig/rig.py`, then `rig/verify.py`: bones and weights; the lizard has the skeleton of the Basilisk.
4. `animation/make_clips.py`, then `animation/verify.py`: the clips of the lizard are those of the Basilisk, the rider and the standard answer to them.
   `film.py` of the Basilisk films them.

A new part or a change in `high/` needs all the steps after it.
