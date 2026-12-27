---
id: T515
title: The Dragon in the Unreal game, breathing its fire from the mouth
status: review
implementer: claude
reviewer: claude
branch: claude/T515-dragon-unreal
depends_on: [T510, T467]
area: [art, gameplay]
scope: [unreal/units/dragon.json, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, content/art/**, content/mechanics/attack-rate.json, content/mechanics/missile-flight.json, content/mechanics-map/combat.json, art/models/dwarves/aadr/animation/README.md, tasks/T510-dragon-animation.md, tasks/T515-dragon-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Dragon in the Hub and approve it in the game, or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step `unreal` of the Dragon, and the pictures for `audit`.

## Acceptance checks

- [x] `BP_DragonUnit` inside the standard, with its far versions and five clips
- [x] The fire leaves on frame 18 of 44, from the mouth and not from the body
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Trained at the Eyrie by button and by key
- [x] Imported (assets copied from the worktree) and tested in the primary checkout
- [x] Pictures and a film of a match in the Hub, in review
- [ ] Owner approves `model/assembled` v002; then mark `audit`

## Implementer report

- 5,992 / 2,696 / 1,078 / 268 triangles, 338 points far away, 34 bones, one material. Run 580 cm/s, 571 in the match.
- Its body is a circle of 130 cm, from the ground to 3.2 m; the clips reach 4.6 m.
- New rows for it in `contact` (18 of 44) and `leaves` (1 m in front, 3 m up). The clips blend was built again from `rig/body` v001.
- Open, for the owner: paler red than the concept (the shared material takes a quarter of the colour out); a ball of fire, not a jet;
  no damage around the target; sides told apart only by the wing bones.
- As the Eagle: flying is only a look. It goes round buildings and woods.

## Validation results

The contact frame and the mouth failed first and pass now. The new lines for training passed at once: button and key existed.
In matches: trained by D and by a click on its card, selected, ordered by clicks to fly and to attack, burned a RuneLord and a Dwarf
Lord, two Dragons fought until one fell. Not looked at: Walk, a flock, `L_Westeros`. 322 Hub tests.

In the primary checkout after the merge with the Griffon (T514): built, 172 of 172 `Warlords` tests, the audit finds the same 16 units,
trained by a click in a match.

## Review

Self-review by Claude; no independent reviewer ran.
