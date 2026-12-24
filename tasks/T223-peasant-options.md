---
id: T223
title: Three Human Peasant options and a proposed look for Humans
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T223-peasant-options
depends_on: [T159]
area: [art]
scope: [content/art/humans/peasant/**, tasks/T223-peasant-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner request from the Hub Flow (2026-12-24): three clearly different ideas of
the Human Peasant (WBC2 AHBX) for the owner to pick one. Humans have no style
yet: propose their look; `style.json` comes from the approved unit.

## Acceptance checks

- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png` and `in-game.png`
      and a title, in the main Hub, in review.
- [ ] Each battle picture shows a Dwarf Infantry and skeletons to compare size.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
