---
id: T296
title: Minotaur T-pose, flail and views
status: review
implementer: claude
reviewer: claude
branch: claude/T296-minotaur-views
depends_on: [T225]
area: [art]
scope: [content/art/minotaurs/minotaur/**, content/art/minotaurs/style.json, art/concepts/minotaurs/minotaur/**, art/models/minotaurs/minotaur/**, tasks/T296-minotaur-views.md, tasks/T225-minotaur-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at views/body and views/flail (VA01) in the Hub; start the 3D or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from `concept/character` v001
(VA02), the T-pose body without gear, each gear piece alone and four sides of
each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body` and `concept/flail`, 2048 px, strict front.
- [x] Four sides of each in `views/`, one height per item, heights compared
      with guide lines.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- Body drawn with Codex ImageGen; prompts in `art/concepts/minotaurs/minotaur/`.
- One gear piece: the flail. Coat, belt and wrist rope stay on the body.
- The image generator refused the flail (safety filter), once. It is rendered
  in Blender by `art/models/minotaurs/minotaur/flail_views.py`, with sizes
  measured on option A: 1.34 m long in all, ball 30 cm without studs.
- Flail, ours: the chain hangs from the end of the grip by a bronze cap and
  ring (in option A it hangs under the grip); studs on all four sides, 13 in
  all, where option A shows one ring of them. Plainer surfaces than the body.
- Right side of the body: the left one mirrored, only the rope painted out.
  Dew claws the generator put on the back view were removed: no other view has them.
- Ours, not in the concept: side seams of coat and breeches.
- Known: faint fine texture on felt and hide. The far coat edge shows in the
  side views.
- For the next steps: the script already builds the flail as a solid, which may
  serve instead of Tripo. The chain needs its own bones or a stiff pose, to be
  decided in step 7. The coat is open: check it at the armpits and thighs when
  rigging; close the hand round the grip (9.8 cm thick).
- Wrote `content/art/minotaurs/style.json` from the approved concept (left by T225).

## Review

Self-review by Claude; no independent reviewer ran.
