---
id: T370
title: Check image generation after reset
status: done            # todo | in-progress | review | changes | blocked | done | retired
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T370-image-check
depends_on: []
area: [infra]             # hub | simulation | gameplay | data | art | infra | docs
scope: [tasks/T370-image-check.md, PROGRESS.md]  # globs this task may edit; used for the overlap check
validation: [manual]      # unit | e2e | manual
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Check image generation after reset.

## Acceptance checks
- [x] Show a sample in chat or report the error.

## Implementer report
The built-in generator returned HTTP 429 (usage_limit_reached), with 25906 seconds remaining. No image was created.

## Review
Verified the service response directly.
