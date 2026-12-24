---
id: T254
title: Construction and production in Unreal
status: review
implementer: claude
reviewer: claude
branch: claude/T254-buildings
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/**, content/mechanics/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Building, training and research.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. Placing on the grid with every reason for a refusal; paying; builders; repair.
2. Sites that grow, finished buildings, levels of the Citadel; what each unlocks.
3. Queues, training, researches, rally points, refunds, army limit.
4. The Citadel uses BP_Citadel; the others light stand-ins, one shape each.

## Acceptance checks

- [x] Automation tests written first, one behaviour at a time, all green.
- [x] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

Claude, 2026-12-24, branch `claude/T254-buildings`. Rules in
`Game/Buildings/WarBuildings` (UWarBuildings), what a sheet says in
`WarBuildingPlan`, looks in `WarBuildingLook`. 15 tests, `Warlords.Game.Buildings`.

- Placing: grid, every refusal in words, no margin round buildings. The nearest
  builder walks there; on arrival it is checked again, paid and begun.
- Sites: one builder inside, hits follow the work, empty ones fall apart, any
  own builder or the Hero goes on. Engineering and Building skill change the time.
- Queue of 99 (T113), repeats, cancel, rally, five levels of the Citadel, all
  Dwarf units and researches, one titan, repair slow or fast, raze.
- Army limit: `content/mechanics/army-limit.json`, twice WBC2.
- Research: `content/mechanics/research.json` says what each adds. Speed, hits,
  building time and repair price work; `Learned` gives the rest to other systems.
- Nav mesh: `RuntimeGeneration=Dynamic` in `DefaultEngine.ini`. Tested with a mesh:
  units go round a new building, and its ground is free when it falls. The old map
  L_TerrainLook takes the setting without a rebuild.
- Looked at in L_TerrainLook, whole and half built. There a Citadel fits in 57 of
  676 places tried: woods, or more than 1 m of slope. A match map needs open,
  level ground at its starts.

First values, not from WBC2: 100 cm of slope under a building, 20 s of rubble,
60 cm from a wall to a new unit. A building keeps its share of hits when it gains
a level or Engineering. Merchant prices, the shots of towers, wall drawing, Trade and Brew are
not built. Two games over a network were not tested; a client that asks
`WhyNotPlace` without a nav mesh skips that check and the server decides.

## Review
