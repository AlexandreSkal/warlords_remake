---
id: T198
title: Dwarf Crossbow T-pose, gear apart and four sides
status: review
implementer: claude
reviewer: claude
branch: claude/T198-dwarf-crossbow-views
depends_on: [T195]
area: [art]
scope: [content/art/dwarves/dwarf-crossbow/**, art/models/dwarves/dwarf-crossbow/**, art/pipeline/README.md, art/pipeline/styles/dwarves.md, tasks/T198-dwarf-crossbow-views.md, tasks/T195-dwarf-crossbow-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Look at the four sides of body, hat, quiver and crossbow in the Hub; start the next stage or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): from `concept/character` v003,
the T-pose body without gear, each gear piece alone and four sides of each.

## Acceptance checks

- [x] `concept/body`, `helmet` (hat), `quiver`, `crossbow` v001 in review.
- [x] `views/` of the same four pieces, 2048 px, front, left, back, right.
- [x] Sides match: same height and scale; knife only on his left, strap from
      his left shoulder to his right hip, tear of the hat on his right.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark steps `gear` and `views`.

## Implementer report

- The quiver strap and the knife stay on the body; the quiver is a separate
  piece with two loops that sit on the strap.
- `views/crossbow` front is the crossbow from above. The image generator
  refused its sides, so left and back are rendered from a plain solid with
  the outline and materials of the front (`crossbow_views.py`). Stock depth,
  butt and trigger are our guess, and the surface is plainer than the front.
- The body right side is drawn, not mirrored. In the back view the hands come
  from a second drawing, because the first one showed the thumbs.

## Review

Self-review by Claude; no independent reviewer ran.
