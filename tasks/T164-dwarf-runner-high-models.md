---
id: T164
title: High detail models of the Dwarf Runner
status: review
implementer: claude
reviewer: claude
branch: claude/T164-dwarf-runner-high-models
depends_on: [T161]
area: [art]
scope: [content/art/dwarves/dwarf-runner/**, tasks/T161-dwarf-runner-views.md, tasks/T164-dwarf-runner-high-models.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Look at model/body, model/satchel and model/rope in the Hub and approve them.
---

## Goal

Owner (2026-12-23): everything of the Runner is approved, start the 3D in
Tripo. This also lifts the "other units wait" note for the Runner. Art step 5
(`tripo`): one high detail model per piece, only the source of the detail.

## Acceptance checks

- [x] Body, satchel and rope generated from their approved four views.
- [x] Each checked from four sides and close up, with sheets in the Hub.
- [ ] Owner approves the models; then mark step `tripo`.

## Implementer report

- Three Tripo multiview runs, one take each, about 105 credits by the
  reference table (45 + 30 + 30); same settings as T162.
- Triangles: body 992k, satchel 493k, rope 500k.
- To fix in the bake: the blue is darker than the concept, a white shiny spot
  on the left eyebrow, some blue on the neck at the collar.
- The rope strands and the braids are far too fine for 6,000 triangles; keep
  their outline and bake the strands.

## Review

Self-review by Claude; no independent reviewer ran.
