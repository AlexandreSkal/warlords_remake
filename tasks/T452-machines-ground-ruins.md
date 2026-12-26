---
id: T452
title: The Battering Ram leans with the ground, and a destroyed building leaves its own broken walls
status: review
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
waiting_on: owner
owner_action: Look at model/assembled v003 (VA03) of the Battering Ram in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner, from the Hub, on `model/assembled` VA02 of the Battering Ram (2026-12-26): "Ao andar no solo a maquina nao contorna bem o solo
conseguimos corrrigir isso? E a base ao receber o dano no video mudou para um wuadrado estranho."

- Every unit was drawn upright, so a machine 4 m long had its front wheels in the ground and its rear wheels in the air.
- The square was the stand-in for the rubble of a destroyed building: flat dark boxes over its footprint.

## Acceptance checks

- [x] A machine leans with the ground under its wheels, moving and standing; men stay upright
- [x] The wreck lies on the slope too
- [x] A destroyed building comes down in dust and leaves its own broken walls; no boxes, for stand-ins neither
- [x] Tests, in the worktree and in the primary checkout
- [x] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled`; then mark `audit`

## Implementer report

- `URTSUnitRenderer::Lean` finds the ground under each wheel (`wheel.at` of the unit file) and lays the machine on the plane that
  fits best, eased, at most 35 degrees. The Ram and the Ballista have it; who has no `at` stays upright. Only the look tilts.
- `AWarRuins` copies the building as it stood, sinks it in dust in 1.7 s and leaves `SM_<Name>Rubble`, cut out of its own model by
  `make_rubble.py`. Made for the Armory, Tower, Foundry and all Citadels. Stand-ins leave the rubble of the Armory.
- Found by `Buildings.Way`: the falling copy got its mesh before its collision was off and kept the ground blocked for units. Fixed.
- Seen in a match: the Ram climbing a ramp of 13 degrees and standing across it, the Armory coming down, the Ballista on the slope and
  its wreck. Not seen in a match: the wreck of the Ram on a slope (same code), the rubble of the Tower, Foundry and Citadels.
- Tests: the suites of `Warlords` pass, in parts, in the worktree and in the primary checkout, where the rubble was imported.
  Not run: `Hud.Screen.Upgrade`, which takes more than 20 GB of memory (T444). Frame time was not measured.
- Hub: 315 of 316 pass in the worktree; `send.test.js` needs the package `sharp`, not installed there, and passes in the primary.

## Review

No independent reviewer ran.
