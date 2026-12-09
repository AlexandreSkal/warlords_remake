---
id: T008
title: Playwright end-to-end suite for the Hub
status: todo
implementer: codex
reviewer: claude
branch: codex/T008-hub-playwright
depends_on: [T002, T011]   # tests T002 labels and the T011 board
area: [hub, infra]
scope: [hub/package*.json, hub/playwright.config.js, hub/e2e/**, hub/server/index.js, hub/README.md, .gitignore]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Browser behaviour of the Hub is checked by an automated, headless suite
that the task runner uses as the gate for any UI change.

## Context

- Hub: Node, `npm start`, port from `HUB_PORT`; content root and
  reference dir are configurable (`HUB_REFERENCE_DIR`). Tests must start
  their own server on a free port with fixture content and fixture
  reference data, never the live `content/`.
- Runs on `pc-gamer` (CachyOS, Chromium headless) and on Windows.

## Scope

- `hub/package.json`, `hub/package-lock.json`
- `hub/playwright.config.js`, `hub/e2e/**` (tests and fixtures)
- `hub/server/index.js` only if a content-root override is needed
  (`HUB_CONTENT_DIR`), with a unit test
- `hub/README.md` (how to run), `.gitignore` (reports)

## Requirements

1. `npm run test:e2e` starts the Hub against fixtures and runs Chromium
   headless. Pin `@playwright/test`.
2. Cover: navigation to each section; a reference table renders with
   icons; record detail opens; posting a comment creates a feedback file
   in the fixture dir; Update button calls `/api/update` (stubbed); the task board (T011) shows
   groups and Closed expands on click.
3. On failure, keep trace and screenshot under `hub/test-results/`
   (gitignored).

## Extra cases from reviews (T005, T011)

- Task board: Closed state restored from localStorage and works without
  it; menu highlight; Closed opens with the keyboard.
- Knowledge: page TOC links, heading comment buttons, draft badge,
  `#heading` links, 375 px width without horizontal scroll.
- Security cases in the browser: symlinked task hidden; double-encoded
  ids 404.
- Install note: on pc-gamer `npx playwright install chromium` stalled
  after the download (2026-12-09); check the cache and document a working
  install (or a pinned system browser) in `hub/README.md`.

## Acceptance checks

- [ ] Each e2e test seen failing once (e.g. against a wrong selector or
      before the fixture exists), then passing.
- [ ] `npm test` and `npm run test:e2e` pass on Windows; reviewer runs both
      on `pc-gamer`.

## Implementer report

## Review
