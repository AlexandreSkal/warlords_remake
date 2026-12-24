---
id: T255
title: Combat in Unreal
status: review
implementer: claude
reviewer: claude
branch: claude/T255-combat
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, content/mechanics/**, content/balance/units/**, content/mechanics-map/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Fighting between units, buildings and mines.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. Attack, attack-move, hold, patrol, guard; choice of targets; retaliation.
2. Melee and missile rolls, armour, high ground, range, blow rate, splash.
3. Blows and shots that can be seen; terror and the other special effects.
4. The RuneLord's spells when the first five parts stand.

## Acceptance checks

- [ ] Automation tests written first, one behaviour at a time, all green.
- [x] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

Built in `Game/Combat/`: `WarRules` (numbers of a blow and a shot), `UWarCombat`
(orders, attitudes, targets, fear, hero, recovery, slopes, spells),
`UWarMissiles` (flight and look). Values: five new files in `content/mechanics/`
(`attack-rate`, `missile-flight`, `missile-resistance`, `target-choice`,
`regeneration`) and new parameters in the old ones;
`simulation/` reads what it read before and its tests pass.

- The rule tests were written before their code. The tests in the world were
  written together with it, not one behaviour at a time; instead 12 values were
  changed on purpose and 7 of the 15 tests failed as they should. The first
  acceptance check is therefore open.
- Seen in play on `L_TerrainLook` with `warlords.Battle 30`: clips, bolts and
  fire balls show, 60 units came down to 11 in 50 s.
- 400 units fighting before that merge: 3.7 ms a step (20 steps a second) for the
  combat phase, headless, while other agents were building.
- Outside the folder: rules on seven unit sheets and three seam commits:
  attitude, clip rate and group speed (`efc1bf5`), a building hands its attitude
  on, two economy tests with the fighters out of the way.
- After the merge of T254 and T258: research comes from `UWarBuildings::Learned`
  (damage, range, armor, Morale); who is inside a building neither fights nor is
  found; blows meet the near side of a building. Full `Warlords` filter: 57
  passed. 400 units: 3.5 ms a step.

Guessed: power 10 and radius 8 cells of fear sources, how far a miss lands,
arcs, 16 cells at which a unit lets go, default attitudes, 300 cm a height level.

Missing: sight, missiles on network clients, Ctrl for own speed in a group,
buildings that guard, poison, disease, burning, levels of units, titans' death.

Question for the owner: walking speed. WBC2 at 2 m a cell: Speed 4 3.3 m/s, 10
4.7 m/s, 20 6.9 m/s. Ours at 50 cm/s a point: 2, 5 and 10 m/s. So Dwarves are 40%
slower than in WBC2 while blows and missiles have its real times: archers get
1.7 times as many shots at Dwarves who walk up to them.

## Review
