---
id: T529
title: Firebat with a slimmer body and larger wings, joined and rigged again
status: review
implementer: claude
reviewer: claude
branch: claude/T529-firebat-slim
depends_on: [T527]
area: [art]
scope: [art/models/dwarves/aafb/**, content/art/dwarves/aafb/**, tasks/T527-firebat-rig.md, tasks/T529-firebat-slim.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the new shape and rig of the Firebat (VA02 of model/light, model/assembled and rig/body) in the Hub, or ask for changes.
---

## Goal

Owner, in chat (2026-12-27), about the versions of T527: before the rig, make the body a little slimmer and the wings a little larger.

## Acceptance checks

- [x] Body slimmer, wings larger, compared side by side with the version before.
- [x] Joined and rigged again on that shape; `verify.py` passes on the blend and the FBX.
- [x] New versions of `model/light`, `model/assembled` and `rig/body` in the Hub as review; the old ones stay.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- Body behind the neck 20% less wide and high, same length; head and ears unchanged. Wings 15% larger. Span 2.6 to 2.88 m.
- `light/slim.py` makes the new light set from the accepted one; `rig/firebat.py` moves mouth and bones with the same functions.
- 5,026 triangles, 18 bones, as before. Most stretch 7.3 cm, wings up.
- The approved concept and views and the Tripo models keep the old proportions: nothing was drawn or generated again.
- Not seen in Unreal.

## Review

Self-review by Claude, by eye and with `verify.py`; no independent reviewer ran.
