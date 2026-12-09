---
id: T005
title: Add a "Game structure" knowledge section to the Hub
status: todo
implementer: codex
reviewer: claude
branch: codex/T005-hub-knowledge-section
depends_on: [T002, T011]   # same hub/public/app.js; T011 first (owner priority)
area: [hub]
scope: [hub/server/**, hub/public/**, hub/package*.json, hub/test/**, hub/README.md]
validation: [unit, e2e]
critics: [critic-ui, critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

The Hub shows the RTS/RPG knowledge base (`content/knowledge/*.md`) as an
organised section: an index grouped by area and one rendered page per area,
with comments working like in the other sections.

## Context

- Pages are Markdown written by Claude (task T006). Each starts with front
  matter: `title`, `area` (group name), `order` (number), `status`
  (`draft` | `reviewed`).
- The Hub serves JSON records today (`hub/server/files.js`,
  `hub/public/app.js`); routes are listed in the regex in
  `hub/server/index.js`.
- Comment targets use paths relative to `content/`
  (`knowledge/economy.md`, field = heading id or null).
- The Hub works offline; no CDN. Use a small local Markdown renderer
  dependency pinned in `package.json`, or a minimal renderer in the repo.
  Rendered HTML must be sanitised (Markdown is versioned, but comments and
  future edits come from the LAN).

## Scope

- `hub/server/files.js`, `hub/server/index.js` (routes only)
- `hub/public/app.js`, `hub/public/style.css`, `hub/public/index.html`
- `hub/package.json`, `hub/package-lock.json`
- `hub/test/knowledge.test.js` (new), fixtures under `hub/test/fixtures/`
- `hub/README.md` (new section on knowledge pages)

## Requirements

1. `GET /api/knowledge` returns the index (id, title, area, order, status),
   sorted by area then order. `GET /api/knowledge/<id>` returns front
   matter and sanitised HTML with heading ids.
2. New nav entry "Game structure" at `/knowledge` and `/knowledge/<id>`;
   index grouped by area; page shows a table of contents and a draft badge.
3. Feedback can target a page or a heading.
4. Invalid ids → 404; files outside `content/knowledge/` are unreachable.

5. Switch the T011 task detail from preformatted text to the same
   sanitised Markdown rendering.

## Acceptance checks

- [ ] Tests first and failing: index ordering, front matter parsing,
      sanitising (script tags and `javascript:` links removed), path
      traversal rejected, heading-target feedback accepted.
- [ ] `npm test` passes.
- [ ] Once T008 exists: a Playwright test opens `/knowledge`, opens a page
      and posts a heading comment.

## Implementer report

## Review
