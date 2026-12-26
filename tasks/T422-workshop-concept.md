---
id: T422
title: Final concept of the Dwarf Workshop
status: review
implementer: claude
reviewer: claude
branch: claude/T422-workshop-concept
depends_on: [T416]
area: [art]
scope: [content/art/dwarves/workshop/**, art/concepts/dwarves/workshop/**, tasks/T416-workshop-options.md, tasks/T422-workshop-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve or comment on concept/character of the Workshop in the Hub
---

## Goal

The owner picked option A, "Fiel: Duas Chaminés e Caveiras" (VA01), on 2026-12-25: refine it into
`concept/character`, the finished building, with its wall detail and its size.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with
      `--from concept/option-a@v001`.
- [x] All 20 parts of `wbc2-details.md` and every detail of VA01 are there.
- [x] Places, size and cameras of `scale/blockout.py`.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`.

## Implementer report

- **Modelled and rendered, not drawn**, as the Foundry (T418): `character/character.py` builds the solid
  and takes clay, iron, planks and light from the Foundry and the Armory. `render_character.sh`
  renders the four views at once.
- Corrected from VA01: the lower step of the foot is pale clay with a chipped edge, not clean grey stone;
  the heads of the racks have barbs, as in WBC2; building and dwarves have the size of the scale guide
  (VA01 drew both about 20 % too large in the game picture).
- Changed against the guide: chimneys 0.14 m further out, so that they do not cut into the
  dome; the right rack 0.7 m to the right, clear of the door frame; ramp 0.3 m longer.
- The dome is smooth iron as in the Armory, without the hammered dents of VA01 (the style asks for smooth).
- Size: 9.16 m high. On the ground x -3.85 to 4.55, y -4.53 to 3.85 m: a rack and the tip of the ramp pass
  the 5 x 4 cells (10 x 8 m) by 0.5 m in front. To settle in the game step.
- Small fault: a thin lit edge of clay shows where the slit meets the smoke hole.
- A lamp inside lights the clay behind the slit, as WBC2 shows it. The game needs its own way to do that.
- The back stays a guess: WBC2 shows one side only.
- For the next stages: every object has the name of its part in `o["part"]`.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
