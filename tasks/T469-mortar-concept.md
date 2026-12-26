---
id: T469
title: Final concept of the Dwarf Mortar
status: review
implementer: claude
reviewer: claude
branch: claude/T469-mortar-concept
depends_on: [T465]
area: [art]
scope: [content/art/dwarves/mortar/**, art/concepts/dwarves/mortar/**, tasks/T465-mortar-options.md, tasks/T469-mortar-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve concept/character (VA02) in the Hub, or ask for changes
---

## Goal

The owner picked option A, "Fiel: Ferro Liso e Madeira Clara" (VA01), on 2026-12-26: refine it into
`concept/character`, the finished building, with its detail and its size.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 19 parts of `wbc2-details.md` and every detail of VA01 are there.
- [x] Places, size and cameras of `scale/blockout.py`: the game picture laid over `guide-game.png` has the same outline.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`.

## Implementer report

- **Modelled and rendered, not drawn**, as the Workshop (T422): `character/character.py` builds the solid with the iron, planks, paint
  and light of the Workshop and the Foundry. `render_character.sh` renders the four views at once (about 3 minutes; 0.5 as scale: 30 s).
- Changed from VA01: wood less yellow, finer ribs on the hoses, a copper ring on each brass collar, and the notch of the beams as deep as in
  WBC2 and the guide.
- No clay, as in VA01: the original has no wall. Iron, copper and blue tie it to the base.
- The blue band is 0.65 m high and goes all around, so it needs no more width for the game camera.
- Size: 6.35 x 6.35 m on the ground, 5.3 m high, on 4 x 3 cells (8 x 6 m): about 0.2 m over at front and back. To settle in the game step.
- Guesses: the back, and the same hoses and knob on the hidden side (WBC2 shows one side only).
- For the next stages: every object has the name of its part in `o["part"]`; 0.55 million points. The barrel sinks a little into its two
  brackets; if it should ever move, they need a cut.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
