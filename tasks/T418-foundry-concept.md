---
id: T418
title: Final concept of the Dwarf Foundry
status: review
implementer: claude
reviewer: claude
branch: claude/T418-foundry-concept
depends_on: [T415]
area: [art]
scope: [content/art/dwarves/foundry/**, art/concepts/dwarves/foundry/**, art/concepts/dwarves/armory/solid/field.py, tasks/T415-foundry-options.md, tasks/T418-foundry-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve or comment on concept/character of the Foundry in the Hub
---

## Goal

The owner picked option A, "Fiel: Forno, Roda e Serra" (VA01), on 2026-12-25: refine it into
`concept/character`, the finished building, with its wall detail and its size.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with
      `--from concept/option-a@v001`.
- [x] All 24 parts of `wbc2-details.md` and every detail of VA01 are there.
- [x] Places, size and cameras of `scale/blockout.py`.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`.

## Implementer report

- **Modelled and rendered, not drawn**, as the Armory (T366) and the clay Citadel: `character/character.py`
  builds the solid, `character/render_character.sh` makes both pictures in about two minutes. Clay, iron
  and light come from the Armory, so both look like one base.
- Corrected from VA01, towards WBC2: the saw is one plate with 20 flat slanted teeth, not claws; the arch has
  seven blocks, not eleven; the rolls are ochre-yellow again; the creases of the wall are short and broken.
- Made to work: nothing still stands in the space that the wheel and the blade sweep (`touching()` in the
  script finds no point). For that the blade moved back 0.4 m and the slot of the table is 3.5 m long.
- Kept: outline, places, paddles, hoop, rivets (14 and 20), bolts, blue only on the ring. 14.1 m wide, 8.2 m high.
- Depth on the ground: y -6.3 to 6.9 m, past the 12 m of its cells by the table leg (0.3 m) and the back
  legs of the saw (0.9 m), nearly as in the scale guide. To settle in the game step.
- No smith carries timber, as two did in VA01: there is no such clip. They only show the scale.
- The back stays a guess. Nothing is seen that carries the back beam of the table, as in WBC2.
- `field.py` of the Armory takes other people, their clips and the end of the path; its defaults are unchanged.
- For the next stages: every object has the name of its part in `o["part"]`.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
