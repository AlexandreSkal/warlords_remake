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
max_attempts: 4
attempts: 4
needs_owner_approval: true
waiting_on: owner
owner_action: Look at /game/ui, Map of Etheria, options C (3D) and D (finish), both v003; say if the shape of the lands, the climates and the names go on
---

## Goal

Owner, 2026-12-28: realistic models of the map of Etheria that replicate the terrain of the original.
Owner, 2026-12-29: replicate the map but with more land, for more stages; a proposal based on WBC2's. Tripo may be tried, in the
last browser tab open in Orca.

## Requirements

Owner, 2026-12-29, second round: new land outside the mountains is too obvious. The mountains stay the frame and the map grows inside
them, with rivers, organic borders and climates that fit each civilization round its castle (snow for the Undead, burnt land and
swamp for the Daemons, drier parts). A globe was considered and dropped by the owner: nobody sees how near the end of the map is.

1. The 67 provinces of WBC2 are all there, in their places relative to each other; new land inside the mountains (second round).
2. Real 3D terrain from the picture of the original, not a painting: height map for Unreal and a Blender scene.
3. The proposal in the Hub, as review: the whole map, the provinces, views from near.

## Acceptance checks

- [x] `verify.py`: old land is where it was, every province old and new is one stage that can be reached.
- [ ] The owner sees the proposal in the Hub.

## Implementer report

Fourth round (options C and D, v003), the one to look at. The owner found the silver of the High Elves half dead:

- High Elves: green forest with golden trees among the green ones, climate `golden`. Solhaven went from the Wood Elves to the Dark Elves and
  is dark as they are; Duskside and Guardia, the heart of the isle, are green forest (`CLIMATES` in `plan.py`, climate `deepwood`).
- `verify.py` passes. One more free Tripo picture.

Third round (v002 of the same options). Asked for by the owner on 2026-12-29:

- The isle of the Fey is larger (three provinces, new: Queen's Bower); the Dragon's Maze and the isles by it are Fey too and lie closer
  (`moves` in `plan.py`; Corsair Isles became Wisp Isles). High Elves are silver, with silver birches; more woods there and at the Wood Elves.
- A climate no longer crosses a strait. 117 provinces, 50 new; `verify.py` passes. One more free Tripo picture (79 to 80 of 100).

Second round (v001 of the same options):

- `stretch.py` lays the old map on the world: the chains move out and keep about their width, what they enclose doubles in length.
  `plan.py` writes `world.json`: 116 provinces, 49 new, 24 of them cut from large old ones. `climates.py`: 17 climates, by realm.
- `verify.py` passes: 97.8 % of the old land is still land; land inside the mountains is 5.3 times what it was in map pixels, behind them 2.5;
  35 % of the old inner sea is new land; the 12 castles stand in the climate of their race; all 116 provinces can be reached.
- Heavy files in `~/Projects/warlords-media/world/etheria/inside/`. Option D is the world picture of option C
  finished in Tripo Studio, asked for by the owner: one free picture (77 to 78 of 100), credits unchanged (42); prompt in `inside/tripo/`.
  Compared by eye, laid over the render: the inner coasts match, the far north-west coast lies slightly further out.
- Open: not seen in Unreal; `verify.py` was changed after the new terrain, not before; the lands behind the mountains still have
  long, fairly straight outer coasts, as the edge of the paper of WBC2.

First round (options A and B), replaced by the second:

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
