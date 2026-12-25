---
id: T388
title: The Dwarf Berserker in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T388-dwarf-berserker-unreal
depends_on: [T242, T371]
area: [art, gameplay]
scope: [unreal/units/dwarf-berserker.json, unreal/scripts/ue/check_hud.py, unreal/NOTES.md, unreal/WarlordsSpike/Source/**, content/art/**, tasks/T388-dwarf-berserker-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Dwarf Berserker in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step `unreal` of the Dwarf Berserker, and what the owner needs to
decide step `audit`.

## Acceptance checks

- [x] In the match by `unreal/units/dwarf-berserker.json`, with far versions and all clips, inside the standard
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Recruited by button and by key
- [x] Imported and tested in the primary checkout
- [x] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled` v002

## Implementer report

- 5,844 / 2,628 / 1,051 / 262 triangles, 503 points far away, 23 bones, one material. Audit clean.
- Speed 2 is 250 cm/s: Jog (208) plays at 1.2. He has no Sprint as the other Dwarves: above 312 cm/s, as with
  Dwarven Brew (+4 Speed), Jog would play faster than the 1.5 of the standard.
- The blow lands on frame 22 of 44 (the row was in `attack-rate.json` already).
- `check_hud.py`: `around <Unit>` puts others next to a unit, for films of a fight.

## Validation results

In the worktree: 153 tests of `Warlords.Game`, 68 of the Hub (art and unit standard). Recruited in a match with B and
with a click. Looked at: walk in a group, fight, cloth in the colour of both sides. Not looked at: his own death and
IdleClash in a match, `L_Westeros`, a large army. The two new tests cover data that was there, so they did not fail first.

In the primary checkout after the merge: imported, audit the same, 153 of 153 of `Warlords.Game`, 68 of the Hub.

## Review

Self-review by Claude; no independent reviewer ran.
