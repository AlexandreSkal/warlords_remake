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
owner_action: play (../warlords-play) and say whether the ranges feel right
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

Siegecraft gives the Ballista 4 cells, 15 in all (22.4 m), so it outranges the
Tower again. The owner keeps it (2026-12-24), as it is so in WBC2 (`Help.cfg`:
"+4 Range for siege weapons").

Correction (T277): the 18.2 m of the Tower were counted from its centre, so
with this task alone the Ballista still outranged it. T277 counts from the wall.

The computer player (T257) now takes sight and the reach of a tower from the
same functions; its own `mine-sight` is gone.

`Computer.Match` (two computers must end a match within 5400 s) fails here and
passes on `main`; its dice are fixed (seed 7). With other seeds it is luck on
both sides:

| Seed | `main` a42adb9 | T272 |
|---|---|---|
| 7 | ended | no end |
| 1 | 2810 s | no end |
| 2 | 2722 s | 3244 s |
| 3 | no end | no end |
| 4 | 2025 s | 1801 s |
| 5 | not run | 3033 s |

Too few to say whether the shorter range makes such matches longer. The old
values with the new code ended none of three (seeds 7, 1, 2). T274 works on
matches without an end. Not merged into `main` while this test fails; the owner
plays it from the play copy.

## Review

No independent critic has reviewed it.
