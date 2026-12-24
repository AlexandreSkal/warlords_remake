---
id: T201
title: Three RuneLord options in the race style
status: review
implementer: claude
reviewer: claude
branch: claude/T201-runelord-options
depends_on: [T159]
area: [art]
scope: [content/art/dwarves/runelord/**, tasks/T201-runelord-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner request from the Hub Flow (2026-12-24): three clearly different ideas of
the RuneLord (WBC2 ADOX) in the race style, for the owner to pick one.

## Acceptance checks

- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png` and `in-game.png`
      and a title, in the main Hub, in review.
- [x] Each battle picture shows the Infantry and the Crossbow to compare.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

- Options by `codex exec`, one run each, with the Infantry, the Crossbow, the
  WBC2 sheet and our rune "stone" as references. The prompt in `art.json` is
  shortened.
- A, Ancião das Runas (VA01): closest to WBC2. B, Portador da Lápide (VB01):
  burning rune slab on the back. C, Vidente da Brasa (VC01): huge blue mantle.
- Opinion: B. The rune on the back is what the player sees most, and no other
  dwarf has it.
- `concept/character` v002 is in the old look and still waited for approval;
  it now asks for a new version, so the Flow shows the options (as in T181).
- For the final concept: A needs a staff head unlike a hammer; B a thicker,
  rougher slab, so it does not read as a backpack; C taller (5.2 heads) and
  fewer, bigger rune stones.
- The `options` step is not marked: the owner accepts it by going on.
- Next, after the choice: `concept/character` v003, strict front, empty hands.

## Review

Self-review by Claude; no independent reviewer ran.
