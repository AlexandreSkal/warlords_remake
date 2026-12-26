---
id: T462
title: Final concept of the Dwarf Trading Post
status: review
implementer: claude
reviewer: claude
branch: claude/T462-trading-post-concept
depends_on: [T460]
area: [art]
scope: [content/art/dwarves/trading-post/**, art/concepts/dwarves/trading-post/**, art/concepts/dwarves/armory/solid/field.py, tasks/T460-trading-post-options.md, tasks/T462-trading-post-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve concept/character (VA02) in the Hub, or ask for changes
---

## Goal

The owner picked option A, "Fiel: Casa em L e Porta de Presas" (VA01), on 2026-12-26: refine it into
`concept/character`, the finished building, with its wall detail and its size.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 24 parts of `wbc2-details.md` and every detail of VA01 are there.
- [x] Places, size and cameras of `scale/blockout.py`.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`.

## Implementer report

- **Modelled and rendered, not drawn**, as the Workshop (T422): `character/character.py` builds the solid with the clay,
  iron, planks, paint and light of the Workshop. `render_character.sh` renders the four views at once.
- Changed from VA01: the blue band is 0.29 m wide instead of 0.23, to be seen from the game camera; the clay has the soft uneven layers
  of the rest of the base; the skull is a little larger; the awning is 10 % larger than in the guide and 0.4 m to the right, clear of the cart.
- No iron dome, as in the options: WBC2 has only wooden shingles here.
- Dwarves are 2.24 m (T420). Size: 17.9 x 16.7 m, 5.9 m high with the chimneys; the cells are 18 x 16 m, so cart shafts and corner of the roof
  pass them by about 0.35 m. The yard counts as occupied. To settle in the game step.
- The back stays a guess: WBC2 shows one side only.
- `armory/solid/field.py`: `battlefield` takes `reach` and `tufts_of_grass`, so that the grass reaches the edges of the picture. The defaults are the old values.
- For the next stages: every object has the name of its part in `o["part"]`. The solid has 1.4 million points; most are the ten pillars and the shingles.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
