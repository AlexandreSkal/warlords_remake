---
id: T157
title: Collapse the art steps like the other sections
status: done
implementer: claude
reviewer: claude
branch: claude/T157-collapse-art-steps
depends_on: [T155]
area: [hub]
scope: [hub/public/pages/art-unit.js, hub/public/components/art-steps.js, hub/public/style.css, hub/e2e/art-steps.spec.js, hub/README.md, PROGRESS.md, tasks/T157-collapse-art-steps.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-23): the ten art steps on the unit page collapse like the other
sections.

## Requirements

1. The Art steps section starts closed; its title still shows "2 of 10".
2. "See the steps" opens it; Open all and Close all include it.
3. It stays open after a step is marked or undone.

## Acceptance checks

- [x] The browser tests fail before the change and pass after it.
