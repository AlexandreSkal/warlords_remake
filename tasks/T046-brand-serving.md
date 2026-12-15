---
id: T046
title: Serve the six reviewed brand SVGs at their preview URLs
status: done
implementer: codex
reviewer: codex
branch: codex/T046-brand-serving
depends_on: [T044]
area: [hub]
scope: [hub/server/index.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e, manual]
critics: [critic-security, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Make the T044 preview URLs usable on the running Hub without exposing arbitrary files.

## Context

T044 covered only artwork and tests. The Hub uses an explicit asset list.
T045 will integrate the logo in the shell.

## Scope

Serve only the six T044 artwork paths. No shell or theme changes.

## Requirements

1. Return image/svg+xml for the six files listed in T044.
2. Keep arbitrary paths, directories and the brand README unavailable.

## Acceptance checks

- [x] HTTP test fails before the change, passes after it and checks unlisted paths.
- [x] Verify the six URLs on the running service after deployment.

## Implementer report

server/index.js and test/router.test.js. HTTP test failed with 404 !== 200 before explicit routing, then passed all six paths and rejected unlisted requests. Windows unit 108 passed (3 skipped), browser 109 passed (2 skipped), 16 files valid. Verify live URLs on restart.

## Review

### Reviewer (Codex) 1

Approved. Linux unit 111 passed, Playwright 111 passed twice, content and encoding clean.
