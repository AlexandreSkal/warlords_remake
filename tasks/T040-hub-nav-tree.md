---
id: T040
title: "Hub UX: collapsible navigation tree with Game and Studio as top levels"
status: done
implementer: codex
reviewer: codex
branch: codex/T040-hub-nav-tree
depends_on: []
area: [hub, ux]
scope: [hub/public/index.html, hub/public/components/nav.js, hub/public/components/navigation.js, hub/public/routes.js, hub/public/router.js, hub/public/bootstrap.js, hub/public/style.css, hub/public/pages/races.js, hub/public/pages/race.js, hub/public/pages/game-ui.js, hub/server/index.js, hub/server/navigation.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-architecture]
max_attempts: 2
attempts: 2
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Priority 1 of the redesign the owner asked for on 2026-12-14. Today the
sidebar shows "Game" and "Studio" as small headings, the same size as (or
smaller than) the links under them, so the menu has no visible hierarchy.
The sidebar becomes a navigation tree: Game and Studio are the clear top
levels, children are indented under them, and every branch can be
collapsed until only "Game" and "Studio" remain.

This replaces the Game section of the T012 proposal (owner: "it looks
bad"). Classification used from now on: **Game** = what the game is
(models, UI, world); **Studio** = how we build it (tasks, feedback,
reference, guide).

## Target tree

```
Warlords Hub (logo, links to Home)
Game
  3D Models
    Races
      <every WBC2 race: Humans, Dwarves, Undead, Barbarians, Minotaurs,
       Orcs, High Elves, Wood Elves, Dark Elves, Fey, Dark Dwarves, Daemons>
        Buildings      /races/<race>/buildings
        Units          /races/<race>/units
        Tech tree      /races/<race>/tech-tree
  UI                   /game/ui   (HUD: minimap, panels; content in T042)
  World                /world
Studio
  Tasks, Feedback inbox, Playtests, Assets, Design guide, Systems,
  Reference: WBC2
```

## Requirements

1. Top levels (Game, Studio) are visibly the largest nav labels (bigger,
   bold, uppercase or small caps, with room for an icon added in T045);
   each deeper level is indented and drawn with tree guide lines.
2. Every node with children has a disclosure button (`aria-expanded`,
   chevron). Clicking the label of a branch with its own page navigates;
   the chevron only toggles. A "Collapse all" control folds everything
   so only Game and Studio show.
3. Open/closed state is kept per viewer in `localStorage` (wrapped in
   try/catch; the nav works without it). The current page's ancestors are
   always expanded and the current node has `aria-current="page"`.
4. The race list comes from the server (`/api/navigation`): the WBC2 races
   in `tech-tree.json` order, merged with `content/races/*` by id (slug of
   the WBC2 name, e.g. `high-elves`). A race with design content shows
   its design name; races without it still appear.
5. New routes `/races/<race>/buildings`, `/races/<race>/units` and
   `/game/ui` render a page (simple list or empty state is enough here;
   T041 and T042 fill them). Unknown race ids render `missing()`.
6. Vision, Decisions, Heroes and Magic leave the nav and the Home "What
   moved" list (owner: not useful now). Their routes keep working; no data
   is deleted.
7. Breadcrumbs follow the tree labels: `Home › Game › 3D Models › Races ›
   Minotaurs › Units`.
8. Mobile: the existing Menu toggle still opens the tree; no horizontal
   scroll at 375 px.

## Acceptance checks

- [x] Unit test for the `/api/navigation` race list (WBC2 order, merge
      with content, slug ids) fails first, then passes.
- [x] e2e: Game/Studio headings have a larger computed font size than
      their children; Collapse all leaves only two visible top nodes;
      state survives a reload; `/races/minotaurs/units` expands Game › 3D
      Models › Races › Minotaurs and marks Units current; keyboard
      Enter/Space toggles a branch.
- [x] e2e: Vision, Decisions, Heroes, Magic links are not in the nav;
      `/design/vision` still renders.
- [x] `npm test`, `npm run test:e2e`, `npm run validate-content` green.

## Implementer report

- server/index.js, server/navigation.js and test/navigation.test.js. Red 1 failed (missing module), green 1 passed for reference order, slug IDs and design overrides.
- public/index.html, components/nav.js and navigation.js, bootstrap.js, routes.js, pages/race.js and game-ui.js, style.css. Updated e2e/navigation.spec.js and fixtures/reference/tech-tree.json. Red waiting for Game button, green 2 passed including keyboard, persistence and 375px. Home migration link filtered in bootstrap because home.js is outside scope.
- Windows unit 102 passed, 3 skipped. Playwright 105 passed, 2 skipped. Content 10 files, zero errors or warnings.

### Revision 1

server/index.js exposes design IDs. components/nav.js returns navigation data to bootstrap.js for reference-only tech tree routing. e2e/navigation.spec.js received Page not found for Minotaurs before the fix, then passed. Windows unit 102 passed (3 skipped), e2e 106 passed (2 skipped), content clean.

### Revision 2

components/navigation.js and e2e/navigation.spec.js. Expected Frontier Rangers, received Rangers. After retaining tree labels, Windows unit 102 passed (3 skipped), e2e 107 passed (2 skipped), content clean.

## Review

#### Revision 1

server/index.js exposes design IDs. components/nav.js returns navigation data to bootstrap.js for reference-only tech tree routing. e2e/navigation.spec.js received Page not found for Minotaurs before the fix, then passed. Windows unit 102 passed (3 skipped), e2e 106 passed (2 skipped), content clean.

### Revision 2

components/navigation.js and e2e/navigation.spec.js. Expected Frontier Rangers, received Rangers. After retaining tree labels, Windows unit 102 passed (3 skipped), e2e 107 passed (2 skipped), content clean.

## Reviewer (Codex) 1

1. hub/public/components/nav.js:31 exposes Tech tree for reference-only races but pages/tech-tree.js:111 returns missing. Validate against the merged roster, render an empty state and cover it in Playwright.

#### Revision 2

components/navigation.js and e2e/navigation.spec.js. Expected Frontier Rangers, received Rangers. After retaining tree labels, Windows unit 102 passed (3 skipped), e2e 107 passed (2 skipped), content clean.

## Reviewer (Codex) 2

1. hub/public/components/navigation.js:25 drops custom race labels from detail breadcrumbs. Preserve tree labels and test.

### Reviewer (Codex) 3

Approved after the reference-only and breadcrumb fixes. Linux unit 105 passed, Playwright 109 passed twice, content and encoding clean.
