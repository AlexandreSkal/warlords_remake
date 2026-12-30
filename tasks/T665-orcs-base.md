---
id: T665
title: "Orcs: the base of the race (prompt, style, guide)"
status: review
implementer: claude
reviewer: owner
branch: claude/T665-orcs-base
depends_on: [T633, T654]
area: [art]
scope: [content/art/orcs/reference.json, content/art/orcs/style.json, art/pipeline/styles/orcs.md, content/art/shared-parts.json, tasks/T665-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 2
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the four proofs and approve the base prompt at /races/orcs/reference
---

## Goal

"Do the whole race", part `base`, for the Orcs (owner, 2026-12-30, Hub): proofs and approval of the base prompt, a style that covers the
buildings too, and `art/pipeline/styles/orcs.md`, so that many chats can start from one base.

## Requirements

1. What the owner approved in T633 (concepts of 11 units and 10 buildings) stays and rules: the texts are made to fit it.
2. Four proofs from the text alone: one people, told apart from the other races.
3. The prompt is approved only after the `pass` of the `art-reviewer`.

## Implementer report

- Prompt mended after a first set of proofs with a pig's snout and a grin: flat green nose, grim mouth, small head, bare limbs, low shoes,
  blue on cap and shoulders when nothing is named. Four new proofs, `43fc3eda`, by Codex, no credits.
- `style.json`: sizes and head counts measured on the approved pictures, colours of log, rope, stone and gold, five rules for buildings.
- `art/pipeline/styles/orcs.md`: kinds, shared bodies, the block for building prompts, pieces that come back, sizes in the match and of the
  model (twice as large), stages, known faults, what tells the Orcs from the other races.
- `shared-parts.json` and one reference picture: four descriptions that did not fit the approved pictures.

## Review

- `art-reviewer`, first: fail. Heights, head counts, shared bodies, red ropes: all mended, the second review confirms it.
- `art-reviewer`, second: fail, only for two face details in `orcs.md` (ring of the Hero, tusks of the Titan); proofs, prompt, colours and
  building rules found good. Mended afterwards with its remarks, but **not reviewed again**: two failed tries is the limit.
- So the base prompt is **not approved**. Only the owner can do it now, at `/races/orcs/reference`.

## For the owner

- Approve the base prompt; until then `art-cli.js prompt orcs` stops without `--draft`.
- Titan: 6 m to the top of the poles, as the other Titans? And keep him with two tusks, or the four of WBC2?
