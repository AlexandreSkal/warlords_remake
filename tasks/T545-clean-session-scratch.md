---
id: T545
title: Every session deletes its own scratch files when it ends
status: done
implementer: claude
reviewer: claude
branch: claude/T545-clean-session-scratch
depends_on: []
area: [infra, hub]
scope: [hub/server/art-flow.js, hub/test/runs.test.js, agents/README.md, agents/profiles/claude-manual.md, agents/profiles/profile-2.md, tasks/T545-clean-session-scratch.md, PROGRESS.md]
validation: [unit]
critics: [critic-security]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-27): each session deletes its own scratch files when it finishes, so `/tmp` does not fill up again.

## Context

- `/tmp` is a tmpfs of 16 GB, in memory. On 2026-12-27 it reached 100% with about 16 GB of old Claude sessions, and the renders and
  exports of T542 failed with "No space left on device". One art stage leaves 100 MB to 2.8 GB, nearly all PNG, GLB and BLEND.
- A Claude session gets a scratch folder: `/tmp/claude-1000/<project>/<session id>/scratchpad`. Its path is in the session's instructions.
- The prompts of the chats the Hub starts come from `workRules` in `hub/server/art-flow.js`; `runs.test.js` covers them.
- Final `*-clips.blend` files of Catapult, Griffon and Dragon existed only in scratch; they were saved by hand in
  `~/Projects/warlords-media/backups/clips-blend-2026-12-27/`.

## Requirements

1. `workRules` gets one line: when the work is merged, delete your own scratch files, before the final summary.
2. The same rule, in full, in one place in `agents/README.md`, for Claude and Codex; the profiles only point to it. It says:
   - Delete only what this session made: the contents of its own scratch folder and any other temporary folder it created.
     Never the folder of another session, even an old one; that is an owner request.
   - First keep what is worth keeping: anything the Hub, a README or a next step needs goes to the Hub or to `warlords-media/`.
   - Delete after the merge and the push, not before. If the work stops halfway or waits for an answer of the owner, keep the
     files the next message needs and say so in the task file.
   - Large intermediate files (high detail models, bakes) go to a folder on the disk, such as `~/.cache/warlords-T<n>/`, not to
     `/tmp`; it is deleted at the end too.
3. No script, hook or timer that deletes by age: it could remove the files of a session that is still open.

## Acceptance checks

- [x] A test in `hub/test/runs.test.js` that fails before the change: every prompt built with `workRules` has the cleaning line.
- [x] All Hub tests pass.
- [x] The rule is written once in `agents/README.md`, and both profiles point to it.

## Implementer report

- Done by Claude in the owner's session, at the owner's request (2026-12-27), instead of Codex. It was T543 for some minutes;
  another session was already using that number for the match HUD.
- `workRules` in `hub/server/art-flow.js` has the line; the rule is in `agents/README.md`, "Scratch files"; both active
  profiles point to it.
- Before: the new test fails, the prompt has no such line. After: 333 Hub tests pass.
- It is an instruction, not a mechanism: a session that crashes or is closed halfway still leaves its files.

## Review

Self-review by Claude with the checklist of `critic-security` (what may be deleted, and by whom); no independent reviewer ran.
