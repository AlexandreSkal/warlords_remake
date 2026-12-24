---
id: T188
title: Three Dwarf Crossbow options in the race style
status: review
implementer: claude
reviewer: claude
branch: claude/T188-dwarf-crossbow-options
depends_on: [T159]
area: [art]
scope: [content/art/dwarves/dwarf-crossbow/**, tasks/T188-dwarf-crossbow-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Pick one of the three Dwarf Crossbow options in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-23): three clearly different ideas of
the Dwarf Crossbow (WBC2 ADMX) in the race style, for the owner to pick one.

## Acceptance checks

- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png` and `in-game.png`
      and a title, in the main Hub, in review.
- [x] Each battle picture shows the Infantry and the Runner to compare.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

- Options by `codex exec`, one run each, with the Infantry, the Runner and the
  WBC2 sheet as references. The prompt in `art.json` is shortened.
- A, Chapéu de Ferro: closest to WBC2. B, Caçador da Montanha: blue felt hat,
  pale sheepskin. C, Besteiro de Cerco: blue pavise on the back (soft_fail:
  the shield is easy to mix up with the Infantry in the battle).
- The first battle of A had the Infantry too tall; an edit of it dressed the
  Infantry as crossbowmen. Both were thrown away. The one in the Hub is the
  battle of B with the crossbowmen replaced, so A and B compare one to one.
- Opinion: B. A blue disc over a pale body is unlike any other dwarf.
- `concept/character` v002 is in the old look and still waited for approval;
  it now asks for a new version, so the Flow shows the options (as in T181).
- For the final concept: about 5.2 heads tall, plain boots; A needs a flatter,
  darker hat, because from the game camera it reads like straw.
- Next, after the choice: `concept/character` v003, strict front, empty hands.

## Review

Self-review by Claude; no independent reviewer ran.
