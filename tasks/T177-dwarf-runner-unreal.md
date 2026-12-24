---
id: T177
title: Bring the Dwarf Runner into Unreal, light
status: review
implementer: claude
reviewer: claude
branch: claude/T177-dwarf-runner-unreal
depends_on: [T151, T172]
area: [art, gameplay, hub]
scope: [unreal/scripts/**, unreal/units/**, unreal/NOTES.md, unreal/captures/**, art/pipeline/**, content/art/**, hub/server/unit-standard.js, hub/test/**, tasks/**, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: See the Dwarf Runner in L_TerrainLook (or model/assembled v002 in the Hub) and approve model/assembled v002.
---

## Goal

Owner (2026-12-23): approved, take it to Unreal, and check that no requirement
is missing to be sure it is light.

## Result

| | Dwarf Runner | Limit |
|---|---|---|
| Triangles, near | 5,477 | 6,000 |
| Versions by distance | 4 (5,477 / 2,463 / 984 / 382 triangles) | 3 |
| Vertices, farthest | 518 | 600 |
| Meshes, materials | 1, 1 | 1, 1 |
| Bones | 23 | 35 |
| Textures | colour 2048, normal and ORM 1024 | none set |

- `import_light_unit.py` and `unreal/units/*.json` do the same for the next
  units made by the ten steps.
- Missing requirement found: nothing checked that a unit is drawn together
  with its army on the GPU. The audit records it (`instanced`) and the Hub
  warns.
- Speed 400 cm/s: balance speed 8, twice the Dwarf Infantry's 4 (200 cm/s).

## Validation

- Hub test failed before the change; all 221 pass.
- Unreal audit: no warning for the Runner.
- `check_light_unit.py`: 20 of 20 drawn on the GPU in one group, own
  skeletons do not tick, clicks 20 of 20, runs at 400 of 400 cm/s.

## Known limits

- No texture limit in the standard; proposed: 2048 colour, 1024 the rest.
- Death and the idle stretch are imported, but nothing plays them yet.
- Checked by the implementer only; no independent reviewer ran.
