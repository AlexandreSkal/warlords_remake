---
id: T468
title: Final concept of the Dwarf Brewery
status: review
implementer: claude
reviewer: claude
branch: claude/T468-brewery-concept
depends_on: [T464]
area: [art]
scope: [content/art/dwarves/brewery/**, art/concepts/dwarves/brewery/**, tasks/T464-brewery-options.md, tasks/T468-brewery-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve concept/character (VA02) in the Hub, or ask for changes
---

## Goal

The owner picked option A, "Fiel: Colmeia de Barro e Telha Dourada" (VA01), on 2026-12-26: refine it into
`concept/character`, the finished building, with its wall detail and its size.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 22 parts of `wbc2-details.md` and every detail of VA01 are there.
- [x] Places, size and cameras of `scale/blockout.py`.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`.

## Implementer report

- **Modelled and rendered, not drawn**, as the Trading Post (T462): `character/character.py` builds the solid with the clay,
  shingles, iron, paint and light of the Trading Post and the Workshop. `render_character.sh` renders the four views at once.
- Changed from VA01: the timber ring is twelve straight mitred beams, as WBC2 has it, not a smooth hoop; the tower roof
  bulges more, as in WBC2; the clay has the soft uneven layers of the rest of the base; the turret has a pale lip.
- Kept from VA01 against WBC2: the ball on the tower pole is pale gold.
- No iron dome, as in the options: WBC2 has wooden shingles on hall and tower.
- Size: 11.7 m wide, 7.4 m high with the poles, 11.9 m deep with barrels and rail; the cells are 14 x 10 m, so the hall passes them
  by 0.45 m in front and behind, and barrels and rail by up to 1.4 m in front. To settle in the game step.
- Team colour: only the arch, as in WBC2. From behind just its edge shows. A blue band under the tower roof, as in VB01, would
  solve it, but it is not in the option the owner picked, so it is a question for the owner.
- The back stays a guess: WBC2 shows one side only.
- For the next stages: every object has the name of its part in `o["part"]`. The solid has 0.87 million points.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
