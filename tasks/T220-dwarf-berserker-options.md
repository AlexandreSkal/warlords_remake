---
id: T220
title: Three Dwarf Berserker options in the race style
status: review
implementer: claude
reviewer: claude
branch: claude/T220-dwarf-berserker-options
depends_on: [T159]
area: [art]
scope: [content/art/dwarves/dwarf-berserker/**, tasks/T220-dwarf-berserker-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner request from the Hub Flow (2026-12-24): three clearly different ideas of
the Dwarf Berserker (WBC2 ADJX) in the race style, for the owner to pick one.

## Acceptance checks

- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png` and `in-game.png`
      and a title, in the main Hub, in review.
- [x] Each battle picture shows the Infantry and the Lord to compare.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

- Options by `codex exec`, one run each, with the Infantry, the Lord, the
  Runner, the WBC2 sheet and an approved battle as references.
- A, Espinho de Ferro (VA01): closest to WBC2, sealed spiked iron and curved
  blades. B, Fúria Amordaçada (VB01): bare chest, iron muzzle, red crest,
  straight cleavers, blue kilt. C, Quebra-Túnel (VC01): hunched miner under a
  shell covered in blue, wedge blades.
- Opinion: A. The outline is his own and fits the high armour in the balance.
- The "walking furnace" of `styles/dwarves.md` was left out: ember is for magic
  only in `style.json`.
- `concept/character` v001 is in the old look; it now asks for a new version,
  so the Flow shows the options (as in T201).
- For the final concept: A thicker spikes and plain worn iron, not a cracked
  pattern; B less muscle and a simpler cloth over the shoulder; C 5.2 heads
  tall, with the iron bands of the shell in sight and thicker helmet bars.
- In the battles of A and B the Infantry wears the fur hat the owner dropped
  (T197); it comes from the reference picture and changes nothing here.
- The `options` step is not marked: the owner accepts it by going on.
- Next, after the choice: `concept/character` v002, strict front, empty hands.

## Review

Self-review by Claude; no independent reviewer ran.
