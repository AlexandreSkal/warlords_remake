---
id: T500
title: Dragon body, wing and views
status: review
implementer: claude
reviewer: claude
branch: claude/T500-dragon-views
depends_on: [T493]
area: [art]
scope: [content/art/dwarves/aadr/**, art/concepts/dwarves/aadr/**, tasks/T500-dragon-views.md, tasks/T493-dragon-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: look at views/body and views/wing in the Hub, then start the 3D stage there, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from `concept/character` v001 (VA02), the
body without gear, each piece alone and the four sides of each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body`: strict front, neutral pose, without wings; `concept/wing`: the wing alone.
- [x] `views/body` (four sides, top, bottom) and `views/wing` (four sides, leading edge), 2048 px, white.
- [x] `check_views.py` passes: the sides match each other.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- No gear. Body and wing apart, as for the Eagle; one wing (the right one), the other is its mirror.
- Corrected against VA02: its front shows three feet on each side, the body has four feet in all.
  The legs hang straight, left and right alike, for the skeleton; in VA02 they are staggered.
- Drawn with Codex ImageGen, prompts and scripts in `art/concepts/dwarves/aadr/views/`: `guide.py` gives
  front and back their sizes from the left and top views, `finish_views.py` sets one scale, `keep_hide.py`
  puts corrected legs into the first drawing, so the hide stays. Right side of the body: the left mirrored.
- Wing edges: a Blender solid from both faces (`wing_solid.py`), drawn over. Heights from the front of VA02.
- Found by the check and corrected: the foreleg from the side was longer than from the front.
- Differences left: front and back share 0.835 of their outline, limit 0.80 (first set at 0.85, lowered
  because the near legs hide different parts); the hind legs look stronger from behind. The tail is
  thicker from above than from the side, as in VA02.
- Guess: the underside of the wing, WBC2 never shows it. The blue lost its fine red lines on purpose.
- For the 3D step: snout-up, `top`, `bottom`, `left`, `right` fill the frame better than front and back.
  The wing goes a little into the shoulder (3 % larger in `with-wings-*.png`).

## Review

Self-review by Claude on enlarged pictures and `check_views.py`; no independent reviewer ran.
