---
id: T168
title: Join the Dwarf Infantry (tier 1) and give it the shared skeleton
status: review
implementer: claude
reviewer: claude
branch: claude/T168-fixes
depends_on: [T165]
area: [art]
scope: [art/models/dwarves/dwarf-infantry/light/**, art/pipeline/skeletons/**, art/pipeline/tools/humanoid_rig.py, art/pipeline/README.md, content/art/dwarves/dwarf-infantry/**, tasks/T168-dwarf-rig.md, AGENTS.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 2
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v005 and rig/body v006 of the Dwarf Infantry in the Hub.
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

- 5,784 triangles, 23 bones, 2048 px colour, normal and ORM. No Tripo credits.
- `verify_rig.py` passes: structure, weights and four poses (ready, step, axe
  raised, strike). The skin stretches at most 7 cm on one edge.
- Provisional sizes, for the owner to confirm: 1.40 m without the hat (1.48
  with it), axe 0.50 and shield 0.62 of that height.
- The poses are tests. Idle, Walk, Attack and Death are step 8.
- Not imported in Unreal yet (step 9).

### Second round (owner's review, 2026-12-23)

- Eyes: they were flattened to fit the hat. Nothing below the brim moves now.
- Hat: tilted 12 degrees back, 13% narrower and 10% lower, forehead free.
- Holes: they came with the Tripo light body (T165) and were missed there.
  `repair_body.py` closes them and paints the patches from the high model. It
  also straightens the coat hem and moves the rags under the arms inside.
- Shield: longer strap and grip; the elbow no longer comes through.
- `verify_rig.py` now checks for holes and for the body coming through the
  shield. Both checks fail on the first version.

## Review

Checked by the implementer only; no independent reviewer ran.
