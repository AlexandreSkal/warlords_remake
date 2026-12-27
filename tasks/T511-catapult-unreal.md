---
id: T511
title: The Catapult in the Unreal game, its stone thrown from the sling
status: review
implementer: claude
reviewer: claude
branch: claude/T511-catapult-unreal
depends_on: [T508, T377]
area: [art, gameplay]
scope: [unreal/units/catapult.json, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, content/art/**, content/mechanics/attack-rate.json, content/mechanics/missile-flight.json, content/mechanics-map/combat.json, art/models/dwarves/asca/animation/README.md, tasks/T508-catapult-animation.md, tasks/T511-catapult-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Catapult in the Hub and approve it in the game, or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step `unreal` of the Catapult, and the pictures for `audit`.

## Acceptance checks

- [x] `BP_CatapultUnit` inside the standard: 5,956 / 2,679 / 1,072 / 238 triangles, 587 points far away (limit 600), 16 bones, one material
- [x] Wheels turn as fast as it rolls: Run 293 cm/s, 286 in the match; Walk 147 for when it is slowed
- [x] The stone leaves on frame 21 of 51, from the sling and not from the body
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Trained by button and by key
- [x] Imported (assets copied from the worktree) and tested in the primary checkout
- [x] Pictures and a film of a match in the Hub, in review
- [ ] Owner approves `model/assembled` v002; then mark `audit`

## Implementer report

- 3.75 m long, 2.7 m wide, 2.6 m high; its body is a circle of 145 cm and the model stands 25 cm forward in it.
- New: `leaves` in `missile-flight.json`. Shots started at 0.7 of the height of the body, about 2 m; its sling lets go at 5.3 m.
- As for the other machines: the nav mesh does not know wide bodies, and no cloud of dust when one breaks.

## Validation results

The contact frame and the place of the stone failed first and pass now. The new lines for training passed at once: the button and
key existed. In the worktree, merged with main: 170 of 170 `Warlords` tests, without `Hud.Screen.Upgrade` (over 20 GB of memory,
T444). `Combat.Crowd` and `Computer.Level.Attack` failed once, on a cache file two engines wrote at a time, and pass alone.
322 Hub tests.

In the primary checkout after the merge: built, 170 of 170 again, the audit finds the same units, trained by a click in a match.

In matches: trained by C and by a click on its card, selected, ordered by clicks to roll and to attack; hits a Workshop; a red one
broken by a Dwarf Lord; stands leaning on a slope. Not looked at: Walk, a large army of them, `L_Westeros`.

## Review

Self-review by Claude; no independent reviewer ran.
