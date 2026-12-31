---
id: T713
title: Units go round obstacles, spread to the flanks before contact, and hold a chosen formation
status: review
implementer: claude       # the owner asked in chat, 2026-12-31
reviewer: codex
branch: claude/T713-battle-formations
depends_on: [T706, T708, T710]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, unreal/scripts/**, content/mechanics/**, content/mechanics-map/control.json, content/ui/layout.json, content/playtests/**, tasks/T713-*, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: try "Army against army" with F and tell what still gets stuck
---

## Goal

Owner, 2026-12-31 (chat), after a fight of Dwarves against Orcs on the bench of T710:

- Runelords behind Ballistas killed their target, had to come nearer and only pushed forward against the Ballistas. A unit
  must find its way round what stands in front of it.
- When the armies meet, many of the rear ranks are stuck. Those who will not fit in front must turn to the flanks before the
  shock. One or another may still wait for his turn.
- The player chooses a formation, as in Age of Empires and other RTS: rectangle, two flanks and others.

## Causes found

- The way of a unit comes from the nav mesh, which knows buildings and ground only. A standing unit with something to do is
  solid (T325) and in no way. The push to the side gets past one body, not out of a pocket between two or a row.
- A fighter takes the nearest enemy in a straight line. Whether he can get there is only found out by standing there.
- `WarFormation` has the Block only.

## Acceptance checks

- [x] Movement: a walker goes round a row of solid units of its own side. Seen failing first.
- [x] Combat: a Runelord behind busy Ballistas gets into range. Seen failing first.
- [x] Combat: rear ranks take open places at the sides before the lines meet; fewer stuck than before, measured on the same fights.
- [x] Formations: chosen by button and by key, both tested, kept for later orders and seen on the bench.
- [x] Films or pictures of Dwarves against Orcs looked at.

## Report

- Ways round (`RTSUnitWay`): walkers pass solid units; a fighter looks for a free place beside an enemy, also on the flanks.
- Nine formations, button Formation or F. A group sent to an attack forms up first, five seconds at most.
- Measured: stuck 23, 52 and 23 % before, 7, 9 and 13 % now; table in `content/playtests/2026-12-30-combat-lab.md`.
- Tests: `Base.StepAside.WayRound`, `BehindEngines`, `RoundsAFrame`, `Combat.NextFight`, `TooNear`, `Battle.Ranks.*`, `Base.Formations`,
  `Base.FormUp`, `Hud.Screen.Formation`. Looked at in the game on L_Field: Two Flanks form, march, meet.
- `critic-architecture` asked for changes. Done: a pause between searches and a limit of ground questions, enemies weighed only when
  needed, squads with two destinations keep them, no turning back to form up, Defensive units keep to their post (no test of its own),
  units on walls close no ground, F closes the page, numbers of the rules in `formation.json`. Not done: Formation keeps its button
  before Aggressive and Defensive when room is short, because the owner asked for it. The mended version was not reviewed again.
- Not done: turning a formation with the arrow keys; a least range of engines that lets them step back.
