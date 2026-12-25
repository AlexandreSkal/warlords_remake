---
id: T274
title: The computer spends what it earns
status: review
implementer: claude
reviewer: claude
branch: claude/T274-computer-spends
depends_on: [T257, T268]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Computer/**, content/mechanics/computer-player.json]
validation: [unit]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Two computers play a match to its end instead of standing at the stock limit.

## Context

On main, computer against computer: from about 2500 s both sides hold 2500 to
3000 of everything with 15 to 30 soldiers (army 40 of 88) and trade equal
attacks without an end by 2760 s.

## Scope

`Game/Computer/` and `content/mechanics/computer-player.json`.

## Requirements

1. It keeps its stock well under the limit: more producing buildings, better
   units, Citadel levels, the army limit used.
2. It does the researches that help its army.
3. It calls attacks back less often without a reason.
4. It asks `UWarBuildings::Price`, not the `Cost` of the sheet (T268).
5. Values stay in `content/mechanics/computer-player.json`.

## Acceptance checks

- [x] Automation tests written first, all green.
- [x] Same seeds before and after: length of the match, stock at 900, 1500 and
      2100 s, soldiers.

## Implementer report

All in `Game/Computer/` and `content/mechanics/computer-player.json`; no seam.

- Spends: a stock over 60% of its limit counts as plenty (three times a high
  price never fitted in it); more Armories early; Brewery before the third.
- Research table in the JSON; it saves for a research as for a building.
- An attack is called back only for the base, and only while it is nearer to
  its own base than to its goal. Soldiers at home no longer walk one by one
  into a stronger enemy, and they do not gather for ever for the next attack.
- `UWarBuildings::Price` in the three places.
- Side 1 without a Foundry (T279's report): not the Smith shut in. The search
  tried 120 coarse places and wanted 6 m free on all sides, which the starting
  towers and mines leave nowhere. It affected only the computer. Now every
  second cell within 48 m, 6 m free or at least 4 m. Two more faults beside
  it: the search began anew each time it changed the building, and a building
  without room held up all the later ones.
- Found, not fixed (outside the scope): an idle unit does not step aside, so
  one that stands in a narrow lane stops another for good. This can happen to
  a player too. The computer's Hero did it; he now waits at the rally point.

Matches of two computers on L_Match, `-nullrhi`, at most 3600 s. "Before" is
main at bc717e2; seeds 4 to 6 before ran on the T257 build, which lacks T271.
"After" includes the merge of main with T273, T275, T276 and T283, so not all
of the difference comes from this task. A seed does not repeat a match exactly.

| Seed | Before | After |
| --- | --- | --- |
| 1664947829 | no winner | side 2, 2381 s |
| 1 | side 2, 2273 s | side 1, 1856 s |
| 2 | side 2, 2493 s | side 2, 3372 s |
| 3 | side 2, 2832 s | side 1, 1575 s |
| 4 | no winner | side 1, 862 s |
| 5 | no winner | side 1, 2927 s |
| 6 | side 2, 1891 s | side 1, 3242 s |
| 7 | not run | side 2, 1422 s |
| 8 | not run | side 2, 2549 s |

An earlier version of this task had no winner with seed 8; that led to the
rule for a building without room.

Seed 1664947829, gold / metal / crystal / stone and soldiers, side 1 then 2:

| At | Before | After |
| --- | --- | --- |
| 900 s | 939/572/2000/1450, 11; 1060/240/2000/1308, 7 | 201/21/2000/1049, 6; 587/400/2000/1706, 3 |
| 1500 s | 2000/1416/2000/2000, 9; 2000/1086/2000/2000, 13 | 32/42/2144/1832, 12; 453/671/2500/1784, 8 |
| 2100 s | 2000/2000/2000/2000, 17; 2000/1802/2000/2000, 17 | 438/802/2500/2356, 0; 1020/1199/2500/1559, 12 |

Not reached: crystal and stone still stand at or near the limit, for little
costs them before a College, and the army limit is mostly a third used: gold
is what lacks. Numbers of the tables are guesses set by these matches.

Tests: `Warlords` passed after the last merge of main. One match editor crashed
while it closed, after the winner was known.

## Review
