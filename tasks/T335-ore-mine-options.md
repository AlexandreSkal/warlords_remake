---
id: T335
title: Three options of the Ore Mine
status: review
implementer: claude
reviewer: claude
branch: claude/T335-ore-mine-options
depends_on: [T231, T233, T328]
area: [art]
scope: [content/art/common/ore-mine/**, art/concepts/common/ore-mine/**, tasks/T335-ore-mine-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three options of the Ore Mine in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Ore Mine
(BRM0, level 1) with the fixed roles of T233: Fiel, Nosso estilo and Moderna. One of the
four mines of `common`; the owner chose the Moderna Gold Mine (VC01) in T328.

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
| `option-a` | VA01 | Fiel: Pirâmide e Cadinho | pass; crucible a little redder; the battle is a montage |
| `option-b` | VB01 | Nosso estilo: Barro e Ferro | pass; one loose rock instead of three; the cart of the front view is a montage |
| `option-c` | VC01 | Moderna: Caldeira e Lingotes | pass; cross bars on all four sides of the hoist, blue stones closer to an arch |

- Recommended: C. The owner chose the Moderna Gold Mine (VC01) and this one has the same
  stone, iron, wood and cart, so the family holds; the ladle over the vat and the iron bars
  show what the mine gives and could move in the game.
- B changed: weathered clay, fieldstone cap, jambs and buttress tops, riveted iron vat,
  chain, thicker hoist, solid bars instead of tubes, bigger blue stones, hoops.
- C changed: fieldstone base and porch, clamped cap slab, squared hoist on stone feet,
  winch and ladle, crucible with bands and a spout, strapped bars, a stop at the track end.
- Image quota ran out during this task (Codex until 2026-12-25 about 19:05, Antigravity
  until 2026-12-31). The session of A ended after its sheet. The battle of A and the cart
  in the front view of B were joined from generated pictures with `montage.py`.
  `option-a-game.txt` and `option-b-fix.txt` are the prompts to draw both for real, with
  `finish_option.sh`, if the owner wants them.
- Our size: 0.82 of the WBC2 proportion to the Gold Mine, so that what stands fits the
  10 m of a level 1 mine: pyramid 5.9 m wide and 4.8 m high, hoist 5.3 m. Only the end of
  the track lies outside. In the three battles mine and dwarves are about 16% larger than
  in the guide, in the same proportion.
- `common` still has no `style.json`: the look proposed in T328 plus fired clay and grey
  fieldstone.
- Told apart from above: gold is an open timber tower, this one a closed clay pyramid with
  fire beside it. Level 1 cap is closed; levels 2 and 3 open it as a chimney.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent
reviewer ran.
