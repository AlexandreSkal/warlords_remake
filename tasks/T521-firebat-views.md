---
id: T521
title: Firebat body, wing and views
status: review
implementer: claude
reviewer: claude
branch: claude/T521-firebat-views
depends_on: [T517]
area: [art]
scope: [content/art/dwarves/aafb/**, art/concepts/dwarves/aafb/**, art/pipeline/styles/dwarves.md, tasks/T521-firebat-views.md, tasks/T517-firebat-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the body, the wing and their sides of the Firebat in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-27): from `concept/character` v001 (VA02), the body
without gear, each piece alone and the four sides of each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body`: strict front, neutral pose, without wings; `concept/wing`: the wing alone.
- [x] `views/body` (four sides, top, bottom) and `views/wing` (four sides, leading edge), 2048 px, white.
- [x] `check_views.py` passes: the sides match each other.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- No gear and no legs, so no T-pose. Body and wing apart, as for the Dragon; one wing (the right one), the other is its mirror.
- **Codex ImageGen was at its limit until 19:49 (Antigravity until 2026-12-31)**, so nothing new was drawn: one Blender
  solid wears the drawings of VA02 and every view is a render of it. How: `art/concepts/dwarves/aafb/views/README.md`.
- VA02 disagrees with itself in two places. Black stripe: follows the view from above, the side draws it lower. Ears:
  between the long ones of the front and the short ones of the side; the tips stand 28 above a back 267 high.
- Known: enlarged, the face is softer than a drawing, the mouth line has a small step at each corner and the eyes stand
  a little more to the sides; from the front the ears hide the black stripes. A redraw of the front with ImageGen can fix the face.
- Guesses: underside of the wing, belly, the low bulge at the shoulder.
- For the 3D step: the solid can be the high detail model; `build_firebat.py` saves it as .blend in seconds.
- Still open from T516: in WBC2 and in our balance it belongs to the Dark Dwarves and the Daemons.

## Review

Self-review by Claude on enlarged pictures and `check_views.py`; no independent reviewer ran.
