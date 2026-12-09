---
id: T010
title: Automated task runner and Hub task board
status: todo
implementer: codex
reviewer: claude
branch: codex/T010-task-runner
depends_on: [T001, T007, T008, T009]
area: [infra, hub]
scope: [agents/runner/**, tasks/validate.py, hub/server/**, hub/public/**, hub/test/**, hub/e2e/**, agents/README.md]
validation: [unit, e2e]
critics: [critic-security, critic-architecture, critic-ui]
needs_owner_approval: true
max_attempts: 2
attempts: 0
---

## Goal

A runner on `pc-gamer` executes ready tasks without the owner: dispatch
implementer, run gates, start critics, merge or send back, and report. The
Hub shows a task board.

## Decisions (owner, 2026-12-08)

- Runs on `pc-gamer` from a systemd user timer.
- Auto-merge into `main` when all gates pass, unless the task has
  `needs_owner_approval: true` (then it waits as `review`).
- At most 2 tasks at a time; at most `max_attempts` change cycles, then
  `blocked`.

## Scope

- `agents/runner/**` (new: runner code and its tests)
- `tasks/validate.py` or `agents/runner/validate.*` (task file parser)
- `agents/runner/systemd/warlords-runner.{service,timer}`
- Hub board: `hub/server/files.js`, `hub/server/index.js` (routes),
  `hub/public/app.js`, `hub/public/style.css`, `hub/test/**`, `hub/e2e/**`
- `agents/README.md` (runner section)

## Requirements

1. Parse task files (front matter from T007). Pick `todo` / `changes`
   tasks whose `depends_on` are `done` and whose `scope` globs do not
   overlap running tasks.
2. For each: create a worktree, run the implementer (`codex exec`, profile
   decides the agent and command), then on `pc-gamer` run gates by
   `validation` (`npm test`, `npm run test:e2e`, `python3 -m unittest`),
   then the critics listed (`claude -p` with the critic agent, read-only
   tools). Append outputs to the task file.
3. All gates green and no `blocking` critic finding → merge `--no-ff`,
   update `PROGRESS.md`, status `done`. Else status `changes`,
   `attempts`+1; over `max_attempts` → `blocked`.
4. Lock file prevents overlapping runs; a daily run cap; one log per run
   under `agents/runner/logs/` (gitignored).
5. Hub `/tasks` board: columns by status, task detail with reports,
   owner-blocked tasks highlighted.
6. Commands to the CLIs are injectable for tests; no test starts a real
   agent.

## Acceptance checks

- [ ] Unit tests first: selection (deps, overlap), status transitions,
      attempt limit, lock, merge decision from gate/critic results.
- [ ] e2e test for the board.
- [ ] Reviewer dry-run on `pc-gamer` with a trivial task that goes from
      `todo` to `done` unattended.

## Implementer report

## Review
