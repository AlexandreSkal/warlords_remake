---
id: T571
title: The Titan (Dwarf) in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T571-titan-unreal
depends_on: [T565]
area: [art, gameplay]
scope: [unreal/units/titan-dwarf.json, unreal/scripts/blender/export_light_unit.py, unreal/scripts/ue/gpu_units.py, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, content/art/**, content/mechanics/attack-rate.json, content/mechanics/missile-flight.json, art/models/dwarves/atdx/animation/README.md, tasks/T571-titan-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Titan in the Hub and approve it or say what to change.
---

## Goal

Owner, in chat (2026-12-27): 4.3 m high is right, take the Titan to Unreal. Art step `unreal`, and the pictures for `audit`.
Out of scope: the lightning of its attack and of its death, which is the VFX track.

## Acceptance checks

- [x] `BP_TitanDwarfUnit` inside the standard: 5,939 triangles, 535 points far away (limit 600), four versions, 34 bones, one material
- [x] 4.28 m high; Walk 111 and Run 344 cm/s after `size`, so Run plays at 1.42 for his 488 (limit 1.5)
- [x] The magic leaves on frame 13 of 26, from the hammer of the king
- [x] He dies with `Burst`, the death the owner approved, and is gone after it
- [x] Recruited from the Citadel by key T and by a click on the card, in the test of the screen and in a match
- [x] Selected by a click, ordered by clicks to walk and to attack, in a match
- [x] Audit without a warning; `content/art/unreal-units.json` committed
- [x] Pictures and a film of a match in the Hub, in review
- [x] Imported (assets copied from the worktree) and tested in the primary checkout
- [ ] Owner approves `model/assembled` v002; then mark `audit`

## Implementer report

- `size` was for fliers only. `walk_speeds` in the unit's file now scales the ways of the clips and their speeds too; fliers are exported as before.
- Not made, for the VFX track: the lightning of the attack (he throws the plain blue ball of all magic) and of the death. Without it he
  vanishes at the burst and leaves a pool of blood. For one picture of the film he is seen sinking into the ground there.
- The blasts of a dying titan (`combat/titans` in the mechanics map) are not made either.
- His card shows the letters "Ti": no picture yet.
- Not looked at: the slow Walk in a match, narrow ways between buildings with his body of radius 100, `L_Westeros`.

## Validation results

The contact and the place of the hammer failed first, then passed. In the worktree 23 of 23 `Warlords.Game.Combat` and 31 of 31
`Warlords.Game.Hud`; one Hud run beside another engine failed `EyrieUpgrade` on `Error moving file` (`unreal/NOTES.md`), alone it passed.

In the primary checkout after the merge: built, 344 of 344 Hub tests, all 192 `Warlords.Game` pass. They ran in three engines at once: `Lane` and
`Crowd` failed there on `Error moving file` and passed alone. Two Titans recruited in a match, one by key and one by card.

## Review

Self-review by Claude; no independent reviewer ran.
