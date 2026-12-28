---
id: T579
title: Light model of the Dwarf Hero
status: review
implementer: claude
reviewer: claude
branch: claude/T579-dwarf-hero-light-model
depends_on: [T575]
area: [art]
scope: [content/art/dwarves/dwarf-hero/**, art/models/dwarves/dwarf-hero/**, tasks/T579-dwarf-hero-light-model.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/light VA01 of the Dwarf Hero in the Hub and accept it or ask for changes.
---

## Goal

Owner request in the chat (2026-12-27): the light model of the Dwarf Hero (art step 6) from the four accepted high detail models.

## Acceptance checks

- [x] All pieces together within 6,000 triangles; body 2048 px, others 1024 px (`verify.py` passes: 5,980).
- [x] Compared by eye with the high models, close up and at game size.
- [x] The faults noted in T575 are put right (plate, steel, sash, brow, size of the head band).
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted it; `light` marked.

## Implementer report

How, known fault and notes for step 7: `art/models/dwarves/dwarf-hero/light/README.md`. Pieces are still apart. Not seen in Unreal.

## Review

Self-review by Claude, by eye against the high models; no independent reviewer ran.
