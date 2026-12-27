---
id: T549
title: A command that reserves the next task number, never the same one twice
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T549-reserve-task-number
depends_on: []
area: [infra, hub]
scope: [agents/new-task.sh, agents/test_new_task.py, agents/README.md, agents/profiles/claude-manual.md, agents/runner/coordinator-prompt.md, hub/server/art-flow.js, hub/test/runs.test.js, tasks/T549-reserve-task-number.md, PROGRESS.md]
validation: [unit]
critics: [critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-27): one command gives a session its task number, branch and worktree, so that two sessions that
start together never get the same number.

## Context

- Today each session looks at `tasks/` and the branches and takes the next number. Between looking and creating the branch another
  session does the same. On 2026-12-27 it happened three times in one afternoon:
  - T541: the Harpy and the Firebat; the second one saw it and took T542.
  - T543: the scratch files task and the match HUD. `git worktree add` failed because the folder existed, the next commands ran in
    the folder of the other session, and a commit was made and pushed on its branch.
  - T545: scratch files and the weather sounds. The second session wrote its script in the folder of the first, and it went into
    `main` unfinished.
- All sessions run on `pc-gamer` and share one git repository through worktrees, so a lock on this machine is enough. The Windows
  clone creates no tasks today.

## Requirements

1. `agents/new-task.sh <claude|codex> <slug>` reserves the number and creates branch `<agent>/T<n>-<slug>` and worktree
   `../warlords-T<n>` from `main`. It prints number, branch and folder, and nothing else on standard output.
2. The number is one more than the highest in: `tasks/` of `main`, local and remote branches, worktrees, folders
   `../warlords-T*`, and numbers already reserved.
3. Looking and reserving happen under one lock (`flock` on a file in the common git folder, `git rev-parse --git-common-dir`), so it
   works from any worktree. The reservation stays even if the session dies; a skipped number is fine.
4. A task that only needs its file, to be done later, gets a number too: `--no-worktree`.
5. If any step fails, it exits with an error, leaves no half-made branch or folder, and never touches a folder that existed before.
6. It never changes the branch or the files of the primary checkout.
7. `agents/README.md`, `claude-manual.md`, the coordinator prompt and `workRules` in `hub/server/art-flow.js` say to use the command
   in place of "the next free T number". They also say: stop when creating the worktree fails; never go on in a folder that exists.

## Acceptance checks

- [ ] A test in a temporary repository starts 10 at the same time and gets 10 different numbers, branches and folders.
- [ ] Tests: number taken only by a remote branch, only by a folder, only by a reservation; run from another worktree; failure
      halfway leaves nothing behind.
- [ ] A test in `hub/test/runs.test.js`: the prompts name the command. All Hub tests pass.
- [ ] The tests never touch the real repository or its reservations.

## Implementer report

(Changed files, failing test output, passing test output, blockers.)

## Review

(Reviewer and critic findings, decision.)
