---
id: T299
title: Three options of the Dwarf Ballista
status: done
implementer: claude
reviewer: claude
branch: claude/T299-ballista-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/ballista/**, art/concepts/dwarves/ballista/**, tasks/T299-ballista-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-24): three versions of the WBC2 Ballista
(ADNX) with the fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [x] Owner picked option A, VA01 (2026-12-24); the final concept is T301.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Madeira Vermelha e Aço | soft_fail: all parts there; peg a little too far back, one strap narrower |
| `option-b` | VB01 | Nosso estilo: Carvalho e Ferro | soft_fail: bolt without barbs, no plank across the wheel faces, one crank missing behind |
| `option-c` | VC01 | Moderna: Aço de Mola | pass; bolt head too large in the front view |

- Recommended: B, with the barbs and the wheel plank back in the final concept.
- A first B, with stepped cheeks as in `styles/dwarves.md`, was thrown away: the
  steps turned into loose posts and hid the outline. The cheeks keep the WBC2 shape.
- Codex's image tool sometimes refuses this weapon ("violence"), mostly on
  corrections; the corrections of A and B were not possible for that reason.
- Our size: 2.5 x 2.0 x 1.8 m, wheel 0.75 m; 1.8 dwarves long (1.5 on the sprite).

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent
reviewer ran.
