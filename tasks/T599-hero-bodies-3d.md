---
id: T599
title: Views and 3D models of the Axe Woman and the Rune Elder
status: done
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
2. High detail and light models of body and weapon (steps 5 and 6).
3. The weapon stays a model of its own; the standard is that of the Dwarf Hero.

## Acceptance checks

- [x] Four sides of each body looked at against the approved concept.
- [x] High detail models looked at from every side against the views.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

- Views drawn by Codex (`art/concepts/dwarves/hero-looks/views/`); front and back agree 90.6 % (Axe Woman) and 93.9 % (Elder).
  The right side of the Elder is his left one mirrored.
- High models: one Tripo run each, no second try. Light models: `art/models/dwarves/hero-bodies/README.md`; `verify.py` passes,
  5,981 and 5,977 triangles with weapon and standard, limit 6,000.
- Portrait of the Young Champion: `hero-portraits` option I, v002.
- Steps `tripo` and `light` are not marked: they wait for the owner. Not rigged, not seen in Unreal. No independent reviewer ran.

## Review
- Owner, 2026-12-28: the bodies look human. Done again in T600; the weapons are kept.
