---
id: T452
title: The Battering Ram leans with the ground, and a destroyed building leaves its own broken walls
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T452-machines-ground-ruins
depends_on: [T444]
area: [art, gameplay]
scope: [unreal/units/battering-ram.json, unreal/units/ballista.json, unreal/NOTES.md, unreal/scripts/ue/gpu_units.py, unreal/scripts/ue/import_building.py, unreal/scripts/blender/make_rubble.py, unreal/WarlordsSpike/Source/WarlordsSpike/**, content/art/dwarves/asba/**, content/art/unreal-units.json, tasks/T452-machines-ground-ruins.md, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
---

## Goal

Owner, from the Hub, on `model/assembled` VA02 of the Battering Ram (2026-12-26): "Ao andar no solo a maquina nao contorna bem o solo
conseguimos corrrigir isso? E a base ao receber o dano no video mudou para um wuadrado estranho."

- Every unit was drawn upright, so a machine 4 m long had its front wheels in the ground and its rear wheels in the air.
- The square was the stand-in for the rubble of a destroyed building: flat dark boxes over its footprint.

## Acceptance checks

- [ ] A machine leans with the ground under its wheels, moving and standing; men stay upright
- [ ] The wreck lies on the slope too
- [ ] A destroyed building comes down in dust and leaves its own broken walls; no boxes, for stand-ins neither
- [ ] Tests, in the worktree and in the primary checkout
- [ ] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled`; then mark `audit`
