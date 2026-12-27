---
id: T512
title: Three options of the Titan (Dwarf)
status: review
implementer: claude
reviewer: claude
branch: claude/T512-titan-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/atdx/**, art/concepts/dwarves/atdx/**, art/pipeline/styles/dwarves.md, tasks/T512-titan-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of VA01, VB01 or VC01 of the Titan in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-27): three versions of the WBC2 Titan of the Dwarves
(ATDX) with the fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

The original is not a giant on foot: a king on a horned throne, carried by four dwarves on two
spiked poles. The old line in `art/pipeline/styles/dwarves.md` (living stone king) is replaced.

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Trono de Chifres e Madeira Clara | soft_fail: all 37 parts; horns thicker and lower than the original, pole spikes not seen at eye level |
| `option-b` | VB01 | Nosso estilo: Carvalho, Ferro e Bigorna | soft_fail: in the battle one shield is on the inner arm; larger anvil left in the side view |
| `option-c` | VC01 | Moderna: Lâminas de Ferro e Roxo | soft_fail: blades missing in the side view; the king leans too low in the battle |

- Drawn by Codex on a scale guide of plain shapes (`scale/`), each with one round of corrections (`fix_option.sh`).
- Size, from the sprite with bearers of 1.40 m: 5.6 m high, 2.9 m long, 2.2 m wide; the king would stand 1.9 m.
- B changed: dark oak with iron straps, thick horns, black anvil instead of the pale hammer, full beard,
  fur rim, dull ochre, ember anvil on the hammer; for the race style and to read from the game camera.
- C changed: one iron frame, broad blades for the horns, quilted back, wider banners with a border,
  layered shoulders, leather harness on the bearers; to join the shapes and raise the contrast.
- Recommended: A, with the thin tall horns of the original corrected in the final concept.
- Open for the 3D steps: five figures and a throne do not fit the limits of one unit (one mesh, 6,000
  triangles, 35 bones). The owner decides before the light model.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
