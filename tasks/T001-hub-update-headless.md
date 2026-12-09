---
id: T001
title: Wire the Hub Update button to Claude Code headless
status: review
implementer: codex
reviewer: claude
branch: codex/T001-hub-update-headless
depends_on: []
---

## Goal

Clicking Update in the Hub starts one Claude Code headless run that reads
the pending comments, edits the design files they target, and marks each
processed comment `done`. Pilot task for the multi-agent workflow.

## Context

- `hub/server/index.js` handles `POST /api/update`: it writes
  `content/feedback/update-request.json` and calls `onUpdateRequested` from
  `hub/server/update-hook.js`, which is empty today.
- Comment format and paths: `hub/README.md`, section "Feedback and Update".
- The Hub accepts comments from anyone on the LAN without signing in.
  Comment text is untrusted input and must reach the agent as data, never
  as instructions it should follow outside the design task.
- Claude Code CLI on `pc-gamer`: `/home/asantos/.local/bin/claude`
  (2.1.x). Headless mode: `claude -p`. Tool permissions are set with
  `--allowedTools` / `--disallowedTools` (rules like `Edit(content/**)`).

## Scope

- `hub/server/update-hook.js`
- `hub/server/index.js` (only the `/api/update` handler)
- `hub/test/update-hook.test.js` (new)
- `hub/README.md` (section "Feedback and Update")
- `.gitignore` (add the log folder)

## Requirements

1. `onUpdateRequested(request)` starts `claude -p` with the repository root
   as working directory and a prompt built from the pending comments
   (target path, field, text, suggestion). The prompt tells the agent to
   edit only the targeted files under `content/`, keep the JSON valid, and
   set each handled comment's `status` to `done` with a new `updatedAt`.
   Comment text is wrapped and labelled as untrusted user feedback.
2. Permissions: allow only `Read`, `Glob`, `Grep`, `Edit(content/**)`,
   `Write(content/**)`. Deny `Bash` and network tools. No commits.
3. One run at a time. A second Update while a run is active does not start
   another run; the endpoint answers `409` with a clear message.
4. With no pending comments, no run starts; the response says so.
5. Each run's stdout/stderr go to `hub/logs/update-<timestamp>.log`
   (gitignored). The response includes the log file name.
6. The process launcher is injectable so tests never start the real CLI.
   The CLI path comes from `CLAUDE_BIN` (default `claude`).
7. README documents the behaviour, permissions, log location, and that
   changes are left uncommitted for the owner to review.

## Acceptance checks

- [ ] Tests written first, failing for the expected reason, then passing:
      arguments and allowed tools passed to the launcher; prompt contains
      each pending comment and the untrusted-input label; busy → 409;
      no pending → no launch; log file created.
- [ ] `npm test` passes in `hub/` (Windows and `pc-gamer`).
- [ ] Manual check on `pc-gamer` by the reviewer: one test comment on a
      draft unit, Update, the file changes and the comment becomes `done`.

## Implementer report

Changed files:

- `hub/server/update-hook.js` launches Claude Code through an injectable
  launcher, presents pending feedback as untrusted JSON, limits tool access,
  and holds the single-run lock until the child closes.
- `hub/server/index.js` wires the Update handler to the hook and saves the
  accepted request snapshot.
- `hub/test/update-hook.test.js` exercises the HTTP endpoint with inline
  feedback fixtures and a simulated process launcher.
- `hub/README.md` and `.gitignore` document the workflow and ignore run logs.

Red runs on Windows (`node --test hub/test/update-hook.test.js`, excerpts):

```text
✖ Update reports no pending comments without launching Claude
AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
+ undefined
- 'No pending comments.'

✖ Update launches Claude with scoped tools and logs the pending feedback run
AssertionError [ERR_ASSERTION]: The input did not match the regular expression /^update-.*\.log$/. Input:
''

✖ Update returns 409 while Claude is active and accepts another run after it closes
AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
200 !== 409
```

Green run on Windows (Node v24.13.0, `npm.cmd test` in `hub/`):

```text
✔ loads seed races, world, and unit files with comment paths
✔ writes one comment per file and reads pending and done statuses
✔ loads grouped manual units and generic reference records, with missing-file state
✔ Update reports no pending comments without launching Claude
✔ Update launches Claude with scoped tools and logs the pending feedback run
✔ Update returns 409 while Claude is active and accepts another run after it closes
ℹ tests 6
ℹ pass 6
ℹ fail 0
```

The reviewer still needs to run `npm test` and perform the manual check
with the installed Claude CLI on `pc-gamer`. The Windows suite uses only
temporary files and a simulated launcher.

Local commits are pending because Git could not create the shared worktree
index lock and the escalation request failed.

## Review
