---
id: T619
title: The Humans page like the page of every other race
status: done
implementer: claude
reviewer: claude
branch: claude/T619-humans-race-page
depends_on: []
area: [hub]
scope: [hub/public/pages/race.js, hub/public/pages/races.js, hub/public/pages/tech-tree.js, hub/public/style.css, hub/e2e/catalog.spec.js, tasks/T619-humans-race-page.md, PROGRESS.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request in the chat (2026-12-28): the page of the Humans does not show Buildings, Units, Tech tree and Reference as the
other races do, which makes it hard to give references (needed by T607).

## Context

Only the Humans have an old draft, `content/races/humans/race.json`, and any race with such a record got the older design
page and tree. The draft units there give the catalog its ids (`peasant`, `knight`), so the drafts stay.

## Acceptance checks

- [x] A race whose design record has no buildings shows the same page and tech tree as the others; the draft is closed at the end.
- [x] A race with designed buildings keeps its design page and tree, now with the links on top.
- [x] Hub tests: 369 unit, 232 e2e.

## Implementer report

Test first: `e2e/catalog.spec.js` failed on the missing "Buildings" link, passes now.

## Review

Self-review by Claude with the tests and pictures of the live page; no independent reviewer ran.
