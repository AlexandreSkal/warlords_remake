---
id: T325
title: An idle unit steps aside for its own side
status: done
implementer: claude
reviewer: codex
branch: claude/T325-units-step-aside
depends_on: [T248]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/RTSUnitMovement*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarUnit*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarMatch*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Tests/**, content/mechanics/**, content/mechanics-map/control.json]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

A unit that stands idle in a narrow lane no longer blocks its own side.

## Context

WBC2: nobody pushes, a blocked unit looks for another way (card
`control/blocking`). Decided differently by the owner (T248, 46). Since T271
standing units sleep and since T276 units walk by themselves on the nav mesh.

## Requirements

1. An idle unit in the way of a walking one of its own side steps aside to free
   ground, lets it pass, and goes back to its place.
2. Units that attack, build, convert, work, cast or hold stay solid; so does
   every enemy.
3. Two units ordered to the same narrow place from both sides do not swap for
   ever; a group standing at its goal does not shuffle without end.
4. No cost for units nobody wants to pass: the sleeping of T271 stays. Distances
   and times in a `content/mechanics` file.

## Acceptance checks

- [x] A test with a one-unit-wide lane failed before and passes after.
- [x] Tests for hold, fight, enemy and coming to rest.
- [x] `time_battle.sh` before and after, in the same conditions.

## Implementer report

Done, 2026-12-25 (Claude). No independent reviewer ran, and nobody watched it on
a screen.

**Found first.** In Unreal nobody blocked anybody: a walking unit squeezed past
every other, in a lane down to 48 of the 84 cm two units need, and shoved units
on Hold and enemies 21 cm aside. So the task had two halves: idle units make
way, and the others really are solid.

**Changed.** `RTSUnitMovement` (making way, solid units), `UWarMatch::TeachWay`
(who is idle), `UWarUnit::Walk` (its post does not call a unit back too early),
`content/mechanics/step-aside.json`, card `control/blocking` (`partial`), tests
`Game/Tests/WarStepAsideTest.cpp` and `Warlords.RTSUnits.Spacing`,
`-TestSeed=N` for the test worlds, `unreal/NOTES.md`, `Game/README.md`.

**Tests.** The same tests with both switches off (the old rule), then on:

| `Warlords.Game.Base.StepAside` | Old rule | New |
|---|---|---|
| Lane | fails: 56 of 84 cm apart, he never leaves the lane | 101 cm apart, he goes 508 cm, is back at 0 cm, asleep |
| Open | fails: pushed 42 cm, stays there | steps 104 cm, back, facing as before |
| Solid (Hold, Stand Ground, enemy, fight) | fails: moved 21 cm, passed | moved 0 cm, nobody passes; in the open the walker goes round |
| Rest (two to one place; 24 through the lane) | passes | passes: all asleep, 0.0 cm in 10 s |

Last run: `build_and_test.sh Warlords.Game+Warlords.RTSUnits`, tests passed.
The enemy test uses an enemy on Stand Ground, since an idle soldier attacks;
that an idle enemy is solid is tested in `Spacing` only.

**Computer.Match.** It failed once with the new rule (not over in 5,400 s, seed
7). The same build and seed do not repeat a match, so it was compared:

| Seconds to the end | Old rule | Only making way | Both (final) |
|---|---|---|---|
| Seeds 7, 1, 2, 3, 4, 5 | 4031 2364 3040 1424 1943 1685 | 2521 1725 1340 1275 1095 1473 | 3216 2261 2635 1175 2975 1910 |
| Seed 7, four more | 2401 2515 2099 5188 | | 3109 2697 3170 5284 |

The old rule comes as near the limit as the new one, but seed 7 looks somewhat
longer with it, and it had the one failure. The test was not changed; it may
fail now and then, as before.

**`time_battle.sh`**, 1,600 units, old and new in turn in one slot, load 3 to 9:

| Game thread, ms mean | Old rule | New | `StepAside` alone |
|---|---|---|---|
| Fight, round 1 / 2 | 12.3 / 10.5 | 12.8 / 10.1 | 0.27 / 0.24 |
| March | 23.7 | 24.4 | 0.68 |

About as many sleep (1,605 of 1,718). "Old rule" is this build with both
switches off, not the build before. An army at rest skips the work.

**Choices made; the owner may want to look at them.**

- Solid means nobody gets through: a fight or an enemy in a lane closes it. A
  blocked unit slides along and gives up after 5 s; it does not search for
  another way as in WBC2.
- Any order keeps a unit solid, also Guard and Patrol, and so does the stance
  Stand Ground.
- In the open an idle unit steps aside only when there is room beside it; else
  it is pushed as before. It runs out of the way only in a lane, at most 10
  cells; in a longer lane the two squeeze past each other.
- One whose way ends at the idle unit's place is not let through: they settle
  side by side. A unit on its way back does not make others step aside.
- Two units that walk toward each other in a lane still squeeze past.
- All numbers in `step-aside.json` are mine, not the owner's.

### After merging main (T326, T327, T333), 2026-12-25

All 162 `Warlords` tests pass. Matches of two computers on L_Match, seconds to
the end, same seeds (two of the new ones ended, but their length was lost:
two batches wrote to one folder in the same second):

| Seed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| main | 1923 | 1323 | 2106 | 710 | 1985 | 2156 | 1492 | 1343 |
| T325 | ended | 1526 | 2064 | 1184 | 2125 | ended | 2460 | 2543 |

All end, five of six measured ones later than on main.

## Review
