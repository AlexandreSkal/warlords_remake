---
id: T159
title: Dwarf art style shown on the race page and three Dwarf Runner options
status: review
implementer: claude
reviewer: claude
branch: claude/T159-dwarf-style-runner
depends_on: [T145, T155]
area: [art, hub]
scope: [content/art/dwarves/style.json, content/art/dwarves/dwarf-runner/**, content/AGENTS.md, art/pipeline/**, hub/**, AGENTS.md, PROGRESS.md, tasks/T159-dwarf-style-and-runner-options.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Pick one of the three Dwarf Runner options in the Hub, or ask for changes.
---

## Goal

Owner request (2026-12-23): the Dwarves must look like one race. The approved
Dwarf Infantry sets the style, WBC2 gives only the role of each unit. The race
page in the Hub says what that style is (proportions, sizes, colours), and new
units are made from it and from the units already approved. First use: three
concept options for the Dwarf Runner. The owner likes the current Runner
concept (`concept/character` v001).

## Requirements

1. `content/art/<race>/style.json` holds the style; the race page shows it,
   with the approved units of the race as references, found automatically.
2. The Units page of the race and the unit art page link to it.
3. `art-cli.js style <race>` prints the style and the files to attach.
4. Three clearly different Runner options (`concept/option-a`, `-b`, `-c`),
   each `sheet.png` and `in-game.png`, made with the Infantry as the style
   reference. Option A keeps the design of the current concept.

## Acceptance checks

- [x] Tests failed before the change and pass after it.
- [x] The style and the Infantry reference show on `/races/dwarves`.
- [x] Three options in the main Hub, status review, honest verdicts.

## Implementer report

- Style: `content/art/dwarves/style.json`, server `hub/server/race-style.js`,
  route `/api/art-style/<race>`, panel `hub/public/components/race-style.js`.
  The numbers left `art/pipeline/styles/dwarves.md`, so there is one source.
  The team blue is now the worn #2F5FA8 of the approved Infantry.
- Before: the unit test failed (module missing) and both browser tests failed.
  After: 214 unit and 175 browser tests pass; page checked in a screenshot.
- Options A, B and C by `codex exec`, one run each, plus one fix of the battle
  scene of A (one runner had come out with the hat of the Infantry). Each
  scene has two Infantry beside the Runners to compare.
- Opinion: A. It keeps what the owner liked and is the easiest to tell from
  the Infantry in the game camera.
- Next, after the choice: `concept/character` v002, strict front, empty hands.

## Review

Self-review by Claude; no independent reviewer ran.
