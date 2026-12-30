---
id: T691
title: Totem of the Orcs, from the approved views to the Unreal game
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T691-totem-do-everything
depends_on: [T633, T666, T667]
area: [art, gameplay]
scope: [content/art/orcs/totem/**, content/art/shared-parts.json, art/models/orcs/buildings/**, art/concepts/orcs/buildings/totem/**, content/ui/pictures/**, unreal/**, tasks/T691-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Totem, all that is left: stages, 3D, animation, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/totem`.

## Decisions

- One solid written by script with the kit of the Orcs (`art/models/orcs/buildings/totem.py`), as every Orc building: sides, stages, light
  model and work come from one place and cannot disagree. Only the skull is a model of its own.
- 6 x 5 x 12 m in the model, half of it in the match (`art/pipeline/styles/orcs.md`).
- Six horns at the foot, as `wbc2-details.md` and the approved sheet have them. The approved sides (`views/body` v001) show only four and hide
  the one at the front; the sheet decides.

## Reuse list

| Part | Proposal | From |
|---|---|---|
| Six horns at the foot, spikes of the neck | reuse | `kit.horn`, picture `horn` |
| Post | adapt | `kit.log` made thick, with cracks cut in; picture `wornlog` or `log` |
| Rope round the neck and round each spike | reuse | `kit.rope`, picture `rope` |
| Blue band | reuse | picture `blue` of the kit on a ring round the post |
| Stones, earth at the foot | reuse | `kit.stone`, `kit.heap` |
| Ogre skull: round high brain case, brow, open eye holes with a small ember, two rows of large teeth, long pointed chin | new, one Tripo model | `orcs/titan-orc model/standard@v002` has a skull with a low brain case, two horns, ears of bone, filled eyes, one row of teeth and no lower jaw or chin; made to be seen at 0.4 m, here it is 3.9 m high. The beast skulls of the kit (`skull.npz`, `ox_skull.npz`) are of an ox |
| Scaffold, crane, stock, work, export, film | reuse | `kit/site_orcs.py`, `art/models/humans/buildings/` |
| What a destroyed Totem leaves | reuse | `kit/ruin.py` with the same pieces |

## Done and next

