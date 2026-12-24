---
id: T236
title: Citadel back to the concept, a realistic fortress with a courtyard
status: review
implementer: claude
reviewer: claude
branch: claude/T236-citadel-fortress
depends_on: [T183, T230]
area: [art]
scope: [art/concepts/dwarves/citadel/fortress/**, content/art/dwarves/citadel/**, art/pipeline/README.md, agents/profiles/claude-manual.md, PROGRESS.md, tasks/T236-citadel-fortress.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five levels in blocks (concept/levels); say "continue" after 19:02 on 2026-12-24 to draw level 1 with Codex
---

## Goal

Owner (2026-12-24), after seeing the Citadel in the game: it looks cartoonish.
Go back to the concept and aim at the detail of a War for Westeros base (single
stones, better windows, details that make sense) without losing the identity of
the game. It becomes the reference for the next buildings.

## Acceptance checks

- [x] Blocks from the game camera with dwarves to scale (`fortress/blockout.py`).
- [x] Candidates in the Hub, in review, with prompt and verdict.
- [x] Levels 1 to 5 planned on one plot after WBC2 (`fortress/levels.py`).
- [ ] Realistic level 1 with the owner's changes, in review.
- [ ] The owner approves the refined concept.

## Implementer report

- Proposed by the agent, not confirmed by the owner: a fortress with a courtyard
  about 24 m wide instead of the compact 14 m tower.
- Kept from WBC2: round tapering keep, side towers with iron domes, slim gate
  tower with a pointed door. New: forge, quarters, curtain wall, gatehouse.
- Pictures by Antigravity (Nano Banana); Codex is at its image limit until 19:02.
- The owner's War for Westeros picture was a reference for realism; not in git.
- No independent reviewer ran.

### Open points

- Footprint: the simulation and the pathing still use the old size.
- 15,000 triangles will not hold this; Nanite for buildings is not tested.
- Sheet with front and back, then the four sides, are still to draw.

## Owner review 1 (2026-12-24): changes

Neither VA04 nor VA05. The structure is good and the main towers are fine. Forge
and quarters: round, with metal, not human houses. Towers on the wall: another
layout or none. More metal, more dwarven culture. The base has five levels and
must grow as in WBC2.

Levels 3 to 5 of this plan were changed in T245.

Level plan (footprint fixed, WBC2 also keeps 8x8 in all five):

| Level | New in WBC2 (BKD0-4) | Ours |
|---|---|---|
| 1 | keep, two side towers, gate tower | the same, with round forge and quarters, low ring wall with an iron cap, no wall towers |
| 2 | four outer towers tied to the keep | four domed towers on the ring, covered ways with iron roofs |
| 3 | wide side towers, back tower, ring of posts on the roof | the same, and a higher wall |
| 4 | great dome on the keep, front ways become walls | the same |
| 5 | central tower with dome and spire | the same, and the highest wall |

Next: level 1 with `level-1-prompt.txt` (first two lines are for `agy`; drop them
for Codex), then level 5 with the approved level 1 as reference, then 2 to 4.

## Review

Waits for the owner.
