---
id: T660
title: Clean up after a finished task
status: done
implementer: claude
reviewer: claude
branch: claude/T660-finish-task-cleanup
depends_on: [T545, T549]
area: [infra]
scope: [agents/**, AGENTS.md, PROGRESS.md, hub/server/art-flow.js, tasks/T660-finish-task-cleanup.md]
validation: [unit]
critics: [critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (chat, 2026-12-30): when a task that made a worktree is 100% finished, clean everything that is of no use to us.

## Decisions

- 100% is `done` (or `retired`) on `main`, merged and pushed. `review` keeps its worktree: the owner may ask for changes.
- A command run by whoever closes the task, not a timer: nothing deletes by age (T545).
- It refuses instead of forcing, and names files that exist only in the worktree.
- Branches on GitHub stay.

## Acceptance checks

- [x] Worktree, local branch and scratch go; the primary checkout and warlords-media stay.
- [x] Refused: not done, not committed, not merged, not pushed, in use, files only there.
- [x] The rule is in `AGENTS.md`, `agents/README.md`, the Codex prompt and the chats of the Hub.

## Implementer report

`agents/finish-task.py`, `agents/test_finish_task.py`. Before the script existed 14 of 15 tests failed; after it 15 pass.
`--done --check` on the real repository lists 16 finished worktrees and refuses none.

## Review

Self-review, no independent reviewer ran.
