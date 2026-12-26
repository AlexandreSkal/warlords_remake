---
id: T482
title: Final concept of the Dwarf College
status: review
implementer: claude
reviewer: claude
branch: claude/T482-college-concept
depends_on: [T481]
area: [art]
scope: [content/art/dwarves/college/**, art/concepts/dwarves/college/**, tasks/T481-college-options.md, tasks/T482-college-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve concept/character (VA02) in the Hub, or ask for changes
---

## Goal

The owner picked option A, "Fiel: Torre de Barro e Estrelas" (VA01), on 2026-12-26: refine it into
`concept/character`, the finished building, with its wall detail and its size.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 19 parts of `wbc2-details.md` and every detail of VA01 are there.
- [x] Places, size and cameras of `scale/blockout.py`: domes, turrets and door of the game picture lie where the guide has them.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`.

## Implementer report

- **Modelled and rendered, not drawn**, as the Brewery (T468): `character/character.py` builds the solid with the clay, iron,
  wood, paint and light of the Brewery and the Trading Post. `render_character.sh` renders the four views at once (3 minutes; 0.5 as scale: 25 s).
- Back in from WBC2, lost in VA01: the level crack in the shaft and the long scratches under the collar; the ribs are broader boards.
- Changed from VA01: soft uneven clay layers as in the rest of the base, rain streaks under the great dome and the collar, slabs that are solid down to the wall.
- Size: 14.2 m high, 6.6 m wide, 6.8 m deep with the rails, inside its 8 x 8 m cells. 8.9 m high in the match: it may hide units behind it, check in the game step.
- Team colour: only the door frame, as in WBC2. From behind just its edge shows. A blue band at the waist, as in VB01, would
  solve it, but it is not in the option the owner picked, so it is a question for the owner.
- The back stays a guess: WBC2 shows one side only.
- For the next stages: every object has the name of its part in `o["part"]`. The solid has 0.68 million points.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
