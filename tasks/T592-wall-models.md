---
id: T592
title: The four sides and the 3D models of the walls, in the game
status: review
implementer: claude
reviewer: codex
branch: claude/T592-wall-models
depends_on: [T570, T578, T591]
area: [art, gameplay, docs]
scope: [art/models/common/walls/**, content/art/common/walls/**, content/ui/pictures/**, content/mechanics-map/construction.json, unreal/scripts/**, unreal/NOTES.md, unreal/WarlordsSpike/Source/**, tasks/T592-wall-models.md, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at common/walls in the Hub, then draw both walls and a gate in a match; approve or say what to change
---

## Goal

Owner, 2026-12-27: "preço ok, pode seguir com as vistas e os modelos 3D". The walls of the approved concept (`common/walls`,
`concept/character` v003) stand in the match in place of the plain shapes.

## Requirements

1. Four sides, building stages, detailed and light models, film of the work in the Hub, for stone and wood.
2. Pieces that lock on straight and aslant lines; square blocks at ends, corners and gates; steps up to the blocks.
3. The colour of the side, the work as it grows, leaves of the gate that shut when it is locked, own rubble.
4. Inside the limits of `content/art/building-standard.json`.

## Acceptance checks

- [x] `Buildings.Walls.Models`: which pieces a block, section, corner, gate and site show, and where they point.
- [x] Pictures of a match: stone, wood, aslant, gate, site.
- [ ] The owner approves `model/assembled`.

## Implementer report

- Made in Blender from code, as the common mines, not in Tripo: pieces have to lock to the centimetre.
- No crane on the site of a wall, unlike other buildings: a piece is 2 m long. Scaffold and unfinished courses instead.
- The pictures on the cards come from the models. The painted style of the other cards (T587) is still to be made.
- `Buildings.Walls.Models` was written before the first build of the code, so it was never seen failing for want of it; its
  first run failed on the wooden wall, which took the pieces of stone.

## Review

Self-review by Claude; no independent reviewer ran.
