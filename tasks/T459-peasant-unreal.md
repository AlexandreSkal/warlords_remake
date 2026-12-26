---
id: T459
title: The Peasant in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T459-peasant-unreal
depends_on: [T307]
area: [art, gameplay]
scope: [unreal/units/peasant.json, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, content/art/**, content/mechanics/attack-rate.json, tasks/T307-peasant-animation.md, tasks/T459-peasant-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Peasant in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-26): art step `unreal` of the Peasant, and the pictures for `audit`.

## Acceptance checks

- [x] `BP_PeasantUnit` inside the standard: 5,992 / 2,695 / 1,078 / 268 triangles, 398 points far away, 23 bones, one material
- [x] Audit without warnings; `content/art/unreal-units.json` committed
- [x] Selected with a click and ordered with a click in a match; the blow lands on frame 16 of 35
- [x] Pictures and a film of a match in the Hub, in review
- [x] Imported (assets copied from the worktree) and tested in the primary checkout
- [ ] Owner approves `model/assembled` v002

## Notes

- The clips blend was not kept: made again with `make_clips.py` from `rig/body` v001. First, middle and last frame of each
  clip equal the approved FBX.
- Speed 8 is 421 cm/s in the match; Run measures 421 and plays at 1.00. Walk (127) is for when he is slowed.
- He is 1.70 m tall and keeps the capsule of the sample.
- No building trains him: Humans have no buildings in the game. So there is no button or key to test yet; the match puts him
  there with `War.Hud bring peasant 1 X Y`.
- He counts as a builder by his tag. In a Dwarf side his Build menu (B) opens with the Dwarf buildings.

## Validation results

In the worktree: the new line of `Combat.Rules.Missile` failed without the row in `attack-rate.json` and passes with it.
53 Hub tests (art, steps, standard, mechanics, balance). Looked at in a match: standing, run in a group, blow, death, cloth in
the colour of both sides. In the film an arrow of a blue tower also hits the red Peasant.

In the primary checkout after the merge: built, 157 of 158 of `Warlords.Game` in two engines side by side, audit the same units,
a Peasant selected by a click in a match, 91 Hub tests. Not run: `Hud.Screen.Upgrade`, over 20 GB of memory (T444).

Not looked at: Walk, IdleWipe, building, work in a mine, `L_Westeros`, a large army.

## Review

Self-review by Claude; no independent reviewer ran.
