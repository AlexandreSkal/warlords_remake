---
id: T005
title: Add a "Game structure" knowledge section to the Hub
status: review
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

- [x] Tests first and failing: index ordering, front matter parsing,
      sanitising (script tags and `javascript:` links removed), path
      traversal rejected, heading-target feedback accepted.
- [x] `npm test` passes.
- [ ] Once T008 exists: a Playwright test opens `/knowledge`, opens a page
      and posts a heading comment.

## Implementer report

- `hub/server/files.js` loads bounded Markdown files, parses metadata, sorts
  the index, and renders safe HTML and heading IDs. `hub/server/index.js`
  serves knowledge routes, validates feedback targets, and renders task details
  with the same renderer. The task JSON API still returns the original body.
- `hub/public/app.js`, `hub/public/index.html`, and `hub/public/style.css`
  add the navigation, grouped index, table of contents, draft badge, and
  feedback controls. `hub/README.md` documents authoring and the API.
- `hub/test/knowledge.test.js` and `hub/test/fixtures/knowledge/` cover the
  HTTP behavior using an isolated content directory and committed-size fixtures.

### Red

Runs of `node --test test/knowledge.test.js` before the corresponding
production changes. Relevant assertion output, in order:

```text
✖ knowledge index orders pages by area and numeric order and parses front matter
  404 !== 200
✖ knowledge details render safe Markdown and expose unique heading anchors
  404 !== 200
✖ feedback accepts existing page and heading targets and rejects unknown headings
  400 !== 201
✖ the Hub links to Game structure and serves valid knowledge page URLs
  404 !== 200
✖ task details render the same safe Markdown as knowledge pages
  The input did not match the regular expression /<h2 id="section-acceptance">Acceptance<\/h2>/.
✖ knowledge details render safe Markdown and expose unique heading anchors
  200 !== 404
```

The last failure sent an encoded dot segment in the original HTTP request
target. URL normalization had routed it to the task API.

### Green

`npm.cmd test` in `hub/`:

```text
ℹ tests 26
ℹ pass 25
ℹ fail 0
ℹ skipped 1
```

Windows skipped the existing task symlink test because file symlink creation
requires permission. A direct read of the 22 real knowledge pages rendered
heading anchors on every page. `node --check hub/public/app.js` and
`git diff --check` passed.

### Blockers and open checks

- `npm.cmd run test:e2e` returned `Missing script: "test:e2e"`. The browser
  check remains pending on T008.
- `python3 -m unittest` in `reverse-engineering/scripts/` could not start.
  Windows has no Python interpreter, the sandbox denied the download, and
  the escalation request failed.
- Git staging returned `Permission denied` creating the worktree's
  `index.lock`. The changes and this report are in the worktree for the
  coordinator to commit.

## Review
