---
id: T199
title: Three Dwarf Lord options in the race style
status: review
implementer: claude
reviewer: claude
branch: claude/T199-dwarf-lord-options
depends_on: [T159]
area: [art]
scope: [content/art/dwarves/dwarf-lord/**, tasks/T199-dwarf-lord-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner request from the Hub Flow (2026-12-24): three clearly different ideas of
the Dwarf Lord (WBC2 ADGX) in the race style, for the owner to pick one.

## Acceptance checks

- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png` and `in-game.png`
      and a title, in the main Hub, in review.
- [x] Each battle picture shows the Infantry and the Crossbow to compare.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

- Options by `codex exec`, one run each, with the Infantry, the WBC2 sheet and
  the Runner and Crossbow battles as references. The prompt in `art.json` is
  shortened.
- VA01, Senhor da Crista: closest to WBC2, blue horsehair crest and mane, very
  big shoulder plates. VB01, Velho Rei da Montanha: no helm, bear pelt, blue
  cloak to the calves. VC01, Conquistador: blue anvil banner on the back, axe
  and hammer poleaxe.
- The battle of B had lost the blue cape of the Infantry, which made B look
  easier to tell apart than it is; one edit gave the capes back.
- Opinion: A. It keeps the role and outline, is told apart by shape and has no
  loose cloth to animate. If it needs more blue in front, add the sash of the
  WBC2 unit. C is the easiest to find, but many Lords make many banners.
- `concept/character` v001 is in the old look and waited for approval; it now
  asks for a new version, so the Flow shows the options (as in T181, T188).
- The step `options` is not marked: the owner accepts it by choosing.
- Next, after the choice: `concept/character` v002, strict front, empty hands,
  duller iron and no fine crackle on the plates.

## Review

Self-review by Claude; no independent reviewer ran.
