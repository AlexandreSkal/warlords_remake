---
id: T181
title: Three Dwarven Smith options in the race style
status: review
implementer: claude
reviewer: claude
branch: claude/T181-dwarven-smith-options
depends_on: [T159]
area: [art]
scope: [content/art/dwarves/dwarven-smith/**, tasks/T181-dwarven-smith-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Pick one of the three Dwarven Smith options in the Hub
---

## Goal

Owner request (2026-12-23): start the Dwarven Smith, the builder of the
Dwarves, with the usual flow: three concepts in the race style, the owner
approves one, then the next art steps.

## Acceptance checks

- [x] Three clearly different options (`concept/option-a`, `-b`, `-c`), each
      `sheet.png` and `in-game.png`, in the main Hub, in review.
- [x] Each one is told apart from the Infantry and the Runner from above.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

- Options by `codex exec`, one run each, with Infantry, Runner, the WBC2 sheet
  and the Citadel site as references. The prompt in `art.json` is shortened
  (the Hub takes 4,000 characters); the race rules are in `style.json`.
- A, Mestre da Forja: closest to WBC2. B, Pedreiro: blue hood, pale apron.
  C, Construtor de Campo: pack on the back, blue kilt (soft_fail: muscles).
- Opinion: B. It is the only one nobody can mix up with the Infantry or the
  Runner from the game camera. A is the more classic smith.
- `concept/character` v002 is in the old look and still waited for approval,
  so the Flow offered to approve it instead of a choice. It now asks for a new
  version (retake), and the Flow shows the three options.
- For the final concept: fine crackle on cloth and leather (see T161 for what
  removes it), duller blue in B, shorter hammer haft in A.
- Next, after the choice: `concept/character` v003, strict front, empty hands.

## Review

Self-review by Claude; no independent reviewer ran.
