---
id: T687
title: Prison of the Orcs, from the approved sides to the Unreal game
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T687-prison-do-everything
depends_on: [T633, T665, T666, T667]
area: [art, gameplay]
scope: [content/art/orcs/prison/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/**, unreal/**, content/ui/pictures/**, tasks/T687-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Prison, all that is left: construction stages, 3D, animation, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/prison`.

## Decisions

- One solid written by script, `art/models/orcs/buildings/prison.py`, with the kit of T667: finished building, stages, work and light model come
  from one place. No Tripo, no credits. The sides approved by the owner (`views/body` v001) stay; the solid follows them and the sheet.
- 14 x 13 x 14.5 m in the model, half of it in the match (`art/pipeline/styles/orcs.md`). The door is 3.4 m high: an orc of 3.7 m stoops, as they do.
- Stages at .2135 and .3315 of the work (`moments` of the design): nothing is on its way then. The cages are put together from the beam down;

## Reuse list (no Tripo model is made)

| Part | Proposal | From |
|---|---|---|
| Logs with tips and rope, beams, door posts and bars | reuse | `kit.py` `log`, `rope` |
| Horn wreath, spikes on the ground | reuse | `kit.py` `horn` |
| Boulders, clay lumps round the door | reuse | `kit.py` `stone` |
| Round brick wall with door and window, swollen clay collar, stair | new by script | the kit has only straight walls; material `brick`, `clay` |
| Four cages, chains, barred window | new by script | `parts cage chain bars` finds none; material `iron`, made rustier |
| Blue band inside | new by script | material `blue` |
| Scaffold, crane, stock, work, export, film | reuse | `site_orcs.py`, `art/models/humans/buildings/` |
| What a destroyed Prison leaves | reuse | `unreal/scripts/blender/make_rubble.py` |

## Done and next

See the end of this file.
