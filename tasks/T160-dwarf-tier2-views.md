---
id: T160
title: Four-side views of the Dwarf Infantry tier-2 axe and helmet
status: review
implementer: claude
reviewer: claude
branch: claude/T160-dwarf-tier2-views
depends_on: [T158]
area: [art]
scope: [content/art/dwarves/dwarf-infantry/**, tasks/T158-dwarf-tier2-concepts.md, tasks/T160-dwarf-tier2-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Review views/helmet-t2 v001 and views/axe-t2 v001 (Version list, Tier 2, in the helmet and axe cards of Views).
---

## Goal

Owner (2026-12-23): approved both tier-2 concepts and asked for their four views.

## Requirements

1. `views/helmet-t2` and `views/axe-t2`: front, left, back, right, 2048 px,
   white background, one height per piece.
2. The front is the approved concept, unchanged.
3. No 3D.

## Implementer report

Codex ImageGen drew the helmet's left and back; right is left mirrored. The
generator refuses axes, so the axe views are composed from the approved front:
left shows the hammer face, right the cutting edge. Thicknesses are a guess.

## Review

Checked by the implementer only; no independent reviewer ran.
