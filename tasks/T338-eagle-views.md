---
id: T338
title: Eagle body and views
status: review
implementer: claude
reviewer: claude
branch: claude/T338-eagle-views
depends_on: [T321]
area: [art]
scope: [content/art/dwarves/aaeg/**, art/concepts/dwarves/aaeg/**, tasks/T338-eagle-views.md, tasks/T321-eagle-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the views of the Eagle in the Hub, or ask for drawn sides
---

## Goal

Owner request from the Hub Flow (2026-12-25): from `concept/character` v001 (VA02),
the body without gear and its four sides. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body`, 2048 px, strict front, legs and wings apart. No gear pieces: the
      Eagle has none (`wbc2-details.md`).
- [x] `views/body` with front, left, back and right in one scale, plus top and bottom.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- For a bird the T-pose is the glide of VA02: wings straight out, legs hanging.
- Front and top are the approved pictures. Left, back, right and bottom are rendered from
  a Blender solid (`art/concepts/dwarves/aaeg/views/solid.py`) with the outline of
  the approved front and top and their feathers on it. It covers 0.92 of the approved
  front outline and 0.96 of the top.
- Codex ImageGen was at its limit (until 2026-12-25 19:05) and `agy` too (2026-12-31).
  Tripo's multiview pictures were tried twice (no credits by its rules) and not used: three-quarter
  views instead of sides, a tail that was not blue, folded wings.
- Simpler than VA02, so `soft_fail`: head in profile, eye, beak, yellow legs, belly.
  With the limit back, `left-large.png`, `back.png` and `bottom.png` can be redrawn
  over the solid, keeping the outline.
- The depth of head and body is ours: no approved picture shows the profile.
- For the 3D step: the wings are thin from the four sides. Turn the bird upright for
  Tripo (top and bottom as its front and back), or start from `solid.py`.
- The solid uses flat cards for the feathers: it is not a model for the game.

## Review

Self-review by Claude on enlarged pictures; no independent reviewer ran.
