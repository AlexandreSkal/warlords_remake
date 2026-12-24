# Manual fallback: Claude replaces Codex for one session

Owner decision, 2026-12-15. Codex is the default (`profile-2.md`). When its
tokens run out, the owner may open a Claude Code session and ask for work.
That is the only way Claude works on Warlords.

## No automatic switching

- Only the owner starts Claude, by opening a session and asking. The request
  covers that session, not later ones.
- Codex, the runner, scheduled tasks, hooks and scripts never start Claude.
  When Codex reaches its limit it stops and waits for its next window.
- Claude never starts Codex, schedules its own work, loops or wakes itself up.
  One exception (owner, 2026-12-23): inside a session the owner opened, Claude
  runs `codex exec` to generate images. Codex works in a scratch folder with
  the prompt and references attached; Claude reviews the result, adds it to
  the Hub and commits.
- The Hub's Update button runs Codex (T075) and has no fallback. Agents do not
  press it or call its endpoint; the owner decides when to run it.
- The active profile in `AGENTS.md` stays profile-2. Nobody edits it to switch.

## How the owner switches

- To Claude: open Claude Code in the repository and ask for the work.
- Back to Codex: end the session. There is nothing to undo.

## Roles in a Claude session

Claude coordinates, implements and reviews its own work, following
`agents/README.md` and the TDD skill. It uses the critics as checklists and
starts subagents only when the owner asks, to save tokens. The report must say
that no independent reviewer ran.

## Handoff

- Start: read `PROGRESS.md`, `git status`, the worktrees and the tasks in
  progress. If a Codex run is active (`agents/runner/logs/coordinator.lock` on
  the machine that runs it, or fresh commits on a task branch), do not touch
  that task.
- New tasks use `implementer: claude` and branch `claude/T<n>-<slug>`. The
  Codex coordinator skips tasks whose implementer is not codex. To continue a
  Codex task, keep its branch and worktree and change only `implementer`.
- End: commit and push. For unfinished work, write what is done and what is
  next in the task file and set `implementer: codex`, so Codex can resume it
  on the same branch.
