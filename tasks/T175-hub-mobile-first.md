---
id: T175
title: Hub designed for the phone first
status: done
implementer: claude
reviewer: claude
branch: claude/T174-hub-fast-mobile-flow
depends_on: [T174]
area: [hub]
scope: [hub/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-23): the Hub is often used from the phone, so it must be mobile
first and very responsive.

## Requirements

1. On a phone the header is one short row and the main places are one tap away
   at the bottom of the screen.
2. Unit art reads as cards, not a wide table. Buttons are at least 44 px high.
3. No page scrolls sideways at 360 px; inputs do not make iOS zoom.
4. The desktop layout stays.

## Acceptance checks

- [x] Playwright checks at phone size for the main pages.
- [x] Looked at in screenshots.

## Report

Header, bottom bar, unit cards and touch sizes are in `hub/public/style.css`; checked by
`hub/e2e/mobile.spec.js` at 360 px on eight pages and in screenshots at 390 px. Not tested on a real phone.

No independent reviewer ran; the critics were used as checklists.
