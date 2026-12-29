---
id: T618
title: Propose a larger Etheria, with the land of WBC2 in the middle, as 3D terrain
status: review
implementer: claude      # session opened by the owner, 2026-12-28 and 2026-12-29
reviewer: claude
branch: claude/T618-etheria-terrain
depends_on: [T097]
area: [art, data]
scope: [art/models/world/**, content/art/ui/etheria-map/**, tasks/T618-*, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at /game/ui, Map of Etheria; say if the lands, their size and the names go on
---

## Goal

Owner, 2026-12-28: realistic models of the map of Etheria that replicate the terrain of the original.
Owner, 2026-12-29: replicate the map but with more land, for more stages; a proposal based on WBC2's. Tripo may be tried, in the
last browser tab open in Orca.

## Requirements

1. The 67 provinces of WBC2 keep their shape and place; new land only outside the old map.
2. Real 3D terrain from the picture of the original, not a painting: height map for Unreal and a Blender scene.
3. The proposal in the Hub, as review: the whole map, the provinces, views from near.

## Acceptance checks

- [x] `verify.py`: old land is where it was, every province old and new is one stage that can be reached.
- [ ] The owner sees the proposal in the Hub.

## Implementer report

- `art/models/world/etheria/`: scripts, plan (`world.json`) and `README.md`. 118 provinces: 67 of WBC2, 51 new in nine lands.
- `verify.py` passes: 99.49 % of the old map agrees with the WBC2 picture (coast, lakes, rivers), every name of WBC2 stands on its
  province, all 118 can be reached from Siria by land or sea route.
- Hub, for review: `ui/etheria-map`, option A (3D terrain, 10 pictures) and option B (the finish of Tripo, 3 pictures).
- Heavy files in `~/Projects/warlords-media/world/etheria/`: `etheria.blend`, `height.png` (16 bits), textures, prompts of Tripo.
- Tripo Studio: driven in the last tab of Orca, asked for by the owner; three free pictures, credits unchanged (42). Another session used the
  account at the same time, so the count of the page (24 to 44) is not only ours.
- Open: not seen in Unreal; a few borders between old and new land still run straight in the east; the terms of Tripo forbid automated
  access (T620), so no queue on it. No test was written first: `verify.py` came after the first terrain.

## Review

No independent reviewer ran.
