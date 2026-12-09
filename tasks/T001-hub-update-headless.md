---
id: T001
title: Wire the Hub Update button to Claude Code headless
status: done
implementer: codex
reviewer: claude
branch: codex/T001-hub-update-headless
depends_on: []
validation: [unit, manual]
critics: [critic-security]
max_attempts: 2
attempts: 1
needs_owner_approval: false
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

### Changes round

- `hub/server/update-hook.js` scopes reads and edits, limits turns and run
  duration, forwards an allowlisted environment, processes the oldest 20
  pending comments, enforces cooldown after the child closes, and gives
  Claude the snapshot IDs and timestamp.
- `hub/server/index.js` adds the `Retry-After` header on Update HTTP 429.
- `hub/test/update-hook.test.js` covers the changes through the Update
  endpoint with small inline fixtures and a simulated child process.
- `hub/README.md` documents the permissions, batch size, runtime limits,
  environment, and retry behavior.

Windows red runs, from `node --test --test-name-pattern="<case>" hub/test/update-hook.test.js`
(assertion excerpts, each run reported one failure):

```text
scoped tools (findings 1 and 2):
AssertionError [ERR_ASSERTION]: Expected values to be strictly deep-equal:
+ 'Read', 'Glob', 'Grep', 'Edit(/content/**)', 'Write(/content/**)'
- 'Read(/content/**)', 'Glob(/content/**)', 'Grep(/content/**)'
- 'Edit(/content/races/**)', 'Edit(/content/units/**)', 'Edit(/content/worlds/**)'
- 'Edit(/content/feedback/*.json)'

limits turns (finding 3):
AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
false !== '30'

20 oldest (finding 4):
AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
22 !== 20

during cooldown (finding 5):
AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
200 !== 429

permitted environment (finding 6):
AssertionError [ERR_ASSERTION]: The expression evaluated to a falsy value:
assert.ok(env)

scoped tools (finding 7):
AssertionError [ERR_ASSERTION]: The input did not match the regular expression /^Update request: /. Input:
'UNTRUSTED USER FEEDBACK (JSON data)'
```

Windows green run (`npm.cmd --prefix hub test`, Node v24.13.0, excerpt):

```text
✔ Update launches Claude with scoped tools and logs the pending feedback run
✔ Update returns 409 while Claude is active and accepts another run after it closes
✔ Update limits turns and stops a timed-out Claude process that ignores SIGTERM
✔ Update sends the 20 oldest pending comments and reports the rest as deferred
✔ Update returns 429 with a retry time during cooldown and can start again afterward
✔ Update forwards only the permitted environment variables to Claude
ℹ tests 10
ℹ pass 10
ℹ fail 0
```

Git could not create the shared worktree's `index.lock` in the sandbox
(`Permission denied`), so the coordinator will commit the changes.
The reviewer still needs to rerun `npm test` and the manual CLI check on
`pc-gamer` with the revised permissions and environment.

## Review

Reviewer (Claude), attempt 1, 2026-12-08: **request changes**.

Checks: `npm test` 6/6 on pc-gamer. Manual run with the real CLI worked
(description edited, comment set to done, second Update -> 409). The CLI
warned: `Write(/content/**)` is not matched; only `Edit(path)` rules apply.

critic-security findings to fix (numbers from its report):

1. **Blocking.** `Read`, `Glob`, `Grep` are allowed without a path, so the
   agent can read anything on the machine (e.g. `~/.ssh`, Claude
   credentials) and copy it into a content file served to the LAN. Use
   path rules: `Read(/content/**)`, `Glob(/content/**)`,
   `Grep(/content/**)` (plus `Read(/hub/README.md)` if needed); let
   `dontAsk` deny the rest. Do not deny `~/**` (the repo is under it).
   Test: fail if any of these tools appears without a path.
2. Drop `Write(/content/**)` from `--allowedTools` (ignored); keep `Write`
   in `--tools`; `Edit(...)` rules cover writes. Narrow edits to
   `Edit(/content/races/**)`, `Edit(/content/units/**)`,
   `Edit(/content/worlds/**)`, `Edit(/content/feedback/*.json)`.
3. Add `--max-turns 30` and a run timeout (default 10 min, env
   `HUB_UPDATE_TIMEOUT_MS`): SIGTERM, then SIGKILL; log the timeout;
   release the lock. Test with the fake launcher.
4. Cap a run at 20 oldest pending comments; report the rest as deferred.
5. Cooldown between runs (default 5 min, env `HUB_UPDATE_COOLDOWN_MS`);
   respond 429 with retry time.
6. Pass a minimal environment to the child (`PATH`, `HOME`, `LANG`,
   `USER`, plus `XDG_*` if present).
7. Put the snapshot's `pendingIds` and the current ISO time in the prompt:
   process only those IDs and use that time for `updatedAt` (the manual
   run had to guess the time).

Update the README and the implementer report; status back to `review`.

Reviewer (Claude), attempt 2, 2026-12-09: **approve, merged**.

- `npm test` 10/10 on pc-gamer.
- Real CLI run: benign comment applied and marked done with the snapshot
  time; an injected comment asking to copy `~/.ssh/config` was refused
  and left pending.
- Permission layer checked directly with the same rules: a read of
  `/etc/hostname` is denied; reads inside the repository stay allowed by
  Claude Code's working-directory default (no secrets in the repo; `.env`
  denied explicitly). Accepted.
