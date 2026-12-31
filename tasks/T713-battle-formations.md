---
id: T713
title: Units go round obstacles, spread to the flanks before contact, and hold a chosen formation
status: in-progress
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
waiting_on:
owner_action:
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

- [ ] Movement: a walker goes round a row of solid units of its own side. Seen failing first.
- [ ] Combat: a Runelord behind busy Ballistas gets into range. Seen failing first.
- [ ] Combat: rear ranks take open places at the sides before the lines meet; fewer stuck than before, measured on the same fights.
- [ ] Formations: chosen by button and by key, both tested, kept for later orders and seen on the bench.
- [ ] Films or pictures of Dwarves against Orcs looked at.
