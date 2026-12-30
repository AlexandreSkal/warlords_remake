---
id: T684
title: Battleyard of the Orcs, from the approved sides to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T684-battleyard-do-everything
depends_on: [T633, T665, T667]
area: [art, gameplay]
scope: [content/art/orcs/battleyard/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/battleyard/**, art/models/humans/buildings/show.py, content/art/shared-parts.json, content/ui/pictures/**, art/concepts/ui/card-style/**, unreal/NOTES.md, tasks/T684-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

"Do everything" of the Hub (owner, 2026-12-30) for `orcs/battleyard`: construction stages, 3D, animation, Unreal, picture, VFX. Each result
approved by a new `art-reviewer`.

## Decisions

- A solid by script with the kit of the Orc buildings (T667), no Tripo: `art/models/orcs/buildings/battleyard.py`. So stages, light model and work
  share every wall, and no credit is spent.
- The owner approved `concept/character` and `views/body` (2026-12-30) and marked these steps; neither is made again. The two do not agree on the
  windows at the end of the yard (sheet: none, three on each long side; side views: two). The sheet counts (`art/pipeline/styles/orcs.md`).
- It stands turned by 35 degrees on its plot, tower at the front left, yard to the back right: so do WBC2, the approved battle picture and the
  footprint of 8 x 7 cells, whose corners are free.

## Reuse list

| Part | Proposal | From |
|---|---|---|
| Brick, earth, stone, log, iron, blue, bone and horn pictures | reuse | kit of the Orc buildings (T667) |
| Straight brick walls, logs, horns, stones, windows, arch, scaffold, crane, stock | reuse | `kit/kit.py`, `kit/site_orcs.py` |
| Red rope; brick smeared with pale clay | adapt | the rope and brick pictures of the kit, coloured: `redrope`, `daub` in `kit/textures.py` |
| Round tower wall with a doorway | new by script | the kit has only `turned`, without courses or inside; `kit/round.py` |
| Straw dome with ropes | new by script, picture reused | `straw_cone` of the kit is a pointed cone for the turrets of the Orchold 5; this one is a shaggy dome |
| Knob of bone on each crossing, squared log ends | new by script | nothing like them in `art-cli.js parts bone knob tusk` |
| Plank door with two iron bands and ring | new by script | the drawn `archdoor` of the kit is dark with a horn for a handle; the sheet shows light planks and an iron ring |
| What a destroyed one leaves | new by script | `make_rubble.py` gave loose shards; `ruin()` in `battleyard.py`, from the same pieces (`kit/ruin.py`) |

No Tripo run, no credits.

## Done and next

| Part | State |
|---|---|
| Solid, work, ruin, checks | done: 12,897 triangles (limit 15,000), ruin 6,049 |
| Construction stages | v003 approved by the reviewer. v001 refused (cut wall tops looked like clay), v002 (walls grew without their windows) |
| 3D | v002 approved by the reviewer |
| Construction film | v002 approved. v001 refused: brick over the empty doorway before the arch, bank without an inner side |
| Unreal | in the primary as `BP_Battleyard`; `model/assembled` v002 approved by the reviewer. v001 refused: 11 cm past its plot (`Buildings.Works` red); moved to its middle (`TO`), logs of the grid 14 cm longer so that no rope comes through their ends. The step `game` waits for the owner |
| Card | v001 approved by the reviewer, in the game (`content/ui/pictures/battleyard.png`) |
| VFX | none: it has no attack and no spells |

## Open for the owner

- Placed without a turn the yard runs to the right on the screen; WBC2 and the concept show it going to the back right. One eighth of a turn
  against the clock (key R before placing, 7 times) gives that look. To make it the default the plot in `content/balance/buildings/orcs.json`
  would need another shape (long and narrow along the grid in place of 8 x 7 with free corners): rules, so not changed here.
- The step `game`: look at `model/assembled` v002.
- Small remarks of the reviewers, left as they are: brick ends on the broken walls of the ruin; the blue board is stronger than in the concept; the
  files of `model/light` v002 are from before the building moved 0.4 m on its plot.
