---
id: T721
title: Own speed near the enemy, and catching who runs
status: review
implementer: claude       # the owner asked in chat, 2026-12-31
reviewer: codex
branch: claude/T721-charge-at-own-speed
depends_on: [T713, T719]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, content/mechanics/formation.json, content/mechanics-map/control.json, content/playtests/2026-12-30-combat-lab.md, tasks/T721-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: fight Humans against Dwarves in "Army against army"; say if the Knights set off too early or too late (charge-cells)
---

## Goal

Owner, 2026-12-31 (chat): a Catapult got away from a Griffon, and Knights in a group stay at the speed of the slowest for the whole fight.
Within some range of an enemy every unit gets its own speed back. See how other games do it.

## Causes

- An order to a group kept the speed of the slowest until it ended, also in pursuit: 286 cm/s for a Knight or Griffon that has 571.
- Whoever strikes by hand flew or ran to where the enemy had been, stopped there and asked for a new way: 30 cm short, again and again.
  At its own speed too a Griffon never struck a Catapult on the run.

## Acceptance checks

- [x] A unit with an enemy unit within 16 cells (32 m; the longest shot is 14) goes at its own speed, 3 s after the last one at that of
      the group again. All units, moves and attacks, both players. `charge-cells`, `charge-seconds` in `content/mechanics/formation.json`.
- [x] A Griffon and a Knight sent with a Catapult each catch and destroy a Catapult that runs (`UWarCombat::Lead`).
- [x] Tests `Combat.OwnSpeed` and `Battle.Ranks.Charge`, seen failing first. Humans against Dwarves: march 302 cm/s; charge 571, before 283.

## Other games

- Age of Empires II: a formation has the speed of its slowest (openage notes). What happens at the attack was not found in a source.
- Total War: a unit runs up and charges at a set distance from its target (players and mods, no official number).
- WBC2: slowest speed until the order ends; Ctrl lets each go at its own (`control/group-speed`, now "changed").

## Report

- Balance values not changed. Fast units now arrive first and alone: sent against 10 Giants, 20 Griffons still die within some seconds.
- No independent reviewer.
- A new worktree has no `Content/`: without it units are stand-ins that walk by the engine, and tests of movement mislead. Copy it first
  (`agents/README.md`).
