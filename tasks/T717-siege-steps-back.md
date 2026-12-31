---
id: T717
title: Siege engines step back from enemies who come too near, and a film of a battle
status: review
implementer: claude       # the owner asked in chat, 2026-12-31
reviewer: codex
branch: claude/T717-siege-steps-back
depends_on: [T713]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, content/mechanics/target-choice.json, content/mechanics-map/**, content/playtests/**, tasks/T717-*, PROGRESS.md]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: watch the film in Hub, Playtests, Combat lab
---

## Goal

Owner, 2026-12-31 (chat): Ballistas do not shoot at who is near them, which is right, but they must begin to fall back by themselves
when enemies arrive. And a film of one of the battles of T713.

## Rule

An engine with a least range falls back when an enemy unit that can hurt it is nearer than `engine-back-cells`, or when nobody is in
its range and one is too near. It stops where it can shoot again. Hold and Stand Ground stay; a Move order goes on.

## Acceptance checks

- [x] A Ballista with one enemy too near goes back until it can shoot, and shoots. Seen failing first.
- [x] It goes back from one who arrives although another is in its range. Seen failing first.
- [x] Hold and Stand Ground do not move.
- [x] A film of Dwarves against Orcs in the Hub, looked at.

## Report

- `UWarCombat::FallsBack`; `engine-back-cells` (3) in `content/mechanics/target-choice.json`. For every engine with a least range,
  not for rams. Along a wall when one is behind it; cornered, it stays. An explicit Attack order does not stop it from falling back;
  Hold and Stand Ground do. Ogres are faster than Ballistas: it wins time for the others, it does not save them alone.
- Tests: `Combat.EngineBack`, seen failing first; `Combat.Missiles` now tells its Catapult to stand. All 319 tests of Warlords passed.
- Film: `~/Projects/warlords-media/effects/t717-two-flanks.mp4`, 24 Dwarf Infantry in Two Flanks, 8 Runelords and 3 Ballistas
  against 10 Ogres and 20 Goblins on L_Field, seed 1, 30 fps.
- No independent reviewer.
