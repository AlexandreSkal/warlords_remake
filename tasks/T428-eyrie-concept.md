---
id: T428
title: Final concept of the Dwarf Eyrie, levels 1 to 3
status: review
implementer: claude
reviewer: claude
branch: claude/T428-eyrie-concept
depends_on: [T427]
area: [art]
scope: [content/art/dwarves/eyrie/**, art/concepts/dwarves/eyrie/**, tasks/T427-eyrie-options.md, tasks/T428-eyrie-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve or comment on concept/character, level-2 and level-3 of the Eyrie in the Hub
---

## Goal

The owner picked option A, "Fiel: Ninho de Palha e Seis Ovos" (VA01), on 2026-12-26: refine it into
`concept/character` with its rock detail and size, then raise it to `concept/level-2` and `concept/level-3`
on the same plot, after BAE1 and BAE2.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] `concept/level-2` and `concept/level-3` have the same pictures, linked to `concept/character`.
- [x] Every part of `wbc2-details.md` of each level and every detail of VA01 are there.
- [x] Places, size and cameras of `scale/blockout.py`; units of one size at all levels.
- [x] The three levels side by side are told apart from above at once.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved the three concepts.

## Implementer report

- **Modelled and rendered, not drawn**, as the Workshop (T422): `character/eyrie.py` builds the solid of each level.
  Stones, first nest and boulders are the same pieces at every level that has them.
- Level 1: places of the scale guide; VA01 stood about 15 % too large in the game picture. The rock has finer
  beds than VA01. The small boulder is half hidden by the square stone. Eggs reach 7.6 m.
- Level 2: nest 1.6 m higher; tall pointed wedges and three large boulders in place of the folds; the neck of level 1 stays on top.
- Level 3: level 2 plus the rock hood, a second nest with five eggs, and its ledge.
- The dwarves have 1.40 m and the Eagle 2.6 m, as in the guide of the options. In the match the building is 0.62 times
  as large (T420), so the units will look about 1.6 times larger beside it than here.
- To settle in the game step: the second nest hangs in the air to x 4.8 m (the plot goes to 5) and 0.2 m past its front; the two stones in
  front pass the plot by 0.4 m, as in the options.
- The backs are guesses: WBC2 shows one side only.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
