---
id: T044
title: "Art: Warlords Hub logo (reimagined from the WBC2 logo)"
status: todo
implementer: codex
reviewer: codex
branch: codex/T044-hub-logo
depends_on: []
area: [art]
scope: [hub/public/brand/**, hub/test/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Priority 5 (independent; can run any time). A logo for **Warlords Hub**,
a reimagining of the Warlords Battlecry 2 logo style: heavy engraved
lettering, gold/bronze on dark iron, a heraldic mark (shield, crossed
blades or crown). No "2", no "Battlecry" in the wordmark: the text is
"Warlords Hub".

## Requirements

1. Hand-written SVG (no raster, no external fonts: letters as paths or a
   bundled OFL font converted to paths), in `hub/public/brand/`:
   - `logo.svg` full lockup (mark + "WARLORDS" + smaller "HUB"),
     readable from 160 px wide;
   - `mark.svg` square mark alone, readable at 32 px;
   - `favicon.svg` simplified mark for 16-32 px;
   - `variants/` with 3 alternative lockups so the owner can pick.
2. Colours from the WBC2 palette (dark iron, gold, blood red); list the
   hex values in `hub/public/brand/README.md` with where each was taken.
3. Each SVG has `viewBox`, `role="img"` and `<title>`, no scripts, no
   external references (unit test checks this).
4. Report gives the URLs to view each file on the running Hub
   (`/brand/...`) and a PNG preview path rendered with ImageMagick.

## Acceptance checks

- [ ] Unit test: every SVG in `brand/` parses, has viewBox and title,
      contains no `<script>`, `on*=` attributes or external `href`; it
      fails before the files exist.
- [ ] Manual: previews at 16, 32, 160 and 480 px attached in the report.

## Implementer report

## Review
