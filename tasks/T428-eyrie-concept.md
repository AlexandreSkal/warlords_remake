---
id: T428
title: Final concept of the Dwarf Eyrie, levels 1 to 3
status: in_progress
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
- [ ] `concept/level-2` and `concept/level-3` have the same pictures, linked to `concept/character`.
- [ ] Every part of `wbc2-details.md` of each level and every detail of VA01 are there.
- [ ] Places, size and cameras of `scale/blockout.py`; units of one size at all levels.
- [ ] The three levels side by side are told apart from above at once.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
