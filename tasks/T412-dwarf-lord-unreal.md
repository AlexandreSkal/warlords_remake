---
id: T412
title: The Dwarf Lord in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T412-dwarf-lord-unreal
depends_on: [T219, T230, T324]
area: [art, gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, content/art/unreal-units.json, content/art/dwarves/dwarf-lord/**, tasks/T412-dwarf-lord-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Dwarf Lord in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step `unreal` of the Dwarf Lord, and what the owner needs to
decide step `audit`.

## Context

He was in the game already: imported in T230, with the Sprint of T324, in `art` of the standard and in the audit.
So nothing is imported again. Missing were the test of his recruitment by key and by click, and the pictures of a match.

## Acceptance checks

- [x] In the match by `unreal/units/dwarf-lord.json`, with far versions and all clips, inside the standard
- [x] Audit without a warning
- [x] Recruited by button and by key
- [x] Tested in the primary checkout
- [x] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled` v002

## Implementer report

- In the game since T230: 5,991 triangles, 4 versions by distance, 537 points far away, 24 bones, one material.
  Jog 208 and Sprint 385 cm/s; Speed 4 is 333 cm/s, so the Sprint plays at 0.87. Not imported again: his files in
  `Content/` were the same, byte by byte, in this worktree and in the primary checkout, but the Blueprint, which was
  copied from the primary.
- New: `Hud.Screen.Produce` trains him from a Citadel of level 5 by L and by a click. It covers what worked already,
  so it did not fail first.
- `model/assembled` v002 (VA02): `in-game.png`, `in-match.png`, `in-game-close.png`, `in-game.mp4` (13 s).
- Seen in the film, not his model: a red Berserker and a red Lord stand still for some seconds while others fight
  two or three metres away. Both were put there by the console (`bring`). Cause not looked for.
- A first run of this task stopped after the test was written; this one went on from it.

## Validation results

In the worktree, before main was merged again: 153 of 153 of `Warlords.Game`, in three parts (Hud 21, Computer 34, the
rest 98). 68 of 68 of the Hub (art and unit standard). Audit of 11 units: only its date changed. In a match: three
recruited, two by L and one by a click; run in a group, blows. Not looked at in a match: IdleLean, Death.

In the primary checkout, merged with T419 to T425: built, 156 of 156 of `Warlords.Game` (Hud 21, Computer 34, the rest
101). The pictures were taken before T420 made the buildings 0.62 times as large: towers look larger than in the game now.

## Review

Self-review by Claude; no independent reviewer ran.
