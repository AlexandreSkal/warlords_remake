---
id: T184
title: Start Claude from the Hub without a pairing code
status: done
implementer: claude
reviewer: claude
branch: claude/T184-hub-runs-without-pairing
depends_on: [T176]
area: [hub]
scope: [hub/**, agents/profiles/claude-manual.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-security, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-23): "I am the only one who uses the Hub, so I do not want to log
in." The Flow buttons must work at once on any device at home.

## Requirements

1. The service trusts the home network; other addresses are refused.
2. Another site open in the browser still cannot start a run.
3. Pairing stays available for when more people use the Hub.

## Acceptance checks

- [x] `hub/test/runs.test.js`: no code needed, plain-text post refused, address list.

## Report

No independent reviewer ran.
