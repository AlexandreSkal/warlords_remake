---
id: T268
title: Effects of Training, Merchant and Resistance
status: done
implementer: claude
reviewer: claude
branch: claude/T268-hero-skill-effects
depends_on: [T254, T255, T256, T266]
area: [gameplay, data]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/mechanics/**, content/mechanics-map/**, tasks/**, PROGRESS.md]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: "implementa agora o efeito de Training, Merchant e
Resistance". The three skills of the hero (T266) do in Unreal what they do in
WBC2.

## Context

WBC2 program: prices `0x407740` with table `0x619f78`; starting experience
`0x406c40` with table `0x619268`; levels `0x40a120`, `0x40a1e0` with tables
`0x61a120` (Combat), `0x61a1c0` (Speed), `0x61a260` (hits), 16-bit numbers;
Resistance `0x51d3b0`. Training shows only when units have experience, so unit
levels (`combat/unit-experience`, decision `same`) are part of this.

## Requirements

1. Merchant: units, buildings, their levels and researches cost the percentage of
   the living hero, cut to whole numbers, at least 1 of each resource used; 100%
   without a hero. Shown, checked and paid alike. Repair does not change.
2. Training: a unit that leaves a building starts with the experience of the
   living hero's skill. Those that exist gain nothing.
3. Units: 1 point a kill, 3 a building, 4 one that shoots, 5 a hero; levels at 5,
   10, 20, 40, 80, 160, 320. Heroes and titans do not level.
4. Resistance: a unit uses the hero's while he lives, if better than its own.
5. No number of the rules in code.

## Implementer report

- `UWarBuildings::Price` is what a side pays; the menus, the checks, the queue,
  the repeats, the upgrades and the builder on the ground all ask it. A cancelled
  work pays back what was paid. The program sets repair prices apart (`0x561bc0`
  does not call `0x407740`), so they do not change.
- `UWarExperience` (new): points, levels and the start of a trained unit. Values
  in `content/mechanics/unit-experience.json` (new), `training.json` and
  `merchant.json`, which now goes to skill 99.
- `UWarCombat::Resistance`; fear is now rolled after all heroes are known.
- The panel of a unit shows `Level 1 (3 / 5)`, and Combat with its levels.
- Under the level 1 Dwarf: prices as before (Merchant 10), Resistance 9 is below
  that of the Dwarf units, new units start with 3 points.
- The seven tests failed first with empty functions, then passed: 73 tests of
  Warlords.Game, 271 of the Hub, `check_hud.sh` with a picture of the panel.
- Missing: poison, the hero's own experience and ability points, Training
  research and Lore, Hero abilities that lower prices.
- `Buildings.Train` read a building after its rubble was gone and failed now and
  then; it asks earlier now.
- The computer player (T257, not on `main`) reads sheet prices in
  `WarComputer.cpp`; when it merges it must ask `UWarBuildings::Price`.

## Review

Self-reviewed. No independent reviewer ran and no match was played by hand.
