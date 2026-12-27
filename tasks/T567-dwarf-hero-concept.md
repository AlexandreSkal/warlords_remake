---
id: T567
title: Final concept of the Dwarf Hero from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T567-dwarf-hero-concept
depends_on: [T562]
area: [art]
scope: [content/art/dwarves/dwarf-hero/**, art/concepts/dwarves/dwarf-hero/**, art/pipeline/styles/dwarves.md, tasks/T567-dwarf-hero-concept.md, tasks/T562-dwarf-hero-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve concept/character (VA02) in the Hub, or ask for a change
---

## Goal

The owner picked option A, Fiel: Colar de Ouro e Cinco Estrelas (VA01, Hub button, 2026-12-27): refine it into
`concept/character`, strict front in full detail, with its in-game picture. No detail of VA01 may be lost.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front, white, empty hands) and `in-game.png`,
      linked with `--from concept/option-a@v001`.
- [x] Checked against the 28 parts of `wbc2-details.md`: all are in the detailed pictures.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`.

## Implementer report

- VA02 has five pictures: front, back, standard, war hammer, battle. The standard asks for empty hands in the front, so
  the standard (parts 1 to 8) and the hammer (27, 28) have pictures of their own. How: `character.md`.
- Corrected against VA01: one orange stone in the battle instead of two, the skirt is one panel of lozenges instead
  of strips, and the infantry beside him hold real axes.
- soft_fail: in the battle the breeches (23) are hidden by the panel and the right forearm guard (18) shows one golden part;
  the head of the hammer is 0.43 m from face to spike, the list says 0.32 m.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
