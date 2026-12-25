---
id: T366
title: Final concept of the Dwarf Armory
status: review
implementer: claude
reviewer: claude
branch: claude/T366-armory-concept
depends_on: [T362]
area: [art]
scope: [content/art/dwarves/armory/**, art/concepts/dwarves/armory/**, tasks/T362-armory-options.md, tasks/T366-armory-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the final concept of the Armory (concept/character, VA02) in the Hub.
---

## Goal

The owner picked option A, "Fiel: Barro e Caveiras" (VA01), on 2026-12-25: refine it into
`concept/character`, the finished building, with its wall detail and its size.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with
      `--from concept/option-a@v001`.
- [x] All 19 parts of `wbc2-details.md` and every detail of VA01 are there.
- [x] Size and cameras of `scale/blockout.py`.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

- **Rendered, not drawn.** Codex has no image quota until 2026-12-25 19:06 and Antigravity none
  until 2026-12-31 (as found in T362, not asked again). `character/character.py` uses the solid of
  option A (`solid/armory.py`) and replaces only what was wrong; `character/render_character.sh`
  makes both pictures in about two minutes.
- Corrected from VA01: thin broken beds between the big creases, so the wall is layered rock and
  not folded skin; paler clay; pillars wider at the foot and leaning in more, inside the same
  outer edge (5.78 m); skirt in separate panels with thin joints; ramp with four worn steps;
  rust in fine specks on the domes; blue paint worn at the corners instead of speckled.
- Kept from VA01: outline, places, big creases, windows, skulls, racks. 12.1 m high.
- The ramp is about 10 cm longer and ends at y = -6.16 m, 16 cm past its 12 m of cells (VA01: about 5 cm).
- The back stays a guess: WBC2 shows only one side.
- For the next stages: every object has the name of its part in `o["part"]`, so the four sides
  and the construction stages can come from this solid, and it can be the high detail model.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
