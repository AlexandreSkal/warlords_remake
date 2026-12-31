---
id: T000
title: Short imperative title
status: todo            # todo | in-progress | review | changes | blocked | done | retired
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T000-slug
depends_on: []
area: [hub]             # hub | simulation | gameplay | data | art | infra | docs | map (shown on /world)
scope: [hub/server/**]  # globs this task may edit; used for the overlap check
validation: [unit]      # unit | e2e | manual
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

What should be true when this is done, and why.

## Context

Facts the implementer needs: findings, file locations, data shapes.

## Scope

Files this task may create or edit. Anything else is out of scope.

## Requirements

1. ...

## Acceptance checks

- [ ] A test that failed before the change and passes after it.
- [ ] ...

## Implementer report

(Changed files, failing test output, passing test output, blockers.)

## Review

(Reviewer and critic findings, decision.)
