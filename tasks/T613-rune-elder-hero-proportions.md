---
id: T613
title: Rune Elder with the proportions of the first Dwarf Hero
status: review
implementer: claude
reviewer: claude
branch: claude/T613-rune-elder-hero-proportions
depends_on: [T604]
area: [art]
scope: [content/art/dwarves/dwarf-hero-rune-elder/**, art/models/dwarves/dwarf-hero-rune-elder/**, art/models/dwarves/hero-bodies/**, tasks/T604-rune-elder-rig.md, tasks/T613-rune-elder-hero-proportions.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept or refuse the new body of the Rune Elder in the Hub (model/body and model/light v003, model/assembled and rig/body v002), before the clips
---

## Goal

Owner request (2026-12-28), with a picture of the first Dwarf Hero: the Rune Elder is a bit of a caricature and out of proportion; rework the 3D to follow that body.

## Acceptance checks

- [x] Side by side at the same height, head, shoulders, belt and width follow `dwarves/dwarf-hero`; same face, clothes and texture (`compare-hero-before-now.png`).
- [x] Light model, joined model and skeleton made again: 5,914 triangles, 31 bones, the rod a mesh of its own; `verify.py` passes.
- [x] Four test poses looked at: hands reach, nothing goes through the robe, no cloth shows on the fur.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts it; then `blender` is marked.

## Implementer report

One smooth warp of the high model, no new generation: `art/models/dwarves/dwarf-hero-rune-elder/high/hero_shape.py`; the rest in `../rig/README.md` there. `make_light.py` has a new optional argument for fur collars; without it the bake is as before. Not seen in Unreal.

## Review

Self-review by Claude, by eye and `verify.py`; no independent reviewer ran.
