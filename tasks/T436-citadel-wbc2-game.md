---
id: T436
title: The clay Citadel (Original, WBC2) in the match - upgrades piece by piece, pictures for the owner
status: review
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

- [x] `Hud.Screen.Upgrade` failed before the import and passes after it, with all other `Warlords` tests.
- [x] The shader is the approved movement (`verify_site_move.py`), levels 1 to 5.
- [x] Pictures and films of a real match.
- [x] Built, imported and tested in the primary checkout.

## Implementer report

- In the game already and not imported again: the five looks, the work of level 1, the choice by level and style (T419).
- New: `SM_Citadel2Wbc2Raise` to `SM_Citadel5Wbc2Raise`, 36,925 to 55,967 triangles in all, at most 24,251 at once, only while
  a level is raised. They use the pictures that are there: two or three materials, no new texture.
- The shader is within 0.42 mm of `going_up.py` and `upgrades.py` at 300 moments for each level, every piece at its hour.
- `Hud.Screen.Upgrade` asks by key and by button for levels 2 to 5: progress seen, cancelled by Delete and by a click on the
  queue, paid back, back piece by piece, asked for again meanwhile, the new level at the end. It failed before the import.
  It also found that a finished level looked for a moment like the one after it; mended (`UWarBuildings::Work`).
- In a match (L_Match, no computer playing): level 1 by keys and a true click; levels 2 to 5 by U and by true clicks.
- All 169 `Warlords` tests pass in the worktree.
- Primary checkout: assets copied from the worktree, built; 156 of 157 `Warlords.Game` tests passed in one run. `Computer.Match`
  was marked as failed for an error of the editor's MCP socket (port 8000) logged during it; run alone it passes. A match
  there raised levels 4 and 5 too. All 322 Hub tests pass.
- Open: during the work the crane, the clay and the stock stand outside the cells of the Citadel, as at level 1; units walk
  through them, and they may overlap a building close by. No Smiths work on it. No level needs to be made again.

## Review

Self-review by Claude; no independent reviewer ran.
