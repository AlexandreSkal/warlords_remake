---
id: T075
title: Run the Hub Update button with Codex
status: done
implementer: claude      # session opened by the owner, 2026-12-15
reviewer: claude
branch: claude/T075-hub-update-codex
depends_on: []
area: [hub, infra]
scope: [hub/**, agents/**]
validation: [unit, e2e, manual]
critics: [critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Update processes pending design feedback with Codex, the project's default
agent, and never starts Claude.

## Acceptance checks

- [x] Update launches `codex exec` without loading user hooks, rules or config.
- [x] Codex can read only `content/` and write only the design and feedback
      folders, with no network for its commands.
- [x] The systemd service finds the Codex executable.
- [x] No code path in the Hub starts Claude.

## Implementer report

The launch, working directory and e2e fixture tests failed first. The sandbox
test then ran real commands: reads outside `content/`, writes to other folders,
the Codex credentials and network access are all refused.

A real Update on a temporary copy of the content started Codex with the custom
permissions and stopped at the account's usage limit. The Hub reported the
failure and started nothing else. **Not verified yet:** a run that edits a file
and marks its comment done, which needs Codex tokens.

## Review

Self-review against the security checklist. No independent reviewer ran.
