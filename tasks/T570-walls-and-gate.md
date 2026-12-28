---
id: T570
title: Walls of sticks and stone, and a gate of 4 cells - concepts and rules
status: review
implementer: claude
reviewer: codex
branch: claude/T570-walls-and-gate
depends_on: []
area: [art, gameplay]
scope: [art/concepts/common/walls/**, content/art/common/walls/**, tasks/T570-walls-and-gate.md, PROGRESS.md]
validation: [manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Pick an option of the walls and answer the open rules in the chat
---

## Goal

The owner (2026-12-27) wants walls in the look of WBC2: a cheap one of sticks (the Rampart; ideas from the cheap
wooden walls of other games are welcome), a stronger one of stone, and a gate of 4 cells. Holding Shift draws a whole
line at once. The ends of a line are always the square post, as in WBC2. Concepts are discussed in the chat, not
started from a Hub button.

## Context

- WBC2: `art/concepts/common/walls/wbc2-details.md`. Values: `wall` and `rampart` in `content/balance/buildings/dwarves.json`.
  Old rules of the gate: `content/mechanics/gate.json` (4 cells, when a wall piece was one cell of 2 m).
- Unreal today: single 2 x 2 pieces, a plain block, no line, no post, no gate. A cell is 1 m (T530).
- The widest land machine is the Battering Ram, 2.6 m (capsule 130). A gate of 4 cells leaves 2.8 m between its jambs.
- The code of the line and the gate waits for T569: it changes the placing of buildings in the same files. It gets a
  task of its own.

## Requirements

1. Three options (Fiel, Nosso estilo, Moderna) with sticks, stone, square ends and gate, open and closed.
2. The owner picks one, then it goes on as a building: concept, sides, models, game.

## Acceptance checks

- [x] Three options in the Hub at `common/walls`, for review.
- [ ] The rules the owner decided are written here before the code starts.

## Open rules (asked to the owner, 2026-12-27)

1. Gate in both walls, or in stone only?
2. Is the square block only at ends, corners and beside a gate (as proposed), or also every few sections of a long line?
3. Shift line: first click sets the start, the line follows the mouse with Shift held, the second click builds it.
   Each piece is its own job, paid when its work begins, as in WBC2.

## Implementer report

Three options drawn by Codex on the scale guide and checked by eye against the parts: square ends, gate, band and layout
are right in all; the camera-side merlons of the straight sections are missing in all. No independent reviewer ran.
