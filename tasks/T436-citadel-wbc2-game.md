---
id: T436
title: The clay Citadel (Original, WBC2) in the match - upgrades piece by piece, pictures for the owner
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T436-citadel-wbc2-game
depends_on: [T413, T419]
area: [art, gameplay]
scope: [unreal/**, art/models/dwarves/citadel-wbc2/**, content/art/dwarves/citadel-wbc2/**, tasks/T436-citadel-wbc2-game.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: "Look at model/assembled and model/level-2-assembled to level-5-assembled of the clay Citadel in the Hub, and approve or leave a note."
---

## Goal

Owner request from the Hub Flow (2026-12-26): step `game` of `dwarves/citadel-wbc2`, levels 1 to 5.

## Context

T419 brought in the finished look of the five levels, the work of level 1 and the choice of look by level and style. Missing:
the upgrades of T413 piece by piece, and pictures of a real match in the Hub.

## Requirements

1. The five looks are not imported again.
2. During an upgrade the match shows the approved work, as far as the queue is; cancelled, it goes back; at the end the new
   level stands. By the button of the screen and by its key.
3. `model/assembled` and `model/level-2-assembled` to `level-5-assembled`, as review.

## Acceptance checks

- [ ] `Hud.Screen.Upgrade` failed before the import and passes after it, with all other `Warlords` tests.
- [ ] The shader is the approved movement (`verify_site_move.py`), levels 1 to 5.
- [ ] Pictures and films of a real match.
- [ ] Built, imported and tested in the primary checkout.
