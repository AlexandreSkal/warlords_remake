---
id: T570
title: Walls of sticks and stone, and a gate of 4 cells - concepts and rules
status: done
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
waiting_on:
owner_action:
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
- [x] The rules the owner decided are written here before the code starts.

## Second round (owner, 2026-12-27)

The owner sent three pictures of Age of Empires IV: a stone wall with archers on a walkway, steps and small doors at its foot
(marked with arrows), a palisade with a gate, and a log wall with blockhouses. He wants the stone wall like the first, the
wooden one between the other two, and shooters on the wall, which WBC2 has not: they go in as into a tower, are seen on
top, and can be killed there like any unit; only one for every so much wall, so that it does not get too strong.
Both walls have a gate. A square block stands at ends, corners and on both sides of a gate, so an opening of 3.4 m fits.

## Rules (accepted by the owner, 2026-12-27; wooden wall: VB03)

1. Stone wall only. One shooter for every two sections (4 m of wall); units with a missile, no machines.
2. Right click on the wall: he walks to the nearest door and comes out on top at the free place nearest to the click. O brings
   him down. Only his own side goes in.
3. On top he keeps his own values and shoots by himself. He counts as standing on high ground (`mechanics/high-ground`:
   20% more damage, 1 cell more range; shots from below do 10% less). No healing and no other protection.
4. Missiles, fliers and siege engines can hit him, hand weapons cannot; they must break the wall.
5. If his section falls he comes down with it and loses 30 hits, as in a tower (`mechanics/garrison`, `fall-damage`).
6. Shift line: first click sets the start, the line follows the mouse with Shift held, the second click builds it.
   Each piece is its own job, paid when its work begins, as in WBC2.
7. (Owner) While a wall is selected its places are seen: one field on the walkway for every two sections, green while free,
   red with a shooter in it. Proposed by the agent: they show too while the mouse, with shooters selected, is over the wall.
   Picture: `slots.png` of the final concept.

## Implementer report

Three options drawn by Codex on the scale guide and checked by eye against the parts: square ends, gate, band and layout
are right in all; the camera-side merlons of the straight sections are missing in all. No independent reviewer ran.

Second round: two pictures (`manned-*.txt`, `make_manned.sh`, scale `guide-manned.png`), stored as `concept/character` v001 and v002.

Final concept: `concept/character` v003 (`final-prompt.py`, `make_final.sh`, scale `guide-slots.png`). T569 is merged: the code can start.

Approved by the owner in the chat, 2026-12-27. He wants the code first, with stand-ins in place of the models.
