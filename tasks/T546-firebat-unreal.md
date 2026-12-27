---
id: T546
title: The Firebat in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T546-firebat-unreal
depends_on: [T541]
area: [art, gameplay]
scope: [unreal/units/firebat.json, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, content/art/**, content/mechanics/attack-rate.json, art/models/dwarves/aafb/animation/README.md, tasks/T546-firebat-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v003 (VA03) of the Firebat in the Hub; say whether the Dwarves train it, and where.
---

## Goal

Owner, in chat (2026-12-27): take the Firebat to Unreal. Art step `unreal`, and the pictures for `audit`.

## Acceptance checks

- [x] `BP_FirebatUnit` inside the standard: 5,026 / 2,260 / 904 / 226 triangles, 292 points far away (limit 600), 18 bones, one material
- [x] Run flies 580 cm/s, 571 in the match; Walk 400 for when it is slowed
- [x] The blow lands on frame 15 of 34
- [x] It dies with `Burst`, the death the owner chose (VA02)
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Selected by a click and ordered by clicks to fly and to attack, in a match
- [x] Pictures and a film of a match in the Hub, in review
- [x] Imported (assets copied from the worktree) and tested in the primary checkout
- [ ] Owner approves `model/assembled` v003; then mark `audit`

## Implementer report

- No fire is seen yet, in the blow or in the burst: that is the VFX track. Until then the body shuts in its wings, opens
  and vanishes, and a stain of blood stays under it.
- Range 0 as in WBC2: the fire is a blow from beside its enemy, not a missile of the match.
- No building trains it: in WBC2 it belongs to the Dark Dwarves and the Daemons. So there is no button or key to test; the
  match puts it there with `War.Hud bring firebat 1 X Y`. Whether the Dwarves get it is for the owner.
- As the Eagle: flying is only a look. It goes round what a walker does.

## Validation results

The contact frame failed first and passes now; 23 of 23 `Warlords.Game.Combat` in the worktree. Hub tests: 325 pass, 1 cannot
start there (`send.test.js`, the package `sharp` is not installed in the worktree); it passes in the primary checkout.
The editor crashed while closing after the import; all steps were done and the assets load. Not looked at: Walk, a flock, `L_Westeros`.

In the primary checkout after the merge: built, 175 of 175 `Warlords.Game`, 333 of 333 Hub tests, a Firebat selected by a click in a match.

## Review

Self-review by Claude; no independent reviewer ran.
