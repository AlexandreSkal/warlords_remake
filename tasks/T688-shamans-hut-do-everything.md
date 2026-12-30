---
id: T688
title: Shaman's Hut of the Orcs, from the four sides to the Unreal game
status: in_progress
implementer: claude
reviewer: owner
branch: claude/T688-shamans-hut-do-everything
depends_on: [T633, T666, T667]
area: [art, gameplay]
scope: [content/art/orcs/shamans-hut/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/**, unreal/scripts/**, unreal/NOTES.md, tasks/T688-*, PROGRESS.md]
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
- Size: 14 x 10 x 11 m in the model (`art/pipeline/styles/orcs.md`), half of it in the match.
- `views/body` v001 is drawn again: both its sides are mirrored (known fault in `styles/orcs.md`).

## Reuse list (before any model)

`art-cli.js step` gives no `REUSE` line. Looked for: horn tusk cauldron kettle vat bowl crank wheel flag banner cloth door window rope straw.

| Part | Proposal | From |
|---|---|---|
| Mud brick, straw, horn, bone, raw wood, rope, iron, blue: materials | reuse | sheet of the kit, `art/models/orcs/buildings/kit/textures.py` (Orchold) |
| Horns (great horn, two at the door, two lying) | reuse | `kit.horn`, the horn of the Orchold |
| Straw roof | reuse, with ropes added | `kit.straw_cone`, the turrets of the Orchold 5 |
| Beam ends, legs of the kettle, rope at the joints | reuse | `kit.log`, `kit.rope` |
| Scaffold, crane, stock, hours, export, film | reuse | `kit/site_orcs.py`, `art/models/humans/buildings/` |
| What a destroyed hut leaves | reuse | `unreal/scripts/blender/make_rubble.py` |
| Round battered wall of mud brick | new by script | `kit.masonry` is straight; no round wall exists |
| Vat, kettle, pipe, crank, tusks on the band | new by script | no cauldron, kettle or bowl model exists; no credits |
| Brew with green foam | new material by script | nothing like it in the kit |
| Door with bone bars, iron window, path of flat stones, torn flag | new by script | `kit.leaf` is a flat drawing with iron bands: here the bars are bone |

## Done and next

