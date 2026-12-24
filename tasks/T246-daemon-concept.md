---
id: T246
title: Daemon final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T246-daemon-concept
depends_on: [T244]
area: [art]
scope: [content/art/daemons/aade/**, art/concepts/daemons/daemon/**, tasks/T246-daemon-concept.md, tasks/T244-daemon-flying.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve concept/character (VA05) in the Hub, or ask for changes
---

## Goal

The owner picked option A, Asa Pintada (VA04, Hub button, 2026-12-24): refine it
into `concept/character`, strict front in full detail, with its in-game picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front,
      empty hands) and `in-game.png`, linked with
      `--from concept/option-a@v004`.
- [x] Every part of `art/concepts/daemons/daemon/wbc2-details.md`, column
      "A Fiel", is there; no detail of VA04 is lost. The whip is in the battle
      picture only.
- [x] All daemons of the battle are in the air (owner, T244).
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept` and write
      `content/art/daemons/style.json` from it.

## Implementer report

Second run, 2026-12-24 19:38, after a new press of the Hub button: drawn with
Codex ImageGen, in the Hub as VA05. Prompts and the finishing script are in
`art/concepts/daemons/daemon/`.

- Front, two drawings: the first (`character-front-prompt.txt`) had the right
  head but wings only 1.4 times his height; the edit
  (`character-front-wings-prompt.txt`) gave the big wings but small ears.
  `finish-front.py` puts the first head on the second picture, cleans the white
  and enlarges 1254 px to 2048.
- Checked against `wbc2-details.md`, column "A Fiel": wings, blue paint, red
  hide, head, body, mask and belt, cloth, one spur at the left wrist, claws at
  toes and shins are there. The whip is in the battle picture only.
- Wings are 2.0 times his height, VA04 about 1.8, the WBC2 portrait about 1.85.
- He stands in the front because it is the source of the model (pipeline rule
  for creatures); in the battle all three fly.
- Battle: `character-battle-prompt.txt`, then `character-battle-wing-prompt.txt`
  because one daemon had a single wing. Its left arm is now hidden behind the wing
  and the wings have a few more blue patches than the front; the front rules.
- After the owner approves: mark step `concept` and write
  `content/art/daemons/style.json`. The whip is its own piece in step `gear`.

The first run, 13:54, was blocked by the image limit (Codex 429).

## Review

Self-review only; no independent critic ran.
