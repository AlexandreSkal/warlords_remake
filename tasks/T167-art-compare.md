---
id: T167
title: Art compare, full-screen 3D view and one Art group in the menu
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T167-art-compare
depends_on: [T157]
area: [hub]
scope: [hub/public/**, hub/server/catalog.js, hub/server/index.js, hub/test/**, hub/e2e/**, hub/README.md, PROGRESS.md, tasks/T167-art-compare.md]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-23): compare any art side by side, as phone comparison apps do,
and see 3D models large instead of in a small box inside the card.

## Requirements

1. The Studio menu has one **Art** group: Art pipeline, Art flow, Art compare.
2. Art compare fills the screen. Each item is chosen by race, units or
   buildings, name, what to show (WBC2 reference, 3D model, concept, views, in
   game, animation) and version. One to four items share the width equally.
3. The address keeps the comparison, so it can be reopened or shared.
4. Open 3D view opens a dialog that takes almost the whole screen.
5. Compare on a card asks what to compare (3D model, picture or in game) and
   shows only that on both sides.
6. Models can turn together. Closing or changing a model frees its WebGL context.

## Acceptance checks

- [ ] Tests that failed before the change and pass after it.
- [ ] Checked in a browser with the real Dwarf Runner and Dwarf Infantry models.

## Implementer report

## Review
