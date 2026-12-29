---
id: T624
title: Levels and upgrades of the buildings in the tech tree, ours beside WBC2
status: done
implementer: claude
reviewer: claude
branch: claude/T624-tech-tree-upgrade-pictures
depends_on: []
area: [hub]
scope: [hub/server/building-evolution.js, hub/server/upgrades.js, hub/server/index.js, hub/public/components/building-evolution.js, hub/public/pages/tech-tree.js, hub/public/pages/building.js, hub/public/style.css, hub/test/building-evolution.test.js, hub/e2e/upgrades.spec.js, hub/README.md, tasks/T624-tech-tree-upgrade-pictures.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request in the chat (2026-12-29): in the tech tree, for example the Trading Post of the Dwarves, the pictures of the
evolutions of a building were missing, both the new ones and the WBC2 originals for reference.

## Context

The pictures existed, but only on `/production/upgrades` and in the Flow of each building.

## Acceptance checks

- [x] The tech tree and the page of a building show our picture of each level, in each style, and every upgrade beside its original.
- [x] A race without art shows the WBC2 originals, with ours marked "Not made yet".
- [x] No sideways scroll on a phone.

## Implementer report

Test first: `test/building-evolution.test.js` failed on the missing module, passes now. The e2e test in
`e2e/upgrades.spec.js` was written with the page.

## Review

Self-review by Claude with the tests and pictures of the live data (Dwarves, Undead, phone width); no independent reviewer ran.
