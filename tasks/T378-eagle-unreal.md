---
id: T378
title: The Eagle in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T378-eagle-unreal
depends_on: [T355, T371]
area: [art, gameplay, hub]
scope: [unreal/units/eagle.json, unreal/scripts/ue/**, unreal/NOTES.md, unreal/WarlordsSpike/Source/**, content/art/**, content/mechanics/attack-rate.json, content/mechanics-map/production.json, hub/server/unit-standard.js, hub/test/unit-standard.test.js, art/models/dwarves/aaeg/animation/README.md, tasks/T378-eagle-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 of the Eagle in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): art steps `unreal` and `audit` of the Eagle.

## Acceptance checks

- [x] `BP_EagleUnit` inside the standard: 5,976 triangles, 24 bones, four versions, the last of 341 points
- [x] Audit without warnings; Run plays at 0.99 of its speed
- [x] Trained at the Eyrie with E and with a click, in a match and in `WarScreenTest.cpp`
- [x] Pictures and a film of a match in the Hub, in review
- [ ] Owner approves it

## Notes

- First unit that flies and is no humanoid: speeds from `flySpeed` of its clips, a body from the ground to over its
  back, bounds as high as the clips lift it (without them its shadow was missing).
- Failed first, then passed: the Hub found no balance speed for art named `aaeg`; a tall body climbed 125 cm on what is
  over its path (`Base.StepAside.Tall`).
- Its blue tail takes the colour of the side, as the cloth of the others.
- Not here: flying as a rule (`control/flying`). It goes round buildings, woods and enemies as one who walks.

## Review

Self-review by Claude; no independent reviewer ran.

## Validation results

After the merge, in the primary checkout: imported, audit of 8 units clean, `Warlords.Game` 152 of 152, two Eagles trained with E and a click in
`L_Match`. In the worktree before it: all of `Warlords`, 321 Hub tests. Not looked at: `L_Westeros`, its death in a match, a large flock.
