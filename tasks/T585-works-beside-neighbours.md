---
id: T585
title: Works give way to neighbours, no upgrade button among the orders
status: review
implementer: claude
reviewer: codex
branch: claude/T585-works-beside-neighbours
depends_on: [T569]
area: [gameplay, art]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/**, unreal/scripts/ue/**, content/balance/buildings/dwarves.json, content/mechanics-map/construction.json, unreal/NOTES.md, PROGRESS.md, tasks/**]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build wall to wall beside a Citadel and raise its level
---

## Goal

The owner (2026-12-27), after T569: the ground kept free around a base, as the Citadel, is far larger than what it takes; free
more of it. And remove the button that upgrades a base from its orders: the original has it only in the page of the building.

## Requirements

1. Buildings may stand wall to wall beside any building of any level.
2. The works of a level, and the site of a new building, do not stand in a neighbour or a mine.
3. The next level is asked for by its card and key in the page of the building, and nowhere else.

## Acceptance checks

- [x] `Buildings.Room`: wall to wall, and how far the works may reach, also turned and beside a mine.
- [x] `Hud.Grid`, `Hud.Screen.*`: no button; U does nothing before K; levels rise by card and by key.
- [x] Seen in a match: a Citadel in work alone, with one neighbour and with two.

## Implementer report

- `FWarPlot::Limit`, `UWarBuilding::FreeForWorks`, `ARTSBuilding::SetFree`; `surface()` and `own_site()` in `import_building.py`.
- Removed: `footprint.room`, the yellow ground, the order `upgrade`. The page K keeps its card.
- The tests were written with the code, not seen to fail first.
- Beside a neighbour the blocks go up without a crane. Two works side by side may still touch each other in the gap between.
- The unused clay Citadel (`Citadel`, without a style) keeps its old site material.

## Review

Self-review by Claude; no independent reviewer ran.
