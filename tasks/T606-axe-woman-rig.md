---
id: T606
title: Join and rig the Axe Woman
status: review
implementer: claude
reviewer: claude
branch: claude/T606-axe-woman-rig
depends_on: [T600]
area: [art]
scope: [content/art/dwarves/dwarf-hero-axe-woman/**, art/models/dwarves/dwarf-hero-axe-woman/rig/**, art/models/dwarves/dwarf-hero/rig/banner.py, tasks/T606-axe-woman-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body of the Axe Woman in the Hub; go on to the animation or ask for changes.
---

## Goal

Owner request from the Hub (2026-12-28): bake, join and rig the light Axe Woman on the shared skeleton (art step 7).

## Acceptance checks

- [x] Body and standard in one mesh and one material; the axe a mesh of its own on `weapon_r`, as the owner decided.
- [x] Within 6,000 triangles (5,517 and 440), 35 bones (34) and the texture limits; shared skeleton unchanged (`verify.py` passes).
- [x] Four test poses: both hands reach, no piece goes through the trunk, the standard stands on the ground, the cape swings free.
- [x] `banner.py` still gives the Dwarf Hero his bones: his `verify.py` passes.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts it.

## Implementer report

How, and notes for step 8: `art/models/dwarves/dwarf-hero-axe-woman/rig/README.md`. Not seen in Unreal; the clips are step 8.

## Review

Self-review by Claude, by eye and `verify.py`; no independent reviewer ran.
