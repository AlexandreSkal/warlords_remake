---
id: T086
title: Mine depletion, razing and the stock cap
status: done
implementer: codex
reviewer: codex
branch: codex/T086-mine-razing
depends_on: [T082]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 2
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

A mine that runs dry keeps paying a little, mines can be razed for a one-time
boost and come back later, and each resource has a cap.

## Context

Left out of T082. From the WBC2 manual: cap of 500 plus 500 per Keep level; a razed
mine gives a one-time boost and kills the Peasants inside. Mine hits by level:
400, 500, 600. See `reverse-engineering/notes/gameplay.md` (T081).

The payout question is answered: the amounts and the recipient come from the WBC2
executable. See "Stock, depletion and razing" in the same notes.

Owner, 2026-12-16: an exhausted mine does not stop, it pays much less. A razed
mine that still had stock is unavailable for a time, then returns for any team
to convert. An exhausted mine that is razed never returns.

## Requirements

1. Stock by level: 3000, 8000, 15000. This replaces the T082 rule that removes a
   mine at zero stock.
2. At zero stock a mine stays on the map with its owner, pays 0.5 per second
   whatever its level, and can still be converted. Peasants no longer add
   income, so they step out, as in T082, and no more may enter.
3. Any team can attack a mine, its own included. The destroyer receives 75, 150
   or 300 of its resource by level, at most what is left, and the stock loses
   twice that. Peasants inside die.
4. A razed mine with stock left turns neutral and rebuilds for 240 s. It does not
   pay and cannot be converted, entered or attacked. Then it returns with full
   hits and the remaining stock.
5. A razed mine with no stock left is gone for good and frees its ground.
6. The cap is 1000 at Palace level 1 or without one, plus 500 per further level.
   A mine spends no stock while its owner is at the cap.
7. The panel shows "Run dry", and "Rebuilding" with the seconds left. Under fog a
   team sees only the last state it saw, and red plays by the same knowledge.

## Choices to question

- 240 s is the WBC2 time. Mine income also runs at WBC2 speed, unlike
  construction, which is compressed. Keep it in one constant.
- In WBC2 the workers stay inside a dry mine. Here they step out.

## Acceptance checks

- [x] Simulation tests that failed first for each rule.
- [x] Attacking a mine works by click and by key in game/economy_test.gd.
- [x] `game/verify.sh` passes and the three states are checked on screen.

## Implementer report

## Review

### Codex implementation

- content/prototype/scene.json and simulation/fixture_test.cpp: the stock
  assertion failed with the old 10000 value. Checked every level.
- simulation/{world.hpp,mine_test.cpp,economy_test.cpp,human_test.cpp}:
  dry conversion and capacity failed, then attack_mine and hp were missing.
  Ruins did not hold their ground and grouped attackers stalled. All now pass,
  including both teams, worker deaths, capped rewards and the 4800 tick boundary.
- bridge/extension.cpp and game/{economy.gd,economy_test.gd,fog_test.gd}:
  no T button, then the Hero stopped behind a Peasant. Both inputs now pay
  150 gold. Fog tests caught stale countdowns between frames and missing
  panel text. Windowed Godot showed Run dry, Rebuilding 240 s, Last seen
  at 238 s and 650 stock on return. Updated game and simulation READMEs.
- game/verify.sh passed, Hub 119 unit and 119 e2e passed, zero content errors.

### Reviewer (Codex) 1

1. simulation/world.hpp:1133 exposes permanent mine destruction through
   can_build under fog. Use remembered terrain in the preview and validate
   actual ground before construction.

Clean 018bb23 passed game/verify.sh, Hub unit 119, e2e twice 119, content
validation and encoding checks.

### Revision 1 (Codex)

simulation/mine_test.cpp:373 failed when the preview turned valid for unseen
ruins. simulation/world.hpp uses remembered mine footprints for previews
and checks actual ground before payment. The test now builds only after
scouting. game/verify.sh, Hub 119 unit, 119 e2e and content validation passed.

### Reviewer (Codex) 2

1. simulation/world.hpp:290-293 cancels a march as soon as a mine is
   destroyed outside vision. Continue toward the last known location until
   the team sees it again. Cover both teams.

Preview fixed. Clean 489f42c passed game/verify.sh, windowed inspection,
Hub 119 unit, e2e 119 twice, content validation and encoding.

### Revision 2 (Codex)

simulation/mine_test.cpp:399 failed comparing positions with and without
a hidden destruction. simulation/world.hpp now keeps the march until sight
or knowledge of the loss. Both sides passed, as did game/verify.sh, Hub
119 unit, 119 e2e and content validation.

### Reviewer (Codex) 3

Approved 816e2c4. Clean game/verify.sh, windowed checks, Hub 119 unit,
119 e2e twice, validation and encoding passed. Follow-up in T090.
