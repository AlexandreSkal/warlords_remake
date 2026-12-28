---
id: T575
title: Dwarf Hero in high detail
status: review
implementer: claude
reviewer: claude
branch: claude/T575-dwarf-hero-high-model
depends_on: [T572]
area: [art]
scope: [content/art/dwarves/dwarf-hero/**, content/art/unit-standard.json, art/models/dwarves/dwarf-hero/high/**, art/concepts/dwarves/dwarf-hero/views/build_parts.py, art/pipeline/README.md, art/pipeline/styles/dwarves.md, tasks/T575-dwarf-hero-high-model.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: accept model/body, standard, hammer and headband (VA01) in the Hub, or ask for a change
---

## Goal

Owner request in the chat (2026-12-27): the high detail model of the Dwarf Hero (art step 5), with his standard.
New rule of the owner: every hero needs a standard.

## Acceptance checks

- [x] High detail of body, standard, hammer and head band, compared with the approved views.
- [x] The rule of the standard is in `unit-standard.json` and `art/pipeline/README.md`.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo`.

## Implementer report

- Body: one Tripo run. Standard, hammer and head band: the Blender solids of the approved views, exact, no credit spent.
- Known faults and what the light model must put right: `art/models/dwarves/dwarf-hero/high/README.md`.
- The rule is written, not checked by the Hub. The other heroes have no art yet.
- `build_parts.py`: one variable renamed, so that `make_high.py` can run it; same shapes.

## Review

Self-review by Claude, by eye against the views; no independent reviewer ran.
