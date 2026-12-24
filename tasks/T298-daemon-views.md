---
id: T298
title: Daemon T-pose, wing, whip and views
status: review
implementer: claude
reviewer: claude
branch: claude/T298-daemon-views
depends_on: [T246]
area: [art]
scope: [content/art/daemons/aade/**, content/art/daemons/style.json, art/concepts/daemons/daemon/**, tasks/T298-daemon-views.md, tasks/T246-daemon-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at views/body, views/wing and views/whip (VA01) in the Hub; start the 3D or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from `concept/character` v001
(VA05), the T-pose body without gear, each gear piece alone and four sides of
each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body`, `concept/wing` and `concept/whip`, 2048 px, strict front.
- [x] Four sides of each in `views/`, one height per item.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- Drawn with Codex ImageGen at 1254 px, enlarged to 2048. Prompts and scripts in
  `art/concepts/daemons/daemon/`: `run_image.sh` draws one picture,
  `finish-views.py` aligns and cleans all of them.
- The wings are a piece of their own: in T-pose the arms would cover them, and
  the body gets the whole picture. One wing is made, the other is its mirror.
  `concept/body` also has `with-wings.png`, only to see the parts together: size
  and place are those of VA05.
- Mask, belt, cloth and claws stay on the body.
- Body, left: the first drawing had the head too high; an edit lowered it. Right:
  the left mirrored, the spur painted out (it is only on the left wrist).
- Wing, back: the front mirrored, with bones and blue paint, because the game
  camera sees the wings from behind. Ours: the root, hidden in VA05.
- Wing, right (inner edge): the image generator refused it twice (safety
  filter, false alarm). `wing-right.py` computes it from the front with the
  outline of the left view: right shape, coarse detail.
- Whip: straight and round, so its four sides are the same picture. It is thin
  (1:28): if Tripo breaks it, model it in Blender. It needs its own bones to coil.
- Belt: studs at the sides, none at the back.
- Wrote `content/art/daemons/style.json` from the approved Daemon (left by T246).
- For step 7: the shared skeleton has no wing bones, and the wings alone need some.

## Review

Self-review by Claude; no independent reviewer ran.
