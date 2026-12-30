---
id: T658
title: Barbarian, Reaver and Thrall in the Unreal game
status: review
implementer: claude
reviewer: codex
branch: claude/T658-barbarians-into-unreal
depends_on: [T643, T648]
area: [art, gameplay]
scope: [content/art/barbarians/**, content/art/unit-standard.json, content/art/unreal-units.json, content/effects/**, content/mechanics/attack-rate.json, unreal/**, tasks/T648-*, tasks/T658-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the three units in the game on their art pages and approve model/assembled v002
---

## Goal

Owner, 2026-12-30 (chat): "aprovado tudo, pode levar as três para o Unreal". All clips of T648 and the rig of the Barbarian are approved with it.

## Implementer report

- `unreal/units/{barbarian,reaver,thrall}.json`: imported, drawn on the GPU, audited: 5,950, 5,835 and 5,831 triangles, no warning.
- Blows land with the clips (`attack-rate`, table `contact`): frame 23 of 43, 28 of 55, 21 of 44. The test `Barbarians.Blows` failed before and passes after.
- The Barbarian throws a spear of his own shape, 1.93 m (`SM_FxSpear`, `make_arrows.py`), and no longer the bolt of a machine.
- Seen in matches on L_Match: throw, death, leap, punch, and the roar while the Reaver converts an Armory (Ctrl+C).
- No building trains them yet: the Barbarians have no buildings in the game. `War.Hud bring barbarian 1 X Y` puts one there.
- Missing: card pictures of the Reaver and the Thrall (the panel shows letters), voices of the three. No independent reviewer ran.
- In the primary checkout, 2026-12-30: 235 tests of `Warlords.Game` passed. Not run: `Hud.Screen.Upgrade` (Citadel), which needs 22 GB free; the PC was full
  with other sessions all morning. Run `unreal/scripts/build_and_test.sh Warlords.Game.Hud.Screen.Upgrade` when it is quiet.
