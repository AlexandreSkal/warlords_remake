---
id: T010
title: Automated task runner
status: retired
implementer: codex
reviewer: codex
branch: codex/T010-task-runner
depends_on: [T001, T007, T008, T009, T011]
area: [infra]
scope: [agents/runner/**, tasks/validate.py, agents/README.md]
validation: [unit, e2e]
critics: [critic-security, critic-architecture]
needs_owner_approval: true
max_attempts: 2
attempts: 0
---

## Goal

A runner on `pc-gamer` executes ready tasks without the owner: dispatch
implementer, run gates, start critics, merge or send back, and report.
The Hub task board is T011; the runner only writes task files.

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
6. Commands to the CLIs are injectable for tests; no test starts a real
   agent.

## Lessons from the manual pilot (T001, T002)

- Critics started with `claude -p ... --allowedTools "Bash(git diff:*)"
  --permission-mode dontAsk` had Bash denied inside the subagent, so they
  reviewed without running tests. The runner must run gates itself and
  pass the outputs (diff, test logs, regenerated-data counts) to the
  critics as files; critics stay read-only.
- The Codex Windows sandbox could not write the worktree `index.lock`;
  the coordinator committed. On pc-gamer, check that `codex exec` can
  commit in a worktree (or let the runner commit its output).
- Implementers without game data need reference excerpts outside the repo
  (T002 used `[PRODUCTION]`/`[DEPENDENCIES]` and name lists).
- Codex on Windows once turned `·` into `?` and changed the test to match
  (T013). Add an encoding gate: reject a diff that removes a non-ASCII
  character and adds `?` on the same line.
- Five parallel Codex runs hit the OpenAI usage limit after about 60-80k
  tokens each (2026-12-09). The runner must detect "usage limit" in the
  output, commit the partial work as WIP, wait until the reset time, and
  resume with a "continue from the worktree" prompt. Cap parallel Codex
  runs (start with 2).
- Parallel tasks often conflict in `hub/server/index.js`, shared e2e
  lists and shared fixtures. A failed rebase must stop the pipeline
  (`git rebase ... | tail` hid the exit code once, and the reviewer
  committed and dispatched on a half-rebased branch). Check for "rebase in
  progress" and unmerged paths before every commit and dispatch.

## Acceptance checks

- [ ] Unit tests first: selection (deps, overlap), status transitions,
      attempt limit, lock, merge decision from gate/critic results.
- [ ] Reviewer dry-run on `pc-gamer` with a trivial task that goes from
      `todo` to `done` unattended.

## Implementer report

## Review
- The Codex usage-limit message uses a curly apostrophe ("You’ve"); match
  on "hit your usage limit", not "You.ve" (a byte-wise `.` misses it).
  `-o` is not rewritten when a run stops at the limit, so the last-message
  file can show an older run: check the log.

## Retired (2026-12-14)

Owner asked to retire open tasks and prioritise the Hub and Game structure
redesign (T040-T045). Reason: Superseded by the Codex coordinator (T038, T039).
