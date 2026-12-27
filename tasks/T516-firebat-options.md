---
id: T516
title: Three options of the Firebat
status: review
implementer: claude
reviewer: claude
branch: claude/T516-firebat-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/aafb/**, art/concepts/dwarves/aafb/**, art/pipeline/styles/dwarves.md, tasks/T516-firebat-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of VA01, VB01 or VC01 of the Firebat in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-27): three versions of the WBC2 Firebat (AAFB) with the
fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Vermelho Vivo e Listras Negras | soft_fail: sheet has all 19 parts; in the battle partly black claws, glowing eyes, dark ruff, trace of orange |
| `option-b` | VB01 | Nosso estilo: Fera das Forjas | soft_fail: thin extra wing creases and a fifth too large in the battle; tears differ between views |
| `option-c` | VC01 | Moderna: Brasa sob a Pele | soft_fail: width of the black stripes differs; no hooks in the front view; red knob at the wrists |

- Drawn by Codex on a scale guide of plain shapes (`scale/`), with one round of corrections (`fix_option.sh`).
  The corrected battle of A had its wings turned round, so it was drawn again on the battle of C (`option-a-battle.txt`).
- Size, from the sprite in the scale of our Eagle: span 2.6 m, 1 m long.
- B changed: matted brick red fur, soot ruff, fangs, scars, larger ears and claws, blue stripe twice as wide;
  for the race style and to read from the game camera.
- C changed: leaf nose, ribbed ears, amber eyes, black collar, veined skin, hooks, ember inside the stripes;
  for real anatomy and to show that it spits fire.
- Recommended: A, with the blue stripe a little wider in the final concept.
- Open: in WBC2 and in `content/balance/units/firebat.json` the Firebat belongs to the Dark Dwarves and the
  Daemons, not to the Dwarves. Before Unreal the owner decides whether the Dwarves train it.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
