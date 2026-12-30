---
id: T688
title: Shaman's Hut of the Orcs, from the four sides to the Unreal game
status: in_progress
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
| Mud brick, straw, horn, bone, raw wood, rope, iron, blue: materials | reuse | sheet of the kit, `art/models/orcs/buildings/kit/textures.py` (Orchold) |
| Two horns at the door, two lying | reuse | `kit.horn`, the horn of the Orchold |
| Great horn | adapt | `kit.horn` ends in a sharp point; `blunt` gives it the worn round tip of the concept |
| Straw roof | adapt | `kit.straw_cone`, the turrets of the Orchold 5; `torn` adds loose strands and an hour for each ring |
| Beam ends, legs of the kettle, rope at the joints | reuse | `kit.log`, `kit.rope` |
| Iron band, bowl, blue rim, neck, rivets, bubbles | reuse | `turned` with profiles of their own |
| Scaffold, crane, stock, hours, export, film | reuse | `kit/site_orcs.py` (now also bricks in the stock), `art/models/humans/buildings/` |
| What a destroyed hut leaves | reuse | `unreal/scripts/blender/make_rubble.py` |
| Wall of hut and vat | new by script, `kit/shaped.py` | the round turret of the Orchold 5 (`turned` in brick) is one closed cylinder: this wall is nearly square at the foot and round above, bulges, goes up in courses and has holes for door and windows |
| Pipe, crank, tusks on the band | new by script, `kit/shaped.py` | no cauldron, kettle or bowl model exists; winches of the Dwarves are machines of another race |
| Brew with green foam, cloth, chipped paint | new materials by script | nothing like them on the sheet |
| Door with bone bars, iron windows, path of flat stones, torn flag | new by script | `plankdoor` and `archdoor` have iron bands painted on: here the bars are bone. `kit.stone` makes boulders, no loose cloth exists |

The Orchold comes out the same with the changed kit (points and places on the picture of levels 1, 3 and 5 compared).

## Done and next

