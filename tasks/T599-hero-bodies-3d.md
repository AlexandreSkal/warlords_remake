---
id: T599
title: Views and 3D models of the Axe Woman and the Rune Elder
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T599-hero-bodies-3d
depends_on: [T597]
area: [art]
scope: [content/art/dwarves/dwarf-hero-axe-woman/**, content/art/dwarves/dwarf-hero-rune-elder/**, content/art/dwarves/hero-portraits/**, art/concepts/dwarves/**, art/models/dwarves/dwarf-hero-axe-woman/**, art/models/dwarves/dwarf-hero-rune-elder/**, tasks/T599-hero-bodies-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner (chat, 2026-12-28): both final concepts are approved, go on with the 3D models. Redraw one portrait, the Young Champion: it
looked like a picture of an AI and not like a dwarf.

## Requirements

1. T-pose body without weapon and standard, four sides, the weapon alone (art steps 3 and 4).
2. High detail models of body and weapon (step 5).
3. The weapon stays a model of its own; the standard is that of the Dwarf Hero.

## Acceptance checks

- [ ] Four sides of each body looked at against the approved concept.
- [ ] High detail models looked at from every side against the views.
- [ ] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

## Review
