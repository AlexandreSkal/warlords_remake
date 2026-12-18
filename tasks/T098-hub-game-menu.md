---
id: T098
title: Reorganize the Hub menu: mechanics under Game
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T098-hub-game-menu
depends_on: []
area: [hub]
scope: [hub/public/**, hub/server/navigation.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). The Studio section mixes production tools with game rules. Game content and
mechanics belong under Game; Studio keeps production and reference tools.

## Context

- Nav lives in `hub/public/index.html` and `hub/public/components/nav.js`.
- Today: Game > 3D Models > Races, UI, World, Etheria. Studio > Tasks, Feedback,
  Playtests, Assets, Design guide, Systems, Reference.
- Systems (`/systems`, `/systems/<id>`) has Combat, Economy and Progression.

## Requirements

1. Game: Races (no 3D Models level), Balance, Mechanics, Attributes, World,
   Etheria (WBC2), UI.
2. Studio: Tasks, Feedback inbox, Playtests, Assets, Design guide, Reference: WBC2.
3. Mechanics (`/mechanics`) lists Combat, Economy and Progression, served by
   the current Systems pages at `/mechanics/<id>`. `/systems` and
   `/systems/<id>` redirect there.
4. Balance (`/balance`) and Attributes (`/attributes`) exist as pages that say
   what they will hold (T099/T100 fill them).

## Acceptance checks

- [ ] Unit test: routes for /balance, /mechanics, /attributes; /systems redirects.
- [ ] e2e: the Game section holds the new links; Studio no longer has Systems.
- [ ] `npm test` and `npm run test:e2e` in `hub/` pass.

## Implementer report

## Review
