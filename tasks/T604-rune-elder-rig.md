---
id: T604
title: Join and rig the Rune Elder
status: review
implementer: claude
reviewer: claude
branch: claude/T604-rune-elder-rig
depends_on: [T600]
area: [art]
scope: [content/art/dwarves/dwarf-hero-rune-elder/**, art/models/dwarves/dwarf-hero-rune-elder/**, art/models/dwarves/hero-bodies/README.md, art/models/dwarves/dwarf-hero/rig/banner.py, art/pipeline/tools/join_unit.py, tasks/T604-rune-elder-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept or refuse model/assembled and rig/body of the Rune Elder in the Hub, before the clips
---

## Goal

Owner request, by the button of the Hub (2026-12-28): bake, join and rig the light Rune Elder on the shared skeleton (art step 7).

## Acceptance checks

- [x] Body and standard one mesh with one material, the rod a mesh of its own (owner, 2026-12-28); within 6,000 triangles, 35 bones and the texture limits (`verify.py` passes: 5,952 and 31).
- [x] Shared skeleton unchanged; rod and standard on bones of their own, the cloth of the standard on six.
- [x] Four test poses: both hands reach, nothing goes through robe or head, the standard stands on the ground, the boots stay under the robe.
- [x] `banner.py`, now also a function, gives the Dwarf Hero the same bones and weights as his approved `rig/body` v002.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts it; then `blender` is marked.

## Implementer report

How, and notes for steps 8 and 9: `art/models/dwarves/dwarf-hero-rune-elder/rig/README.md`. Not seen in Unreal.

## Review

Self-review by Claude, by eye and `verify.py`; no independent reviewer ran.
