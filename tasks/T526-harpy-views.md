---
id: T526
title: Harpy body, wing and views
status: review
implementer: claude
reviewer: claude
branch: claude/T526-harpy-views
depends_on: [T520]
area: [art]
scope: [content/art/dwarves/aaha/**, art/concepts/dwarves/aaha/**, art/pipeline/styles/dwarves.md, tasks/T526-harpy-views.md, tasks/T520-harpy-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the body, the wing and their views of the Harpy in the Hub, or ask for a new version.
---

## Goal

Owner request from the Hub Flow (2026-12-27): from `concept/character` v001 (VA02), the T-pose
body without gear, each piece alone and the four sides of each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body`: T-pose, strict front, without wings; `concept/wing`: one wing alone.
- [x] `views/body` and `views/wing`: four sides each, 2048 px, white.
- [x] `check_views.py` passes: the sides match each other, and the legs those of VA02.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then mark `gear` and `views`.

## Implementer report

- She has no gear. Body and wing apart, as for the Firebat; the right wing, the left is its mirror.
- Codex ImageGen was tried once and is at its limit until 19:49. Front and wing are composed from the drawing of VA02;
  side and back are two Tripo multiview tasks (no credits by its rules), corrected. How: `art/concepts/dwarves/aaha/views/README.md`.
- Known: side and back come from 1024 px and are softer than the front; the hand from its tip is a rough fist; the shank
  is thicker from the side than from the front (VA02 wants it very thin); the hair is a little longer behind than at the sides.
- The hands: backs to the front, as when the arms of VA02 are raised. The pipeline asks for palms down: turn the wrists in the rig.
- `check_views.py`: the end of the garment is 19.5 of 1024 px lower behind than in front and from the side (limit 20);
  outline of front and back 0.905 (limit 0.90), the hair and the calves differ most.
- Guesses: thickness and curve of the wing, its two edges.
- Still open from T519: in WBC2 and in our balance she does not belong to the Dwarves.

## Review

Self-review by Claude on enlarged pictures and `check_views.py`; no independent reviewer ran.
