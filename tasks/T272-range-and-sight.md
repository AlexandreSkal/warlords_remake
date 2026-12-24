---
id: T272
title: Shorter range, and nobody shoots at what his side does not see
status: review
implementer: claude
reviewer: codex
branch: claude/T272-range-and-sight
depends_on: [T270]
area: [gameplay, data]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Computer/**, content/mechanics/computer-player.json, content/mechanics/missile-flight.json, content/mechanics/sight.json, content/balance/units/ballista.json, content/mechanics-map/**, content/knowledge/attack-range.md]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: play and say whether the ranges feel right, and whether Siegecraft may let a Ballista outrange the Tower
---

## Goal

The three changes the owner took from the study T270 (2026-12-24): a cell of
range is 1.4 m instead of 2 m, the Ballista has range 11, and nobody shoots at
what his side does not see.

## Requirements

1. `range-cell` in `content/mechanics/missile-flight.json` (140 cm) is the cell
   of every range and of the minimum range. Building grid, sight and speeds
   keep cells of 200 cm.
2. Ballista < Tower < Catapult and Mortar.
3. A shooter chooses and shoots only what a unit or building of his side sees.
   Under an attack order he walks on until he sees the target himself.
4. Sight as the owner decided in T248 (items 30, 31): the tables of WBC2, in
   `content/mechanics/sight.json`. The simulation keeps the prototype's table.

## Acceptance checks

- [x] New and changed tests failed before the change and pass after it
  (`Combat.Rules.Height`, `Combat.Missiles`, `Combat.Tower`, `Combat.Sight`).
- [ ] `Warlords.Game` passes. All but `Computer.Match`, see below.
- [ ] The owner played it.

## Implementer report

Reach, edge to edge: Crossbow 15.4 m (was 22), Tower 18.2 (26), Ballista 16.8
(30), Catapult 21 (30), Mortar 23.8 (34).

`UWarCombat::Sees(Side, Target)` keeps its answer for a quarter of a second and
is asked only when the shooter does not see the target himself.

Open: Siegecraft gives the Ballista 4 cells, 15 in all (22.4 m), so it
outranges the Tower again.

The computer player (T257) now takes sight and the reach of a tower from the
same functions; its own `mine-sight` is gone.

`Computer.Match` (two computers must end a match within 5400 s) fails. It is
the weakness T274 works on, not the ranges. With this code and other dice,
three seeds each: values from before (cell 200, Ballista 14, old sight) ended
0 of 3 matches, the new values 1 of 3 (after 3242 s). `main` without this code
was not measured.

## Review

No independent critic has reviewed it.
