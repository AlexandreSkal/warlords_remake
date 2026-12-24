---
id: T233
title: Fixed roles for the three concepts, so no detail of the original is lost
status: done
implementer: claude
reviewer: claude
branch: claude/T233-option-roles
depends_on: [T229]
area: [hub, art, docs]
scope: [hub/server/art-flow.js, hub/test/runs.test.js, hub/README.md, hub/e2e/fixtures/content/art/*, art/pipeline/**, content/art/*-standard.json, content/art/dwarves/style.json, tasks/T233-option-roles.md, PROGRESS.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner request (2026-12-24): the concepts lose details of the WBC2 original, such
as shoulder pads. The three options must be: one as faithful as possible, one
the agent's best replica in our style, one faithful but modern.

## Context

- The Hub asked for "three clearly different ideas", so only option A was near
  the original.
- The guide and the image prompts said WBC2 gives "only the role and the rough
  outline", "do not copy its clothes". Nobody listed the details.
- Seen in the pictures: Berserker A lost the brown plates of the torso and the
  spikes on the boots; B and C lost the closed helmet, C the shoulder pads too.
  Minotaur A got hooves and brown trousers instead of bare feet and green ones.

## Acceptance checks

- [x] The prompt of a unit and of a building gives the roles Fiel, Nosso estilo
      and Moderna, and asks for `wbc2-details.md` and a check against it (test
      failed before the change).
- [x] "Three other concepts" keeps the roles; the final concept keeps the details.
- [x] Guide, standards and dwarf style no longer say the opposite.

## Implementer report

- Orders in `optionRoles` (`hub/server/art-flow.js`); rule in "The three options"
  of `art/pipeline/README.md`.
- No picture was made with the new orders yet (Codex image limit until 19:02).
- Not changed: the prompts of T232 (Daemon), written with the old rule in its own
  worktree, and the concepts already chosen.

## Review

Self-review by Claude; no independent reviewer ran.
