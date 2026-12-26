---
id: T427
title: Three options of the Dwarf Eyrie, Original (WBC2)
status: review
implementer: claude
reviewer: claude
branch: claude/T427-eyrie-options
depends_on: [T233, T369, T372]
area: [art]
scope: [content/art/dwarves/eyrie/**, art/concepts/dwarves/eyrie/**, tasks/T427-eyrie-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three Eyrie options in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Eyrie (BAE0) with the fixed
roles of T233, in the building style `wbc2`. Level 1 only; levels 2 and 3 must follow on the same plot.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a title that starts
      with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Ninho de Palha e Seis Ovos | pass: 15 parts; boulders squarer, rock a little greyer |
| `option-b` | VB01 | Nosso estilo: Colar de Barro e Cintas de Ferro | soft_fail: round boss reads as a loose ball |
| `option-c` | VC01 | Moderna: Berço de Carvalho e Menires | soft_fail: nest 10 % too small in the game picture |

- Drawn by Codex. One round of corrections (`fix_option.sh`): A had lost the root tuft at the left edge of the
  game picture; B had no clay collar and no boss, and stood 14 % too large in the game picture.
- The original has no clay wall and no iron dome: it is a crag with a nest. In all three the rock stays rock.
- B changed: ochre-stained rock, straw in bundles, pale clay collar for the bald patches, thicker roots,
  riveted blue iron hoops twice as high.
- C changed: woven nest on oak beams and struts, iron hoops around the neck, perch for the splinter, fewer and
  larger slabs, slim menhirs with a blue band and an iron ring.
- Recommended: A. The original is already simple and clear, and its nest and rock are the easiest to raise to levels 2 and
  3. Its blue stripe is thin: the riveted hoop of B could replace it in the final concept.
- Plot: the four stones stand in the outer cells of the 5 x 3 footprint; the two in front reach 0.4 m over it.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
