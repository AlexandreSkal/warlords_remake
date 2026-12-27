---
id: T562
title: Three options of the Dwarf Hero
status: review
implementer: claude
reviewer: claude
branch: claude/T562-dwarf-hero-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/dwarf-hero/**, art/concepts/dwarves/dwarf-hero/**, art/pipeline/styles/dwarves.md, tasks/T562-dwarf-hero-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: choose one of the three options in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-27): three versions of the WBC2 Dwarf Hero (ADHX) with the
fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Colar de Ouro e Cinco Estrelas | sheet: all 28 parts; soft_fail for the battle: a second orange stone on the hammer, skirt panel reads as strips |
| `option-b` | VB01 | Nosso estilo: Latão Velho e Ferro | soft_fail: breast plates not seen, mail below the hip plates, no iron ball on the yoke in the battle |
| `option-c` | VC01 | Moderna: Colar de Três Placas | soft_fail: in the battle the banner is a third too large and the hammer face is plain |

- Drawn by Codex on a scale guide of plain shapes (`scale/`), then corrected with `fix_option.sh`. The emblem came out as
  a letter T, so it was redrawn from the portrait (`emblem.svg`) and attached. B had a second correction of its brass
  (`option-b-fix-2.txt`); a second one for the battle of C lost the spike of the hammer and was not used.
- B changed: old brass instead of gold, dark iron instead of polished steel, thicker pole and bars, torn wool, scarred face
  with one short braid, larger scales; for the race style and to read from the game camera.
- C changed: collar of three overlapping pointed plates with a raised neck rim, long end of the sash, two tails and a pale
  border on the banner, spear points on the bars, knee plates, toe caps, larger faceted hammer; for a stronger outline.
- Recommended: B.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
