---
id: T594
title: A bigger Titan, and small balls of lightning in his death
status: review
implementer: claude
reviewer: claude
branch: claude/T594-titan-bigger-small-balls
depends_on: [T582]
area: [art, gameplay]
scope: [unreal/units/titan-dwarf.json, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarCombatRulesTest.cpp, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, content/effects/**, content/mechanics/missile-flight.json, content/art/**, art/models/dwarves/atdx/animation/README.md, reverse-engineering/notes/combat.md, tasks/T594-titan-bigger-small-balls.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at `model/assembled` v005 and `vfx/attack` v003 of the Titan and approve them or say what to change
---

## Goal

Owner, in chat (2026-12-28): the effect of the attack is good. In the death the balls that fly out and burst into rings should be much
smaller, as in WBC2. The Titan is too small beside his building: make him bigger.

## Acceptance checks

- [x] The balls are as big beside a dwarf as in WBC2; rings and damage unchanged
- [x] The Titan is as many times a dwarf soldier as in WBC2; feet, missile, body and orb follow his size
- [x] Pictures and films in the Hub, in review
- [x] Imported and tested in the primary checkout

## Implementer report

- Measured on the sprites: titan 190 pixels, soldier 46, ball 14 to 17, Citadel 218 wide ("Sizes on the screen" in `reverse-engineering/notes/combat.md`).
- Size 0.765 to 1.07: 6.0 m. Run covers 482 cm/s, and he does 488 in the match. Body radius 100 to 140, so he takes more room.
  Speed, range, hits and damage are the same.
- Balls 1 m to 0.44 m across, with a smaller tail and flash. The orb round him grew with him.
- Not looked at: narrow ways between buildings with the wider body; the nav mesh does not know wide bodies (`unreal/NOTES.md`).

## Validation results

`Combat.Rules.Missile` failed first on the place of the hammer, then passed.
In the primary checkout after the merge: 217 of 217 `Warlords.Game` and 346 of 346 Hub tests pass.

## Review
