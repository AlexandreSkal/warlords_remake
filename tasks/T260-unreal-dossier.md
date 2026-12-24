---
id: T260
title: Dossier on the game in Unreal: how it works, how far it scales, what to fix
status: review
implementer: claude
reviewer: claude
branch: claude/T260-unreal-dossier
depends_on: []
area: [docs, simulation, infra]
scope: [content/knowledge/unreal-engine-dossier.md, unreal/scripts/time_battle.sh, unreal/scripts/time_battle_table.py, unreal/scripts/ue/time_battle.py, unreal/NOTES.md, tasks/T260-unreal-dossier.md, PROGRESS.md]
validation: [manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on: owner
owner_action: Read the dossier in the Hub and answer its five decisions.
---

## Goal

Owner, 2026-12-24: as an agent working beside the others, study the whole logic
and development flow of the game in Unreal Engine 5.9, research good practice
and how RTS games are built (Age of Empires II DE, Age of Empires IV,
StarCraft II, Warlords Battlecry 2, War for Westeros), review everything our
game has that may load or slow it, judge our standards such as triangles per
unit to say how many units a map can hold, and write a full dossier with
likely faults and suggestions for improvement and performance. The owner has
no experience with Unreal.

## Context

- The game: `unreal/WarlordsSpike/Source/WarlordsSpike/` (`Game/` and the
  `RTS*` files), `unreal/NOTES.md`, `content/art/unit-standard.json`.
- Other sessions work on T257 (computer player) and T259 (walking speed) at
  the same time, one with an editor open: this task changes no game code.

## Scope

A knowledge page for the Hub, a repeatable measurement of a battle, and notes.
No change to game code, content values or settings.

## Requirements

1. Read all the game code in Unreal and its settings; name what costs.
2. Measure real battles of growing size, with a script anyone can run again.
3. Research the reference games and Unreal practice, with sources.
4. Write the dossier in plain words for someone new to Unreal.

## Acceptance checks

- [x] `unreal/scripts/time_battle.sh <dir> 50 100 200 400` runs and prints a table.
- [x] The dossier is a page of the Hub (`/knowledge/unreal-engine-dossier`).
- [ ] The owner has read it and answered its decisions.

## Implementer report

Changed files: `content/knowledge/unreal-engine-dossier.md` (the dossier),
`unreal/scripts/time_battle.sh`, `unreal/scripts/time_battle_table.py`,
`unreal/scripts/ue/time_battle.py` (the measurement), `unreal/NOTES.md`
(section "Battle timing"), `PROGRESS.md`, this file. No game code changed.

Checks run:

- Editor module built in this worktree: succeeded.
- `time_battle.sh` with 50, 100, 200, 400 a side, then 800 and 1,600 units in
  total, and 400 units with a close view, with the shadow cache on and without
  Lumen: every run ended with "LOOK DONE". Results (ms a frame, mean / worst
  5%, walking to meet): 100 units 8.5 / 9.5; 200: 9.7 / 12.7; 400: 11.3 to
  15.0; 800: 18.2 / 26.2; 1,600: 31.8 / 43.6. Empty map 8.1.
- The machine was shared with the editor of another session (T257), so the
  numbers are upper bounds and differences below 3 ms mean nothing.
- Code references and source links of the dossier checked against the files
  and the pages read.

Not done: no server-and-client run (network traffic is still unmeasured), no
packaged build, no run on a quiet machine. The dossier lists them as next work.

## Review

No independent reviewer ran. Claude wrote and checked this alone, with
`critic-architecture` as a checklist.
