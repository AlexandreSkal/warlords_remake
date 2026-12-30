---
id: T688
title: Shaman's Hut of the Orcs, from the four sides to the Unreal game
status: done
implementer: claude
reviewer: owner
branch: claude/T688-shamans-hut-do-everything
depends_on: [T633, T666, T667]
area: [art, gameplay]
scope: [content/art/orcs/shamans-hut/**, content/art/shared-parts.json, art/models/orcs/buildings/**, art/concepts/orcs/buildings/**, unreal/scripts/**, unreal/NOTES.md, tasks/T688-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Shaman's Hut, all that is left: views, 3D, animation, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/shamans-hut`.

## Decisions

- One solid written by script with the kit of T667 (`art/models/orcs/buildings/shamans_hut.py`) gives sides, stages, light model and work,
  so they cannot disagree. No Tripo, no credits.
- Size: 14 x 10 x 11 m in the model (`art/pipeline/styles/orcs.md`), half of it in the match; the tip of the horn is at 11.6 m, the path reaches 1 m further.
- `views/body` v001 is drawn again: both its sides are mirrored (known fault in `styles/orcs.md`).

## Reuse list (before any model)

`art-cli.js step` gives no `REUSE` line. Looked for: horn tusk cauldron kettle vat bowl crank wheel flag banner cloth door window rope straw.

| Part | Proposal | From |
|---|---|---|
| Mud brick, straw, horn, bone, raw wood, planks, stone, earth, clay, embers, rope, iron: materials | reuse | sheet of the kit, `kit/textures.py` |
| Two horns at the door, two lying | reuse | `kit.horn`, the horn of the Orchold |
| Great horn | adapt | `kit.horn` ends in a sharp point; `blunt` gives it the worn round tip of the concept |
| Straw roof | reuse | `round.straw_dome` of the Battleyard (new option `hug`: tufts lie along this flat roof; the default is as before), with the tiers of this roof and without its red ropes: here they are thin and brown (`styles/orcs.md`) |
| Ropes round straw, horn and rafters | reuse | `round.ring_tube` of the Battleyard; the brown one is the same rope tinted, `brownrope` |
| Earth at the foot, posts and rafters of the work | reuse | `kit.heap`, `kit.log`, `kit.tube` |
| Beam ends, legs of the kettle, rope at the joints | reuse | `kit.log`, `kit.rope` |
| Iron band, bowl, blue rim, neck, rivets, bubbles | reuse | `turned` with profiles of their own |
| Scaffold, crane, stock, hours, export, film | reuse | `kit/site_orcs.py` (now also bricks in the stock), `art/models/humans/buildings/` |
| What a destroyed hut leaves | new by script | `make_rubble.py` gave only loose shards, as with the other Orc buildings; `ruin()` in `shamans_hut.py` with `kit/ruin.py`, 4,925 triangles |
| Wall of hut and vat | new by script, `kit/shaped.py` | `round.round_wall` of the Battleyard is only circular and has one gap that starts at the ground; this wall is nearly square at the foot and round above, and has a door, two windows and two fire holes above the ground |
| Pipe, crank, tusks on the band | new by script | a few tubes. The crank of the Gobshooter is a winch inside a machine, none stands free |
| Brew with green foam, cloth, chipped paint | new materials by script | nothing like them on the sheet |
| Clay rim of the vat, clay arch of the door, iron clamps, charm of small bones | new by script | `shaped.loop` for the rim: `ring_tube` lays its picture along the ring as a rope, here the bricks stand across it. Arch: `tube` along the opening. Clamps: six flat faces each |
| Door with bone bars, iron windows, fire holes with embers, path of flat stones, torn flag | new by script | `plankdoor` and `archdoor` have iron bands painted on: here the bars are bone. `kit.opening` stands upright with a wooden lintel; these lean with the wall and have plates. `kit.stone` makes boulders, no loose cloth exists |

Compared after the fix below, faces with their places on the shared sheet: Orchold levels 1 to 5 and the Battleyard come out the same as in main.
Three reuse checks were refused. The marks were right in the third; it refused the place of `void` on the shared sheet (now back where main has it,
`cloth` moved) and missing rows (added). `ember` is 256 px instead of 512: only this hut uses it among the buildings merged so far.

## Done and next

- Views: body v002 and v003 refused by the reviewer (horn picture, pipe, flag, no holes in the wall; then kettle in the vat, window frames off the wall, logs through the wall). body v004 and stages v003 answer them.
- Stages: `concept/stage-1`, `concept/stage-2`, `views/stage-1`, `views/stage-2` v003 approved by the reviewer.
- **`views/body` v004 refused: the second failed new version, so it stopped here for the owner.** With it wait 3D, animation, Unreal and
  `model/assembled`, all made from the finished building. Findings, answered by v005:
  1. Hole in the crown: the horn and its ropes stand off the middle of the last tier of straw, about 0.26 m2 open at the left, ground seen through
     it from the game camera. Centre the last tier on the horn (`at(t)`) or add a collar of straw; look from above.
  2. The straw reads as bark or shingles: finer, more golden fibres, soft edges on the dark tufts, a frayed eave. It is `straw` of the kit, which
     the Battleyard uses too.
  Remarks: worn blue on the horn hardly seen from the front; loose blue slivers at the flag; blue cleaner than #2F5FA8; log over the doorway a stub
  and bricks used up too early in stage 2.
- **v005 (owner, 2026-12-30: "pode fazer as correções")** answers both: the straw closes round the foot of the horn (28,188 rays from above and from
  eight sides, 4 fall through), and the roof has `round.thatch`, thin loose bundles after those of the Hovel, with a picture of its own, `thatch`.
  Worn blue now seen from the front; no loose slivers at the flag. Light model 11,443 triangles; back faces 33 of 81,703 rays; scaffold touches nothing.
  `straw` of the kit is as it was, so Orchold, Battleyard, Beast Pit, Goblin Tower, Prison and Hovel come out the same as before. `ember` is 128 x 64 px
  now (only this hut uses it) and gave its place to `thatch`.
- v005 read by a new reviewer as advice (the permission of the run is over, nothing approved): pass. It found an old gap beside the shoulders of the
  door arch, seen only from corners: closed with brick after v005; the front changes by 0.09 %. Remarks left: soot at the back ends in hard blocks,
  straw a little yellower than the concept, blue cleaner than #2F5FA8, brick browner than in the stages v003.
- After v004 the crank and the side horn became 14 and 13 cm shorter, to stay on the plot; no picture of that is published.
- `footprint.over` of the hut in `content/balance` (front 0.6, back 0.1 cells): path and vat reach past the 5 cells.
- Game: `WarBuildingLook::AssetName` drops the apostrophe, so the model will be `/Game/Warlords/ShamansHut/BP_ShamansHut`.
- Card: `picture/card` v001 painted, passed by the reviewer and in the game (WBC2 view, night of the buildings). Remark: the blue flag leans to violet.
- VFX: nothing to make; the hut does not attack and casts nothing. The green steam belongs to the building.
- Tripo: no credit spent.
- Checked in the primary checkout after the merge: `Warlords.Game.Buildings` and `Warlords.Game.Orcs` (20 tests) pass, Hub 414 of 414.
- **`views/body` v005 approved by the owner in the chat (2026-12-30: "aprovado, pode seguir com o 3D até o jogo").** Made after it, none of it read by a reviewer:
  - `model/body`, `model/light` (11,438 triangles, limit 15,000), `model/stage-1`, `model/stage-2`, `animation/construction`, all v001. `verify_move.py`: worst 0.02 mm.
  - Unreal: `/Game/Warlords/ShamansHut/BP_ShamansHut`, 11,438 / 5,719 / 2,059 triangles by distance, work by `Progress`, green steam, colour of the side, its own ruin.
  - `model/assembled` v001: match, stages, ruin, red side and film. Tests `Warlords.Game.Buildings` 42 and `Warlords.Game.Orcs` 20 pass with the model in place.
  - The other Orc buildings in the game show the places of the present sheet (UVs of their FBX looked up), so none had to be exported again.
- When filming a match, keep clear of `WarPlainBuilding`: the grey boxes that stand for buildings without art, put near the start at another place in each match.
- Left: the owner looks at `model/assembled` and marks the step `game`.

Approved by the owner in chat, 2026-12-30.
