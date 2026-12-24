---
id: T222
title: Dwarf Berserker T-pose, helmet, forearm blade and views
status: review
implementer: claude
reviewer: claude
branch: claude/T222-dwarf-berserker-views
depends_on: [T221]
area: [art]
scope: [content/art/dwarves/dwarf-berserker/**, art/models/dwarves/dwarf-berserker/**, art/pipeline/styles/dwarves.md, tasks/T222-dwarf-berserker-views.md, tasks/T221-dwarf-berserker-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Look at body, helmet and blade of the Dwarf Berserker in the Hub and go on to the 3D model, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from `concept/character` v002
(VA02), the T-pose body without gear, each gear piece alone and four sides of
each. Steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body`, `helmet` and `blade`, 2048 px, strict front.
- [x] Four sides of each in `views/`, one height per item, heights compared
      with guide lines.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark steps `gear` and `views`.

## Implementer report

- Ours, not in the concept: the head (leather hood, short beard), hidden by the
  helmet in the game; the slim banded bracers; back plate, side straps and calf
  straps; the hollow of the blade where the forearm lies.
- The hands are closed fists, not open as in other T-poses: he never holds
  anything, so step 7 need not close them.
- One blade, for the left arm (spikes to his left when the arm hangs). Mirror it for the
  right arm. Its hollow guard goes round the outside of the forearm, as the
  concept shows it from the front and from behind. In the T-pose the spikes
  point up and the cutting edge down.
- The shoulder plates with their spikes stay on the body and must follow the
  upper arm; check them with both arms raised.
- The image generator refused the spike side of the blade. Left and right are
  Blender renders by `art/models/dwarves/dwarf-berserker/blade_views.py`; their
  darkness was set to the front by hand afterwards. The iron is plainer than in
  the front. A repaint was not possible: Codex reached its image limit at about
  09:10, for about 10 hours.
- Mirrored: right side of body and helmet, back of the blade.
- Known: the helmet is a little squarer from the side than from the front; faint
  fine texture on leather and iron.
- When fitting: the head inside the helmet can be removed in the light model.

## Review

Self-review by Claude; no independent reviewer ran.
