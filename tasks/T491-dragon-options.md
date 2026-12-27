---
id: T491
title: Three options of the Dragon
status: review
implementer: claude
reviewer: claude
branch: claude/T491-dragon-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/aadr/**, art/concepts/dwarves/aadr/**, art/pipeline/styles/dwarves.md, tasks/T491-dragon-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: pick one of the three options in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 Dragon (AADR)
with the fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Vermelho com Pontas Azuis | pass: all 19 parts; horns a little thick, neck thicker in the battle |
| `option-b` | VB01 | Nosso estilo: Lã e Couro Velho | pass; in the battle the wool looks smooth and the ankle rings do not show |
| `option-c` | VC01 | Moderna: Asas de Borda Azul | soft_fail: finger ends missing in the eye-level view, blue band weaker in the battle |

- Drawn by Codex, each with one round of corrections (`fix_option.sh`): an extra claw on the
  front edge of the wings, the thick neck of A, and wings drawn backwards in the battles of B and C.
- Size: span 5.6 m, 3.1 m long, measured on the sprite at the scale of the Eagle (T319). Shown 2.6 m above the ground (our choice).
- B changed: heavier body, thicker neck and horns, brick red cracked hide, blue wool wound on
  the wing bones, and a blue cloth on the back with a leather strap, for the race and to show the owner from above.
- C changed: lean body, longer swept horns, three cheek spikes, dark band on the back, blue stain on the rear edge of the wings.
- Recommended: A with the blue rear edge of C. `content/balance/units/dragon.json` is a
  `common` unit, so gear of one race (B) would not fit the others; the thin blue bones of A are little colour from far away.
- Later: it needs its own skeleton (wings, neck, tail, four legs); the shared one is humanoid.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
