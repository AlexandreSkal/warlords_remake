---
id: T328
title: Three options of the Gold Mine
status: review
implementer: claude
reviewer: claude
branch: claude/T328-gold-mine-options
depends_on: [T231, T233]
area: [art]
scope: [content/art/common/gold-mine/**, art/concepts/common/gold-mine/**, tasks/T328-gold-mine-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three options of the Gold Mine in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Gold Mine
(BRG0, level 1) with the fixed roles of T233: Fiel, Nosso estilo and Moderna. It is the
first building of the race `common` and the first of the four mines.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera, checked against the sprite.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner picks one option.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Torre do Guincho | pass, after two corrections; the rope coil looks a little braided |
| `option-b` | VB01 | Nosso estilo: Carvalho e Alcatrão | pass, after one correction; in the battle the shaft is not black, in the front view the back drum is too large |
| `option-c` | VC01 | Moderna: Balde e Calha | pass; mine and dwarves about 8% too large in the battle, hole of the upper platform hardly seen on the sheet |

- Recommended: B. Same design, but its big V shoes and dull wood read best beside
  our units, and the wood belongs to no race.
- B changed: grey-brown and tarred oak instead of orange, iron tyres and bands, three
  railing boards instead of four, taller shoes, feet on stones, hoops on the barrels.
- C changed: cast drums with open holes, leaning frame posts, struts, stone feet, a
  longer trough on a prop with falling earth, an ore bucket on the rope, an opening in
  the front railing. The bucket and the drums could move in the game.
- The race `common` has no `style.json`. Proposed look, to write when the owner picks:
  weathered timber, tarred black wood, worn iron, hemp, brown earth, no emblem; the
  team colour on shoes and cart rim; every mine keeps the WBC2 cart with the coloured
  rim and its own big shape (gold a tower, stone a cut rock, metal a furnace, crystal a
  standing stone).
- Our size: platform 4.4 m wide, 7.2 m to the top of the drums, all of it inside the
  5 cells (10 m) of a level 1 mine. The guide shows 28 m of ground across the screen, not
  the 40 m of the game, so that the parts can be judged.
- WBC2 levels 2 and 3 push wider storeys in under the platform: that is the room to grow.
- The sheets show the front at eye level and two opposite corners from the game camera,
  because WBC2 shows the mine from a corner. Its back is our guess.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent
reviewer ran.
