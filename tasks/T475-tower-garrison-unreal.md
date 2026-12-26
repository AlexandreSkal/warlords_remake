---
id: T475
title: Units inside a tower in the Unreal game
status: blocked
implementer: codex
reviewer: codex
branch: codex/T475-tower-garrison-unreal
depends_on: []
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/mechanics/**, content/mechanics-map/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Say when to start it (backlog)
---

## Goal

Owner, 2026-12-26: what the Godot prototype had and Unreal does not becomes a
task. Up to four units go into a tower, make it stronger and come out again.

## Context

- Cards `construction/garrison`, `construction/garrison-bonus` and
  `control/tower-garrison` have the WBC2 rule: 4 small or medium land units, not
  selectable or hurt inside, 30 damage each if the tower falls.
- What each adds: basic infantry speed 1, combat 3; advanced infantry 2 and 6;
  basic missile damage 10, range 1; advanced missile or caster 20 and 1; Hero
  speed 2, combat 6, damage 20, range 2. The attack type follows the units inside.
- The map card `construction/towers` says the tower does not shoot yet. Check
  the code: without its own shot there is nothing for a garrison to improve,
  so the shot comes first.
- The prototype let the crew of a fallen tower out unharmed (a guess of T080);
  WBC2 hurts them, and that is what counts here.
- Prototype: `simulation/tower_test.cpp`, `game/selection_panel.gd`; T080.
- Read the prototype with `git show godot-final:<file>`; it is a reference, not
  code to copy (T144, T473).

## Requirements

1. Right click with units on an own finished tower sends them in, up to four;
   the rest stay outside. Fliers, machines and large units are refused.
2. Inside they leave the map, still count for the army limit, and add the
   bonuses, with values in a mechanic of `content/mechanics/`.
3. The panel of the tower shows who is inside. Unload by button and key (X in
   the prototype) lets all out; a click on one lets out that one.
4. A tower that falls puts them out with 30 damage each.
5. The computer player may ignore garrisons; say so in the report.

## Acceptance checks

- [ ] Tests: enter, fifth unit refused, each bonus, unload, fall of the tower.
- [ ] Unload by click and by key in `Game/Hud/WarScreenTest.cpp`.
- [ ] Values come from `content/`; the cards of the mechanics map get their new
  `unreal` state in the same commit.
- [ ] `unreal/scripts/build_and_test.sh Warlords.Game` passes.

## Implementer report

## Review
