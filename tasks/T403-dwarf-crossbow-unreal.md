---
id: T403
title: The Dwarf Crossbow in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T403-dwarf-crossbow-unreal
depends_on: [T215, T230, T324]
area: [art, gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, content/art/unreal-units.json, content/art/dwarves/dwarf-crossbow/**, tasks/T403-dwarf-crossbow-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VB02) of the Dwarf Crossbow in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step `unreal` of the Dwarf Crossbow, and what the owner needs to
decide step `audit`.

## Context

He was in the game already: imported in T230, with the Sprint of T324, in `art` of the standard and in the audit.
So nothing is imported again. Missing were the test of his recruitment by key and by click, and the pictures of a match.

## Acceptance checks

- [x] In the match by `unreal/units/dwarf-crossbow.json`, with far versions and all clips, inside the standard
- [x] Audit without a warning
- [x] Recruited by button and by key
- [x] Tested in the primary checkout
- [x] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled` v002

## Implementer report

- In the game since T230: 5,978 triangles, 4 versions by distance, 563 points far away, 23 bones, one material.
  Jog 207 and Sprint 361 cm/s; Speed 4 is 333 cm/s, so the Sprint plays at 0.92. Not imported again.
- New: `Hud.Screen.Produce` trains him by C and by a click. It covers what worked already, so it did not fail first.
- `model/assembled` v002 (VB02): `in-game.png`, `in-match.png`, `in-game-close.png`, `in-game.mp4` (13 s).
- Seen: the quiver rises above the hat, so from the front its light opening looks like a knob on the hat. For the owner to judge.

## Validation results

In the worktree: 152 of 153 of `Warlords.Game`, and 68 of 68 of the Hub (art and unit standard). `Computer.Match` failed:
two computers did not end their match in 5400 s (22 soldiers against 0). Alone it passed 2 of 2.
Only a test changed here, and `unreal/NOTES.md` (T325) tells that this test differs from run to run. In a match: five recruited, three by C and two by click;
run in a group, attack with bolts. Audit: only its date changed. Not looked at in a match: his death and IdleInspect.

In the primary checkout after the merge: built, 153 of 153 of `Warlords.Game`.

## Review

Self-review by Claude; no independent reviewer ran.
