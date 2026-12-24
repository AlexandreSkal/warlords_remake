---
id: T207
title: Join the Dwarf Crossbow and give it the shared skeleton
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T207-dwarf-crossbow-rig
depends_on: [T203]
area: [art]
scope: [art/models/dwarves/dwarf-crossbow/rig/**, content/art/dwarves/dwarf-crossbow/**, tasks/T203-dwarf-crossbow-3d.md, tasks/T207-dwarf-crossbow-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. Body, hat, quiver and
crossbow in one mesh with one texture set, on the shared humanoid skeleton.

## Requirements

1. One mesh, one material, at most 6,000 triangles, 2048 px colour.
2. The shared skeleton (`art/pipeline/skeletons/humanoid.json`), no fingers.
3. The crossbow is held by the stock in the right hand and can be aimed with the
   left hand under it, without the hands or the stock going through the body.

## Acceptance checks

- [ ] `verify.py` passes on the blend and on the exported FBX.
- [ ] Bent in carry, aim, reload and stride poses and looked at from the game camera.
- [ ] `model/assembled` and `rig/body` in the Hub as review.

## Implementer report

## Review
