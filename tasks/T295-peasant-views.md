---
id: T295
title: Human Peasant T-pose, pick hammer and views
status: review
implementer: claude
reviewer: claude
branch: claude/T295-peasant-views
depends_on: [T226]
area: [art]
scope: [content/art/humans/peasant/**, content/art/humans/style.json, art/concepts/humans/peasant/**, tasks/T295-peasant-views.md, tasks/T226-peasant-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at views/body and views/hammer (VA01) in the Hub; start the 3D or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from `concept/character` v001
(VA02), the T-pose body without gear, each gear piece alone and four sides of
each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body` and `concept/hammer`, 2048 px, strict front.
- [x] Four sides of each in `views/`, one height per item, heights compared
      with guide lines.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- Drawn with Codex ImageGen; prompts in `art/concepts/humans/peasant/`.
- One gear piece: the pick hammer of option A. The sheathed knife stays on the
  body: it is part of the belt and he never draws it.
- Right side of the body: the left one mirrored, only the knife painted out. The
  drawn right side was dropped: scaly leather. Hammer back: the front mirrored.
- The width of the hammer's side views was scaled (15 % and 2 %) so that the
  handle is equally thick in all four.
- Ours, not in the concept: the back seam and side seams of the jerkin, the
  back of the trousers without patches.
- Known: faint fine texture on leather and trousers in the side views, to watch
  in the 3D texture. The wide sleeves are open tubes: check the armpits when
  rigging, and close the hands round the hammer in step 7.
- Wrote `content/art/humans/style.json` from the approved Peasant (left by T226).

## Review

Self-review by Claude; no independent reviewer ran.
