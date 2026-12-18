---
id: T098
title: Reorganize the Hub menu: mechanics under Game
status: done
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

- [x] Unit test: routes for /balance, /mechanics, /attributes; /systems redirects.
- [x] e2e: the Game section holds the new links; Studio no longer has Systems.
- [x] `npm test` and `npm run test:e2e` in `hub/` pass.

## Implementer report

- Nav (`hub/public/index.html`, `components/nav.js`): Game holds Races,
  Balance, Mechanics, Attributes, UI, World, Etheria; the 3D Models level is
  gone. Studio no longer lists Systems.
- `pages/systems.js` and `system.js` became `mechanics.js` and `mechanic.js`
  at `/mechanics` and `/mechanics/<id>`; `/systems...` redirects there
  (`legacy-systems` route). Balance and Attributes are empty-state pages
  pointing to T100. New icons `balance`, `attributes`; `systems` icon renamed
  `mechanics`.
- Kept on purpose: design notes still match Guide `sections:` entries named
  `/systems/<id>` in `content/knowledge`, so article links keep working
  through the redirect. Renaming them belongs with T100.
- Also fixed `e2e/catalog.spec.js`, broken by T092: Races shows 13 cards
  (12 + Common). T092 had been verified with unit tests only.
- Before: router and icon unit tests failed on the new routes and icons.
  After: `npm test` 120/120, `npm run test:e2e` 122/122.

## Review

Claude session opened by the owner; self-reviewed with critic-ui as a
checklist. No independent reviewer ran.
