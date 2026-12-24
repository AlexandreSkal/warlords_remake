---
id: T208
title: RuneLord T-pose, staff and views
status: review
implementer: claude
reviewer: claude
branch: claude/T208-runelord-views
depends_on: [T205]
area: [art]
scope: [content/art/dwarves/runelord/**, tasks/T208-runelord-views.md, tasks/T205-runelord-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Look at body and staff of the RuneLord in the Hub and go on to the 3D model, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from `concept/character` v003
(VA02), the T-pose body without gear, the staff alone and four sides of each.
Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body` and `staff`, 2048 px, strict front.
- [x] Four sides of each in `views/`, one height per item.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark steps `gear` and `views`.

## Implementer report

- Brow band, stone tablet and sash stay on the body; only the staff is apart.
- Same staff as the approved `staff.png`; the cracks and the bark are gone.
- Not seen in the final concept: the back of hair and sash (from option A), the
  greave straps behind the leg and the side of the staff (ours).
- Mirrored: right side of the body, back and right of the staff. So the
  scratches of the staff are mirrored too.
- The left view was shifted in height by script, up to about 2 % of the body,
  to match the front.
- Known: the brow band sits a little lower at the back, and the side shows more
  rivets on it than the front; faint fine pattern on sash, greaves and boots.
  Follow the front at the bake.
- For 3D: the sash ends hang free in front and behind; check them in the walk.
  The tablet lies over the middle braid. The wings are thin plates (about 3 cm).

## Review

Self-review by Claude; no independent reviewer ran.
