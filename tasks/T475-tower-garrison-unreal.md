---
id: T475
title: Units inside a tower in the Unreal game
status: review
implementer: claude
reviewer: codex
branch: claude/T475-tower-garrison-unreal
depends_on: []
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/mechanics/**, content/mechanics-map/**, content/ui/layout.json, reverse-engineering/notes/combat.md]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Play with a tower and accept or send back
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

## Started by the owner, 2026-12-27

He asked to measure damage and range of the towers in WBC2, to check there who may go
in, the bonuses and what decides the type of damage, and to do the same here.
WBC2 changed two points of this task: infantry goes in too, and the type is
that of the highest Combat. Unload is O as in WBC2, not X. See
`reverse-engineering/notes/combat.md`, "Towers and their garrison".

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

- [x] Tests: enter, fifth unit refused, each bonus, unload, fall of the tower.
- [x] Unload by click and by key in `Game/Hud/WarScreenTest.cpp`.
- [x] Values come from `content/`; the cards of the mechanics map get their new
  `unreal` state in the same commit.
- [x] `unreal/scripts/build_and_test.sh Warlords.Game` passes.

## Implementer report

- Right click sends up to four into an own finished tower; the rest stops outside.
  Values and the list of who may go in: `content/mechanics/garrison.json`.
- Inside: no orders, no harm, hits back twice as fast, still in the army count. Out by O,
  the button, a click on one, or with 30 hits less when the tower falls.
- Panel of an own tower: Combat, Speed, Damage with its type and Range, each with what the
  garrison adds, and who is inside. An enemy does not see it.
- Damage of the tower was already that of WBC2 (30, piercing). Its range was too
  long: 13 cells from its middle, now 12 as in WBC2, 22.1 m from its wall
  against 22 m of the Crossbow. The Mortar follows the same rule.
- The computer does not put units into towers; it does count the longer range of
  a tower that holds some.
- Not seen in WBC2, only read in its program: the exact distance at which a tower opens fire.
- Not done: the triple bonus of a hero with the Dwarven Treasure set (no items yet).
- Clicks and keys looked at with `check_hud.sh` and `HUD_STEPS`: four go in, fire damage with
  a Runelord inside, one let out by a click, all by O.
- Not reviewed by an independent critic.

## Review
