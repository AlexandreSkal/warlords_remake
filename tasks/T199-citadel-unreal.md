---
id: T199
title: Dwarf Citadel in Unreal, built in the game camera
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T183-citadel-3d
depends_on: [T183]
area: [art, unreal]
scope: [unreal/**, art/models/dwarves/citadel/**, content/art/dwarves/citadel/**, content/art/building-standard.json, PROGRESS.md, tasks/T199-citadel-unreal.md]
validation: [manual, automated]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

Owner (2026-12-24): "aprovado, pode ir para Unreal". Step 8 of the building
steps: the Citadel in the game, seen being built, beside the units.

## Requirements

1. Finished Citadel with at least three versions by distance, one material.
2. Construction driven by one progress number; it can stop at any moment.
3. Moving fire, chimney smoke and warm lights.
4. It stands in `L_TerrainLook`, units walk round it.

## Acceptance checks

- [ ] C++ tests pass; triangles and versions inside the building limits.
- [ ] Pictures and film from the game camera in the Hub (`model/assembled`).
- [ ] Owner approves.
