---
id: T012
title: Propose a game-centred Hub structure (rts-rpg-expert)
status: done
implementer: claude          # rts-rpg-expert subagent; proposal only
reviewer: owner
branch: main
depends_on: []
area: [hub, docs, gameplay]
scope: [agents/proposals/**]
validation: [manual]
critics: [critic-ui, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

The Hub is organised around the game's own entities instead of file types.
Example from the owner: 3D models belong inside races/units, not in a
separate "3D models" section. The `rts-rpg-expert` reviews the current Hub
and proposes the new structure; the owner approves before any code.

## Decisions (owner, 2026-12-09)

- Deliverable: `agents/proposals/hub-structure.md` (site map, per-page
  content, data changes, migration tasks) plus an optional simple HTML
  wireframe `agents/proposals/hub-structure-wireframe.html`.
- Proposal now; implementation after T011 and T005 merge. The "Game
  structure" knowledge section may be placed in the new structure.
- The expert may propose changes to `content/` file layout (e.g. one
  folder per unit with its model), always with a migration plan that keeps
  existing comments valid (comments target file paths).

## Requirements

1. Review of the current Hub (`hub/`, `hub/README.md`), `content/`, the
   knowledge base and open tasks: what is misplaced, duplicated or
   missing, and why.
2. Site map by game entity: races (units, buildings, heroes; each with
   stats, model, animations, comments), worlds (maps, campaign), systems
   (economy, combat, magic, progression; linked to knowledge pages),
   reference (WBC2) as comparisons next to entities, production (tasks,
   asset library). Every current Hub item is placed or explicitly dropped.
3. Per page: what it shows, which data, what changes in `content/`.
4. Migration plan as Codex tasks with scope and dependencies; feedback
   path migration included.
5. critic-ui and critic-gameplay review the proposal; findings and the
   expert's answers are appended before it goes to the owner.

## Report

2026-12-09: proposal by rts-rpg-expert; critic-ui and critic-gameplay
round 1 (approve with changes, report in
agents/proposals/hub-structure-critics-round1.md); all findings accepted
and folded into the proposal (table at its end). Waiting for the owner.

Owner, 2026-12-09: approved. Answers in section 8.1 of the proposal;
migration tasks T015-T027 created.
