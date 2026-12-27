---
id: T566
title: The Harpy in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T566-harpy-unreal
depends_on: [T563]
area: [art, gameplay]
scope: [unreal/units/harpy.json, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, content/art/**, content/mechanics/attack-rate.json, art/models/dwarves/aaha/animation/README.md, tasks/T566-harpy-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Harpy in the Hub; say whether the Dwarves train her, and where.
---

## Goal

Owner, in chat (2026-12-27): the clips are approved, the fall stays as her death, take the Harpy to Unreal. Art step
`unreal`, and the pictures for `audit`.

## Acceptance checks

- [x] `BP_HarpyUnit` inside the standard: 5,972 / 2,686 / 1,074 / 268 triangles, 399 points far away (limit 600), 31 bones, one material
- [x] Run flies 450 cm/s, 444 in the match; Walk 300 for when she is slowed
- [x] The blow lands on frame 16 of 34 and her feet pass by the head of her enemy
- [x] She dies with `Death`, the fall the owner chose
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Selected by a click and ordered by clicks to fly and to attack, in a match
- [x] Pictures and a film of a match in the Hub, in review
- [x] Imported (assets copied from the worktree) and tested in the primary checkout
- [ ] Owner approves `model/assembled` v002; then mark `audit`

## Implementer report

- `capsule` radius 60 left her feet about half a metre short of a Berserker; 40, as the Firebat, brings her near enough.
- No building trains her: in WBC2 she belongs to the Undead, Orcs, Dark Elves and Daemons. So there is no button or key to
  test; the match puts her there with `War.Hud bring harpy 1 X Y`. Whether the Dwarves get her is for the owner.
- As the Eagle: flying is only a look. She goes round what a walker does.
- Her card in the match has no picture yet, only the letters "Ha".
- Not looked at: the slow Walk in a match, a flock, `L_Westeros`.

## Validation results

The contact frame failed first and passes now; 23 of 23 `Warlords.Game.Combat` in the worktree. One run beside the audit
failed `Breath` on `Error moving file` (`unreal/NOTES.md`, two engines at once); alone it passed twice.

In the primary checkout after the merge: built, 185 of 185 `Warlords.Game`, 344 of 344 Hub tests, a Harpy selected by a click in a match.

## Review

Self-review by Claude; no independent reviewer ran.
