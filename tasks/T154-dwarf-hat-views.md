---
id: T154
title: Sheepskin hat and four-side views of the Dwarf Infantry
status: review
implementer: claude
reviewer: claude
branch: claude/T154-dwarf-hat-views
depends_on: [T152]
area: [art]
scope: [content/art/dwarves/dwarf-infantry/**, tasks/T154-dwarf-hat-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Review the hat, T-pose, axe and shield concepts and the four views cards in the Hub.
---

## Goal

Owner (2026-12-23): first the hat in place of the helmet; then, with helmet,
axe, shield and character settled, the views with the sides. 3D starts only
after another chat finishes.

## Requirements

1. `concept/helmet` v002 (hat) and `concept/body` v002 (T-pose, no hat).
2. `views/body`, `views/helmet`, `views/axe` v002 and `views/shield` v003:
   front, left, back, right at one height, 2048 px, white background.
3. No 3D and no Tripo model.

## Implementer report

- Codex ImageGen drew hat, body and shield side. It refused the axe
  ("violence"); Tripo multiview gave three-quarter sides, not used. The axe
  edges are composed from the approved front.
- Shield (owner, 2026-12-23): bends across the width only, like a roof tile.
  `views/shield` v004 replaces the domed sides of v003. Depth is 12 % of the
  height; build the 3D to it.
- Open: tier-2 axe and helmet still have the old look.

## Review

Checked by the implementer only; no independent reviewer ran.
