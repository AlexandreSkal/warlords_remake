---
id: T636
title: Borders of the provinces on the map of Etheria, and zoom
status: review
implementer: claude      # session opened by the owner, 2026-12-29
reviewer: claude
branch: claude/T636-etheria-borders-zoom
depends_on: [T628, T631]
area: [hub, data, map]
scope: [hub/**, art/models/world/etheria/**, content/world/etheria*, tasks/T636-*, PROGRESS.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at /world/provinces, zoom in and say if borders, names and the new picture stay
---

## Goal

Owner, 2026-12-29: mark the borders of the lands that were proposed, and zoom in and out of the map.

## Requirements

1. Every province has its border on the map; borders between races stand out; capitals and names are written.
2. Zoom with wheel, buttons, keyboard and two fingers; drag to move; a click still chooses a province.

## Acceptance checks

- [x] `hub/e2e/provinces.spec.js`: borders, names, zoom, drag, keyboard; failed first where names of ordinary provinces were missing.
- [x] `hub/test/campaign.test.js`: every province has a shape; `test_borders.py`: each border once, the same line on both sides.
- [ ] The owner sees it.

## Implementer report

- `art/models/world/etheria/borders.py` traces the provinces into lines, `provinces.py` writes them to `content/world/etheria/borders.json`.
- `hub/public/components/zoom-map.js` shows them as SVG, up to 8 times nearer. The page of WBC2's map keeps its own component.
- The picture on the page is now the vivid one of T631 (option D v005), the one recommended to the owner. The owner has not approved it by
  name: v003 comes back with `provinces.py` and the picture `tripo-inside-v3.png`.
- The picture has 1536x1152 pixels: from about 300 % on it is soft, the lines are not. A larger one needs an upscale in Tripo, which may cost
  credits: not done.
- Unit: 379 pass. e2e in two parts: 234 pass, one did not run, `flow.spec.js:22` failed: it counted a launch of another test on the same server.
  Alone it passes, here and on main.

## Review

No independent critic ran.
