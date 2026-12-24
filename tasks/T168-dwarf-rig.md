---
id: T168
title: Join the Dwarf Infantry (tier 1) and give it the shared skeleton
status: review
implementer: claude
reviewer: claude
branch: claude/T168-dwarf-rig
depends_on: [T165]
area: [art]
scope: [art/models/dwarves/dwarf-infantry/light/**, art/pipeline/skeletons/**, art/pipeline/tools/humanoid_rig.py, art/pipeline/README.md, content/art/dwarves/dwarf-infantry/**, tasks/T168-dwarf-rig.md, AGENTS.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v004 and rig/body v005 of the Dwarf Infantry in the Hub.
---

## Goal

Owner (2026-12-23): the light model is approved, join everything and add the
skeleton. Tier 1 only.

## Requirements

1. Art step 7: body, hat, axe and shield in one mesh, one material, one
   texture set.
2. A skeleton shared by all humanoid units, without fingers, `Armature` with
   `root` on top.
3. Hands closed on the axe and on the shield grip.
4. The cloak, beard and coat follow the body in a step and in a strike.

## Implementer report

- 5,810 triangles, 23 bones, 2048 px colour, normal and ORM. No Tripo credits.
- `verify_rig.py` passes: structure, weights and four poses (ready, step, axe
  raised, strike). The skin stretches at most 7 cm on one edge.
- Provisional sizes, for the owner to confirm: 1.40 m without the hat (1.48
  with it), axe 0.50 and shield 0.62 of that height.
- The poses are tests. Idle, Walk, Attack and Death are step 8.
- Not imported in Unreal yet (step 9).

## Review

Checked by the implementer only; no independent reviewer ran.
