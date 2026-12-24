---
id: T189
title: Two ways to move for every unit, checked against its balance speed
status: review
implementer: claude
reviewer: claude
branch: claude/T189-unit-gaits
depends_on: [T153, T177, T185]
area: [art, hub]
scope: [art/models/dwarves/dwarf-infantry/animation/**, art/pipeline/**, content/art/**, content/AGENTS.md, hub/**, unreal/units/**, unreal/scripts/**, unreal/WarlordsSpike/Source/**, unreal/NOTES.md, tasks/**, AGENTS.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve animation/jog v001 of the Dwarf Infantry in the Hub, and decide whether the Dwarf Runner gets a faster run and a walk.
---

## Goal

Owner (2026-12-23): approves the attack of the Dwarf Infantry and asks for the
jog. New rule: from the balance speed of a unit, check that its animation
fits; when it does not, warn the owner (a button to check) and try to make a
clip for that speed. Bonuses raise the speed in the game, so every unit has
at least two ways to move; more later.

## Requirements

1. A Jog clip for the Dwarf Infantry near 200 cm/s (balance speed 4).
2. The rule and its numbers in `content/art/unit-standard.json`.
3. The Hub warns when a unit's clips do not fit its balance speed or it has
   fewer than two, and has a button that checks all units again.
4. Unreal plays the clip that fits the unit's present speed.

## Acceptance checks

- [x] Hub tests that failed before the change and pass after it.
- [x] Unreal tests of the choice between the two clips.
- [x] The Infantry's feet follow the ground at 200 cm/s in the game.

## Implementer report

- Jog v001: body and legs from 100STYLE `Angry_FR`, shoulders half from
  `SwingShoulders_FR`, cycles straightened (`mocap.py run`). 15 frames, 1.25 m,
  200 cm/s; Unreal measures 197. The stride comes from the standing foot: the
  way of the hips came out 13% shorter, which made the feet slide.
- `verify.py` passes for all seven clips, the FBX included. For a jog it asks
  for the foot on the ground in 25% of the steps, not 40%: he is in the air.
- Hub: rule, alerts and "Check animations"; 6 tests failed before, 242 pass.
  Browser tests of the page: 10 pass.
- Unreal: nine tests pass; 20 of 20 Infantry run at 200 cm/s in the game.
- The Dwarf Runner fails the rule: one clip, 237 cm/s, plays 1.69 times as
  fast at 400. The Hub test names it as the one known exception, so its art
  step 10 shows as redo.
- With two clips the Infantry fits speeds 1.2-2.3 and 3.0-5.9. A Morale bonus
  (up to +7) can go past that; the feet then follow up to twice the clip speed.

## Review

Checked by the implementer only; no independent reviewer ran.
