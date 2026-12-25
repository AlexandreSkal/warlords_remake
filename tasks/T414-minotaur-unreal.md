---
id: T414
title: The Minotaur in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T414-minotaur-unreal
depends_on: [T312, T371]
area: [art, gameplay]
scope: [unreal/units/minotaur.json, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, content/art/**, content/mechanics/attack-rate.json, art/models/minotaurs/minotaur/rig/README.md, tasks/T414-minotaur-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Minotaur in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step `unreal` of the Minotaur, and the pictures for `audit`.

## Acceptance checks

- [x] `BP_MinotaurUnit` inside the standard: 5,996 / 2,698 / 1,079 / 269 triangles, 464 points far away, 30 bones, one material
- [x] Audit without warnings; `content/art/unreal-units.json` committed
- [x] Selected with a click and ordered with a click in a match; the blow lands on frame 20 of 44
- [x] Pictures and a film of a match in the Hub, in review
- [x] Imported and tested in the primary checkout
- [ ] Owner approves `model/assembled` v002

## Notes

- The clips blend was not kept: made again with `make_clips.py` from `rig/body` v001. First, middle and last frame of each clip
  equal the approved FBX.
- Speed 9 is 444 cm/s: Run (428) plays at 1.04. Walk (121) is for when he is slowed.
- `capsule` 50 x 105 cm: he is 2.10 m tall and wider than a dwarf.
- No building trains him: neither Minotaurs nor Barbarians have buildings in the game. So there is no button or key to test yet.

## Validation results

In the worktree: the new line of `Combat.Rules.Missile` failed without the row in `attack-rate.json` and passes with it; 22 of 22
of `Warlords.Game.Combat`. Looked at: standing, run in a group, blow, cloth in the colour of both sides, far view.

In the primary checkout after the merge: imported, 153 of 153 of `Warlords.Game`, audit the same units. 106 Hub tests (art, standard,
mechanics, balance). Not looked at: IdleSwing and a clear view of his death in a match, `L_Westeros`, a large army.

## Review

Self-review by Claude; no independent reviewer ran.
