---
id: T007
title: Task template v2 and area critics
status: done
implementer: claude          # coordination docs
reviewer: owner
branch: main
depends_on: []
area: [docs]
scope: [tasks/**, agents/**, .claude/agents/**]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Task files carry everything the automated runner (T010) needs, and each
area has its own critic so reviews are specific.

## Requirements

1. Template front matter adds: `area` (list), `validation` (`unit`,
   `e2e`, `manual`), `critics` (list), `max_attempts` (default 2),
   `attempts`, `needs_owner_approval` (bool), `scope` (list of globs, used
   for the overlap check).
2. Critics in `.claude/agents/`, read-only, same report format as
   `game-critic` (severity, file:line, fix, verdict):
   - `critic-architecture` (simulation, determinism, data-driven design)
   - `critic-gameplay` (balance, RTS/RPG design; consults the knowledge
     base)
   - `critic-ui` (Hub/game UI, accessibility, Playwright coverage)
   - `critic-data` (extractors, reproducibility, record identity)
   - `critic-security` (untrusted input, secrets, agent permissions)
   `game-critic` stays as the general fallback.
3. `agents/README.md` documents how critics are chosen and how the runner
   reads the front matter. Existing open tasks get the new fields.

## Acceptance checks

- [ ] A script check (`tasks/validate.py`, written by Codex in T010) can
      parse every task file; until then, fields are checked by review.

## Report

2026-12-08: template fields, five area critics and the critic table in
`agents/README.md` added. T001/T002 get the fields after their branches
merge (they are being edited on Codex branches now).
