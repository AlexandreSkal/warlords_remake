---
id: T714
title: Show Game at a glance first on Home
status: review            # todo | in-progress | review | changes | blocked | done | retired
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T714-home-glance
depends_on: []
area: [hub]             # hub | simulation | gameplay | data | art | infra | docs
scope: [hub/public/pages/home.js, hub/e2e/shell.spec.js]  # globs this task may edit; used for the overlap check
validation: [e2e]      # unit | e2e | manual
critics: [critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Place Game at a glance immediately below the Home heading. Verify section order on mobile.

## Checks

Mobile order check failed with the standard warning first. All five shell tests passed after moving the overview before the board request.
