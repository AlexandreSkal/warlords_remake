---
id: T094
title: Common temples as convertible map buildings
status: todo
implementer: claude
reviewer: codex
branch: claude/T094-common-temples
depends_on: [T093]
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-17: the Common race in the Hub (T092) has the temples that
make dragons, angels, demons and elementals. Put them on the map as neutral
buildings that work like mines: whoever converts a temple trains its
creatures; if the enemy converts it, it becomes theirs; if it is destroyed it
comes back after some time.

## Context

WBC2 data (`reverse-engineering/extracted/xcr/System/Building.cfg`,
`[PRODUCTION]`, side H; units in `units-merged.json`):

| Temple | Code | Trains |
|---|---|---|
| Celestial Temple | BTCE | Archon (AAAR) |
| Dragon Temple | BTDR | Dragon (AADR) |
| Elemental Temple | BTEL | Air, Fire, Earth, Water Elemental (AAEA, AAEF, AAEE, AAEW) |
| Infernal Temple | BTIN | Daemon (AADE) |

Temples have 600 hits, armor 4 and no race. Unit prices: Archon 600 gold +
600 crystal, Dragon 1000 gold + 1000 crystal, Daemon 550 gold + 550 metal, Air
300 crystal, Earth 300 stone, Fire 100 metal + 250 crystal, Water 200 crystal.
Take hits, armor, damage, speed and flight from `units-merged.json`.
Mine conversion, attack and the 240 s rebuild are in `simulation/world.hpp`
(`Deposit`, `convert()`, `rebuild_ticks`). Reuse them; do not copy them.

## Requirements

1. The four temples start neutral on the sites T093 left free. One of each.
2. Hero and Palace convert a temple within reach, the same way and speed as a
   mine. Converting takes it from the enemy too, cancelling its queue.
3. The owner trains the temple's units from it (button and key, like other
   recruits), paying the WBC2 prices. Any race may use a temple.
4. Temples can be attacked. Destroyed, they stay a ruin and come back neutral
   after the mine rebuild time.
5. Fog: show the last seen owner, as for mines.
6. Red converts and uses temples within what it has explored.

## Acceptance checks

- Simulation tests that fail first: convert, train, enemy reconversion,
  destruction and return, red use.
- Every temple unit by button and by key in `game/economy_test.gd`.
- `game/verify.sh` passes; check on screen. Mark guesses (models, ranges).

## Implementer report

## Review
