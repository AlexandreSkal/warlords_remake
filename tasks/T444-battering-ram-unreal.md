---
id: T444
title: The Battering Ram in the Unreal game, a long machine that breaks buildings
status: review
implementer: claude
reviewer: claude
branch: claude/T444-battering-ram-unreal
depends_on: [T433, T377]
area: [art, gameplay]
scope: [unreal/units/battering-ram.json, unreal/NOTES.md, unreal/scripts/ue/import_light_unit.py, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, content/art/**, content/mechanics/attack-rate.json, art/models/dwarves/asba/animation/README.md, tasks/T444-battering-ram-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Battering Ram in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-26): art step `unreal` of the Battering Ram, and the pictures for `audit`.

## Acceptance checks

- [x] In the match by `unreal/units/battering-ram.json`, with far versions and all clips, inside the standard
- [x] Wheels turn as fast as it rolls; the damage lands on frame 30 of 51
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Recruited by button and by key
- [x] Imported and tested in the primary checkout (assets copied from the worktree)
- [x] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled` v002; then mark `audit`

## Implementer report

- 5,983 / 2,691 / 1,075 / 239 triangles, 585 points far away (limit 600), 18 bones, one material.
- Speed 3 is 286 cm/s in the match: Run (285) plays at 1.0. Walk (142) is for when it is slowed.
- It is 4.3 m long and 1.8 m wide, and a body is a circle: 130 cm is between the two. New: `forward` in `capsule` moves the
  model 50 cm back, to the middle of its circle. In front the head reaches the wall of the Armory; men who
  fight it from the side stand about a metre away from it.
- Two Rams head to head stand inside each other, about a metre. The Citadel's plot is wider than its walls at the side with the
  fence: there the blow lands in front of the wall.
- As for the Ballista: the nav mesh does not know wide bodies, and there is no cloud of dust for a broken machine.
- The Foundry that trains it is still a stand-in block, and so is the ruin of the Armory.

## Validation results

The contact frame and the training failed first; the training test also needed a College. In the worktree and, after the merge, in
the primary checkout: 168 of 169 `Warlords` tests pass, in parts; the audit finds the same units in both. 83 Hub tests.

**Not run to its end: `Hud.Screen.Upgrade`** (T436, the levels of the clay Citadel). It goes from 4 to over 20 GB of memory in
seconds and was stopped by limits of 7 to 17 GB; the worktree of T436, without this change, does the same with 14 GB. Cause not
found. The PC restarted twice during this task, with several sessions at work and its memory full.

In matches: trained by a click on its card and by R, selected, ordered by clicks; broke an Armory in two blows, a Citadel and an
enemy Ram, whose wreck was seen. Not looked at: a large army of Rams, `L_Westeros`, slopes.

## Review

Self-review by Claude; no independent reviewer ran.
