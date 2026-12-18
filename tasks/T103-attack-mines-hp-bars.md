---
id: T103
title: Right-click attacks enemy mines; HP bars appear only when damaged
status: done
implementer: claude
reviewer: claude
branch: claude/T103-attack-mines-hp-bars
depends_on: [T102]
area: [gameplay]
scope: [simulation/**, bridge/**, game/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Mines behave like other buildings, and the screen stays clean.

## Requirements

1. Right-click on an enemy mine with units selected is an attack order.
2. For everything with HP (units, buildings, mines, temples): the bar is
   hidden at full HP, appears on the first damage and hides again when
   healing or repair restores full HP. The selection panel always shows HP.

## Acceptance checks

- [x] Test: right-click on an enemy mine queues an attack.
- [x] Test: bar hidden at full HP, shown after damage, hidden after repair.

## Implementer report

Claude, 2026-12-18. Commit `e1e8d26`.

Behaviour:
- Right-click on a visible enemy mine with units selected attacks it with the
  whole group, Hero included (V still converts); Shift queues it after the
  current orders. Status: "Attacking the gold mine" / "Attack the gold mine
  next". Neutral mines keep the Hero's convert order, own mines keep Peasants
  going inside. A remembered enemy mine under fog cannot be attacked (as with
  T); the right-click then falls through to an ordinary move.
- Floating bars: units, buildings, temples, walls and mines show a bar only
  while below full health (`main.gd position_bars`); the old "above 25
  actors" rule is folded into it. Mines got a bar (grey neutral, green own,
  red enemy) fed by `mine_view`, so fog still shows only the last seen health.
  The selection panel keeps "x / y HP"; mine details now always list
  "x / y HP" (life bar stays hidden for mines, as before).
- Simulation: `attack_mine_group`, `queue_attack_mine`, `Command::Raze`;
  bridge binds both and adds the mine's maximum health as column 9 of
  `deposits()`/`mine_view()`.
- `content/mechanics/hp-bar-visibility.json` status: implemented.

Tests (failing first, then passing):
- `simulation/mine_test.cpp` `a_group_attacks_an_enemy_mine`: first failure
  was the missing `attack_mine_group`/`queue_attack_mine`.
- New `game/health_bar_test.gd` (in `verify.sh`): bars hidden at full health
  for units, buildings, temple and mine; Knight's bar shown after the first
  hit and hidden after the White Mage heals it to full; panel shows HP;
  right-click on an enemy mine attacks it, its bar appears, Shift queues the
  second mine, both razed, rebuilt mine has no bar. First failures: "Bar shown
  at full health: 1" and missing mine "Health" node.
- `economy_test.gd`: `deposits()` row has the new max HP column.
- `make -C simulation test` and `game/verify.sh`: "Simulation and desktop
  checks passed".

Open: there is no building repair in the simulation yet; bars hide again on
healing and on mine rebuild. Hero right-click on an enemy mine no longer
converts it (owner: attack exactly like enemy buildings).

## Review

Claude coordinator review: simulation tests and game/verify.sh rerun on pc-gamer, green. Merged. No independent reviewer ran. Building repair does not exist yet; added to T104 (repair is one of the queued commands).
