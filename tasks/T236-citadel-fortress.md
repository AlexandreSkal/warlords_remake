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
owner_action: Pick VA04 or VA05 (or ask for changes) and confirm the 24 m fortress
---

## Goal

Owner (2026-12-24), after seeing the Citadel in the game: it looks cartoonish.
Go back to the concept and aim at the detail of a War for Westeros base (single
stones, better windows, details that make sense) without losing the identity of
the game. It becomes the reference for the next buildings.

## Acceptance checks

- [x] Blocks from the game camera with dwarves to scale (`fortress/blockout.py`).
- [x] Candidates in the Hub, in review, with prompt and verdict.
- [ ] The owner picks one and approves the refined concept.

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
- Levels 2 to 5 have to grow from this layout.
- Sheet with front and back, then the four sides, are still to draw.

## Review

Waits for the owner.
