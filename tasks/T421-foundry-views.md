---
id: T421
title: Sides and stages of the Dwarf Foundry
status: review
implementer: claude
reviewer: claude
branch: claude/T421-foundry-views
depends_on: [T418]
area: [art]
scope: [content/art/dwarves/foundry/**, art/concepts/dwarves/foundry/**, tasks/T418-foundry-concept.md, tasks/T421-foundry-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: accept or comment on the sides and stages of the Foundry in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved `concept/character` (VA02) the four
sides of the finished Foundry, then the foundation (stage 1) and the half-built building (stage 2),
each with `sheet.png`, `in-game.png` and four sides. Same footprint and wall material; the sides
match. Style Original (WBC2). Steps `views` and `construction`.

## Acceptance checks

- [x] `views/body`, `views/stage-1`, `views/stage-2`: front, left, back, right, 2048 px.
- [x] `concept/stage-1`, `concept/stage-2`: `sheet.png` and `in-game.png`.
- [x] `stages/check_sides.py`: sides match; stages inside the outline of the finished building, same clay.
- [x] One crane, stock in rows, every worker busy.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted them; then mark `views` and `construction`.

## Implementer report

- Rendered in Blender from the solid of VA02, no image generator: the same pieces in all pictures.
  `stages/stages.py`, `render_all.sh`; what each stage has: "Sides and stages" in `wbc2-details.md`.
- `check_sides.py`: opposite sides mirrored 99.6 % or more; at most 0.32 % of a stage outside the finished
  outline; colour of the clay within 5 of 255. The stages keep the footprint; the trestles pass it by 0.2 m.
- The left side, where the drum hides behind the crag, has no colour check; its outline has.
- `character.py` got `ROLL`, which closes the upper rim on its inside; VA02 is not changed by it.
- Known: in stage 1 a rough splinter of rock stands beside the place of the arch; to clean in the 3D step.
- The finished building still passes its 12 m of cells by 0.3 m in front and 0.9 m behind, as in VA02.
- T420, merged while this was rendered, shows buildings 0.62 times as large in the match. The art keeps its 2 m a cell; only the
  Smiths of the two `in-game.png` still have the older size (1.40 m, as in VA02; now they would be 2.24 m).

## Review

Self-review by Claude, looking at every picture; no independent reviewer ran.
