---
id: T045
title: "Hub UI: WBC2 colour palette, type scale, SVG icons and logo in the shell"
status: done
implementer: codex
reviewer: codex
branch: codex/T045-hub-visual-theme
depends_on: [T040, T041, T043, T044]
area: [hub, ui]
scope: [hub/public/style.css, hub/public/index.html, hub/public/icons/**, hub/public/fonts/**, hub/public/components/nav.js, hub/public/components/navigation.js, hub/public/components/icon.js, hub/public/pages/home.js, hub/server/index.js, hub/README.md, hub/test/**, hub/e2e/**]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Priority 6. The Hub has little colour or identity. Give it the look of
Warlords Battlecry: its palette, clear type hierarchy, icons in the nav
and the new logo.

## Requirements

1. Colour tokens on `:root` taken from WBC2 interface art (sample the
   extracted icons/sprites; document each token and its source in
   `hub/README.md`). Text contrast meets WCAG AA (4.5:1 body, 3:1 large).
2. Type scale: h1 > nav top level (Game/Studio) > h2 > nav children >
   body. A display font for headings is allowed only if bundled locally
   under `hub/public/fonts/` with an OFL licence file (CSP is `self`).
3. Inline SVG icon set in `hub/public/icons/` (one file each, no
   external refs): home, game, studio, models, races, buildings, units,
   tech-tree, ui, world, tasks, feedback, playtests, assets, guide,
   systems, reference, collapse. Used in the nav tree and Home tiles,
   `aria-hidden` with the text label kept.
4. Header shows `brand/logo.svg` (T044) linking to Home; `favicon.svg`
   is the page icon.
5. Cards (race, building, unit) get the themed frame look; hover and
   focus states visible.

## Acceptance checks

- [x] Unit test: every icon file is a safe SVG (same rules as T044) and
      every nav node has an icon; fails first.
- [x] e2e: the header logo is visible and links to `/`; computed contrast
      of body text and nav links is at least 4.5:1.
- [x] Manual: screenshots of Home, `/races/minotaurs/units` and the nav
      collapsed, desktop and 375 px, paths in the report.

## Implementer report

The icon test first failed on the missing SVG directory. The browser test
first failed on the missing header logo. Both passed after implementation.
The browser also measures text contrast and confirms the icon artwork renders.

Real-data captures checked on pc-gamer at 1440 and 375 px:

- `/tmp/T045-home-1440.png`, `/tmp/T045-home-375.png`
- `/tmp/T045-minotaurs-units-1440.png`, `/tmp/T045-minotaurs-units-375.png`
- `/tmp/T045-collapsed-1440.png`, `/tmp/T045-collapsed-375.png`

## Review

### Review 1 (Codex)

Requested stronger coverage for every navigation icon and AA contrast for
the search placeholder. The new tests reproduced the missing collapse icon
declaration and the search placeholder ratio of 4.35:1. The static shell
now declares every icon, the browser checks that every generated icon
loads, and placeholders use the sampled muted text colour.

### Final review (Codex)

Approved with both findings resolved. On pc-gamer, 114 unit tests,
116 browser tests and content validation passed on the final revision.
