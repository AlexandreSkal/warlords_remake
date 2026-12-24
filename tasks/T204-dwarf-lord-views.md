---
id: T204
title: Dwarf Lord T-pose, helm, poleaxe and views
status: review
implementer: claude
reviewer: claude
branch: claude/T204-dwarf-lord-views
depends_on: [T202]
area: [art]
scope: [content/art/dwarves/dwarf-lord/**, tasks/T204-dwarf-lord-views.md, tasks/T202-dwarf-lord-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Look at body, helm and poleaxe of the Dwarf Lord in the Hub and go on to the 3D model, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from `concept/character` v002
(VA02), the T-pose body without gear, each gear piece alone and four sides of
each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body`, `helmet` (crest and mane included) and `poleaxe`, 2048 px,
      strict front.
- [x] Four sides of each in `views/`, one height per item.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark steps `gear` and `views`.

## Implementer report

- Ours, not in the concept: hair and ears under the helm, back plate, straps of
  the greaves behind the leg.
- The shoulder plates stay on the body and lie on the raised arms. In the rig
  they must follow the upper arm; check them in the two-handed swing.
- Poleaxe views: `left` shows the spike, `right` the edge of the blade, so that
  Tripo does not make two blades.
- Mirrored: right side of body and helm, back of the poleaxe.
- Known: in the helm's side view the nose guard ends a little lower than in the
  front; the side rivets of the poleaxe socket are not at quite the same heights
  as in the front; faint fine texture on iron and wood. The helm's cheek plates
  are a little longer than in the concept: fit them to the head in Blender.

## Review

Self-review by Claude; no independent reviewer ran.
