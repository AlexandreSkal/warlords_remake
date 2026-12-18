---
id: T117
title: Plan and build a definitive game UI layout
status: retired
implementer: claude
reviewer: claude
branch: claude/T117-ui-layout
depends_on: [T115, T116]
area: [gameplay, art]
scope: [game/**, hub/**, content/ui/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). The current UI is not good. Use the WBC2 and AoE2 references to decide where
each component sits, then build that layout so development can continue on a
stable UI.

## Requirements

1. A layout proposal in the Hub (wireframe at 1920x1080 and 1280x720):
   resource bar, day/night, minimap, selection panel, command grid (F1-F9,
   Tab pages), production queue with repeat, control groups, hero panel,
   message log, build warning. Compare with WBC2 and AoE2 side by side.
2. Owner approves the proposal before implementation.
3. Implement it in Godot; keep every click and key test green.

## Acceptance checks

- [ ] Owner approval recorded in this file.
- [ ] Godot tests cover each region at both resolutions.

## Implementer report

### Phase 1: proposal

Claude, 2026-12-18. Branch `claude/T117-ui-layout`. No change in `game/`
(T113 is editing it); the layout is not built in Godot until the owner
approves.

Hub page **Game > UI > Layout proposal** at `/game/ui/layout` (link at the
top of `/game/ui`), drawn from `content/ui/layout.json`:
- Wireframes at 1920x1080 and 1280x720 (SVG, each region links to its card).
- 13 regions, each with position and size per resolution, contents,
  interactions, keys, the WBC2 and AoE2 regions it draws on (links to
  `/reference/ui#screen-...` and `/reference/aoe2/ui#screen-hud`) and why.
  Selection panel has four states: single unit, group, building, mixed.
- Side-by-side table: current Warlords, proposal, WBC2, AoE2, reason.
- Current game: two captures (`content/ui/screenshots/`, from
  `panel_test.gd` and `daynight_test.gd --capture` under headless
  gamescope), its HUD boxes in window pixels and what is missing.
  Findings: the day/night label overlaps the minimap; the build warning
  covers the resource panel; no hero panel, message log or army count; the
  production queue is text above the building.
- 10 open questions, each with a recommended answer.

Proposal in brief (1920x1080): top bar with resources + army count (top
left), idle Peasant button beside it, day/night + match notice and a menu
button top right, build warning top centre, message log on the left edge.
Bottom band 260 px: minimap (left), hero panel, selection panel, production
queue with repeat cycle, command grid (five columns, F1-F9 + Tab page tile,
tactics row) on the right; control groups bar and status line (build
refusals) stacked above the selection panel.

Code: `hub/server/ui-layout.js` (validation, `GET /api/ui/layout`,
`/ui-assets/<name>.png` limited to `content/ui/screenshots`),
`hub/public/pages/game-ui-layout.js`, route, CSS. `ui/layout.json` is
validated as a layout by the content schema and left out of the HUD records.

Red then green: `node --test test/ui-layout.test.js` failed on the missing
`server/ui-layout.js`, then 8 pass (no overlap at either resolution, all on
screen, cited WBC2/AoE2 regions exist in the notes, schema). The 3 new e2e
failed before the page existed, then passed. Final: `npm test` 164 pass,
`npm run test:e2e` 139 pass; `npm run validate-content` shows no `ui/` error.

critic-ui (subagent) requested changes; fixed: Space resets the match today
(now an open question; menu region added for Esc/F10), wireframe with links
uses `role="group"`, stronger focus outline, hero panel wider at 720p,
group keys 0-9, taller day/night box, status text follows `layout.status`,
e2e counts by role. Left: wireframe labels are tiny at 360 px (the tables
carry the same data).

Next: owner answers the questions and approves; then phase 2 builds the
layout in Godot after T113 merges.

## Review

Retired by the owner, 2026-12-18 (Claude session): only one UI for now, the
Classic UI (WBC2 layout on 1920x1080), built in T120. The Hub proposal page
stays as reference.
