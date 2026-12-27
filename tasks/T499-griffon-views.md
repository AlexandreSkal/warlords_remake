---
id: T499
title: Griffon body, wing and views
status: review
implementer: claude
reviewer: claude
branch: claude/T499-griffon-views
depends_on: [T495]
area: [art]
scope: [content/art/dwarves/aari/**, art/concepts/dwarves/aari/**, art/pipeline/styles/dwarves.md, tasks/T499-griffon-views.md, tasks/T495-griffon-concept.md, PROGRESS.md]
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

- [x] `concept/body`: strict front, neutral stance, without wings; `concept/wing`: the wing alone.
- [x] `views/body` and `views/wing`: front, left, back, right, 2048 px, white.
- [x] `check_views.py` passes: the sides match each other and VA02.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- No gear. Body and wing apart, as for the Eagle and the Daemon; one wing, the other is its mirror.
- Codex ImageGen drew front, left and back of the body and both faces of the wing. The first ones were too wide
  and too short in the torso; `body_guides.py` set the proportions of VA02 and they were redrawn.
- Right side: the left one mirrored. The far legs are hidden behind the near ones, so both sides agree.
- Wing edges: computed from both faces and a thickness of ours (`finish_views.py`), rough up close.
- Guess: the underside of the wing. WBC2 never shows it. It is greyer, with whole brown feathers
  from the line to the edge, not only brown ends as above.
- For the 3D step: the wing goes a little into the shoulder (`together.png` has it 8 % larger than on the sheet
  of VA02 to close the gap). In `views/wing`, `left` is seen from the root, `right` from the tip.

## Review

Self-review by Claude on enlarged pictures and `check_views.py`; no independent reviewer ran.
