---
id: T686
title: Goblin Tower of the Orcs, from the approved views to the Unreal game
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T686-goblin-tower-do-everything
depends_on: [T633, T667]
area: [art, gameplay]
scope: [content/art/orcs/goblin-tower/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/goblin-tower/**, content/ui/pictures/**, unreal/NOTES.md, tasks/T686-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Goblin Tower, all that is left: stages, 3D, animation, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/goblin-tower`.

## Decisions

- One solid written by script with the kit of the Orcs (`art/models/orcs/buildings/kit/`, T667), as every Orc building: it gives the sides, the
  stages, the light model and the work, so that they cannot disagree. No Tripo, no credits.
- Size: 8 x 8 x 15 m in the model, half of it in the match (`art/pipeline/styles/orcs.md`).
- The finished tower stands on bare feet, without stones. Earth and wedge stones of the foundation are there only during the work.

## Reuse list

| Part | Proposal | From |
|---|---|---|
| Logs, pointed tips, rope, rails | reuse | `kit.log`, `kit.rope` |
| Blue shield with the sign | adapt: a wider iron boss and a rusty rim | `kit.shield` |
| Old shield, pale and black wedges | new by script | from materials of the kit; no shield made so far looks like it |
| Beast skull | adapt: same head, its horns taken off and higher ones put on | `kit/skull.npz`, from `minotaurs/horned-skull model/staff@v001` |
| Platforms, hatch, ladder | new by script | boards and poles of the kit |
| Scaffold, crane | reuse | `kit/site_orcs.py`; the crane lifts logs here |
| Stock | adapt | logs, boards and shields in place of boulders and hides |
| What a destroyed tower leaves | reuse | `unreal/scripts/blender/make_rubble.py` |
| Whole building in high detail | the solid, no Tripo | as the Orchold and the Humans |

## Done and next
