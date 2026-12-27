---
id: T484
title: Three options of the Catapult
status: done
implementer: claude
reviewer: claude
branch: claude/T484-catapult-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/asca/**, art/concepts/dwarves/asca/**, art/pipeline/styles/dwarves.md, tasks/T484-catapult-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 Catapult (ASCA)
with the fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Madeira Quente e Funda Amarela | pass: all 27 parts (left rear ring hidden by the sling) |
| `option-b` | VB01 | Nosso estilo: Carvalho e Faixa Azul | pass; very short cord, no gap in the rope of the winch, iron too dented |
| `option-c` | VC01 | Moderna: Proa de Ferro e Catraca | soft_fail: bow plates, openings of the half-moon and bolts of the caps differ from the order or between views |

- Drawn by Codex. A and C had one round of corrections. The image tool refused the edit of the sheet of B, so only the
  front of its counterweight was corrected, by script (`patch_option_b.py`). Game pictures are painted over a collage at the size of the guide.
- It is a trebuchet: the front is the end of the counterweight, seen in `ASCAf.RLE`.
- B changed: dark oak and iron, granite in the counterweight, larger caps and rivets, rope on the winch, four rings, and
  a blue winding on the arm, because the original shows blue only on the caps.
- C changed: two-beam arm, barrel-stave counterweight behind bars, ratchet winch, bow in front, ribbed treads.
- Recommended: A, in the wood and iron of the approved Ballista and Battering Ram, with the blue winding of B.
- Our size: 3.1 m long (3.7 m with the sling), 2.7 m wide, 2.6 m high, wheel 0.70 m, in the WBC2 scale against the Ballista.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.

The owner picked option A (VA01) in the Hub, 2026-12-26. Next: T486.
