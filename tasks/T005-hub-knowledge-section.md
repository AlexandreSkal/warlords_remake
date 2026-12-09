---
id: T005
title: Add a "Game structure" knowledge section to the Hub
status: done
implementer: codex
reviewer: claude
branch: codex/T005-hub-knowledge-section
depends_on: [T002, T011]   # same hub/public/app.js; T011 first (owner priority)
area: [hub]
scope: [hub/server/**, hub/public/**, hub/package*.json, hub/test/**, hub/README.md]
validation: [unit, e2e]
critics: [critic-ui, critic-security]
max_attempts: 2
attempts: 2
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
- `hub/server/update-hook.js` and `hub/test/update-hook.test.js` (only the
  review fix below; added by the coordinator)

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

### Changes round

- `hub/server/files.js` renders list continuations, nested lists and simple
  tables in knowledge and task pages. It escapes raw HTML as prose and adds
  `rel="noreferrer"` to HTTP(S) links.
- `hub/public/index.html`, `hub/public/style.css` and `hub/public/app.js`
  scope the menu to the main navigation, cap prose at 75ch, show draft
  badges in the index, include the page title in heading feedback labels,
  and link missing knowledge pages back to Game structure.
- `hub/server/index.js` and `hub/server/update-hook.js` read feedback from
  the configured directory and filter for design JSON targets before taking
  the first 20.
- `hub/test/knowledge.test.js`, `hub/test/fixtures/knowledge/` and
  `hub/test/update-hook.test.js` cover these server behaviors with small fixtures.

**Red output** from focused `node --test` runs:

```text
Markdown list items keep continuation lines and indented sublists
  Expected the continuation inside <li>; got <li>Gather supplies</li></ol><p>across two lines</p>.
task details show simple Markdown tables with column headings
  AssertionError: The expression evaluated to a falsy value [expected table markup].
raw HTML lines render as escaped prose, and unsafe links and code stay inert
  Expected /<p>&lt;img src=x onerror=alert\(1\)&gt;<\/p>/; got <pre>&lt;img src=x onerror=alert(1)&gt;</pre>.
Update batches only design feedback from the configured content directory
  Actual pendingIds: []; expected ['eaca627e-5f71-4508-ba0e-f9b4d7d0ea14'].
  After wiring the directory: actual pendingIds held all 20 knowledge IDs; expected the unit ID.
the Hub links to Game structure and serves valid knowledge page URLs
  AssertionError: The input did not match the regular expression for Game structure inside <nav class="main-nav">.
```

**Green output** from `node --test hub/test/knowledge.test.js hub/test/update-hook.test.js`:

```text
tests 16
pass 16
fail 0
skipped 0
```

**Full suite and blockers**

- `npm.cmd test`: 30 tests, 28 passed, 1 failed, 1 skipped (Windows file
  symlink permission). The existing assertion in `hub/test/tasks.test.js:113`
  expects escaped raw HTML inside `<pre>`. Review item 1 requires a
  paragraph. The detailed Scope excludes that test file.
- `npm.cmd run test:e2e`: `Missing script: "test:e2e"`. Browser validation
  remains in T008.
- `py -m unittest` in `reverse-engineering/scripts/`: `No installed Python found!`.
  The temporary interpreter download failed with socket error 10013 and
  the escalation request failed.
- `node --check hub/public/app.js` and `git diff --check` passed. A direct
  check rendered heading IDs on all 22 knowledge pages and table column
  headings in the actual T011 task.
- Git staging failed with `Permission denied` on the worktree's `index.lock`.
  All edits are in the worktree for the coordinator.

### Round 2

- `hub/test/tasks.test.js` now expects the rendered paragraph with escaped
  script text and retains the assertion against a raw script tag.

**Red** (`npm.cmd test` in `hub/`, before updating the assertion):

```text
AssertionError [ERR_ASSERTION]: The input did not match the regular expression /<pre[^>]*>[\s\S]*&lt;script&gt;alert\("fixture"\)&lt;\/script&gt; &amp; text[\s\S]*<\/pre>/.
tests 30
pass 28
fail 1
skipped 1
```

**Green** (`npm.cmd test` in `hub/`):

```text
tests 30
pass 29
fail 0
skipped 1
```

Windows skipped the existing symlink test because it lacks permission to
create file symlinks. Git staging was denied when creating `index.lock`.
The changes remain in the worktree.

## Review

Reviewer (Claude), attempt 1, 2026-12-09: **request changes**.

Checks on pc-gamer: `npm test` 26/26; `/api/knowledge` lists the 22
pages in 7 areas; `..%2F..%2FAGENTS` -> 404. critic-security approves;
critic-ui requests changes. Fix:

1. **Renderer (UI 1, major).** A list item continues until a blank line,
   a new marker, a heading or a code fence (today 324 continuation lines
   in 12 files break lists, including task files). Support simple tables
   (header row, `|---|` row, body) as `<div class="table-wrap"><table>`
   with `th scope="col"`. Indented markers (2+ spaces) become nested
   lists. A line starting with `<` is a paragraph, not code (UI 7).
   Tests for each, including `tasks/T011-hub-task-board.md`-style tables.
2. Scope the menu styles and active-link script to the main nav
   (`.main-nav`) so "On this page" links look like links (UI 2).
3. Comment dialog label `page title > heading` (UI 3); draft badge in the
   index list using the existing `.draft` style (UI 4, 10);
   `max-width: 75ch` for prose (UI 5); "Back to Game structure" on the
   not-found page (UI 11).
4. **Update batch (Security 1).** In `update-hook.js`, keep only
   applicable targets (`races/`, `units/<race>/`, `worlds/` JSON files)
   before taking the batch of 20; others stay pending and are not sent.
   Test: 20 knowledge comments + 1 unit comment -> the unit comment is
   sent. Pass the feedback/content dir from `index.js` to the hook so
   `HUB_CONTENT_DIR` also applies there (Security 2).
5. External links get `rel="noreferrer"` (Security 5). Unit tests for the
   sanitiser edge cases listed by critic-security 6 (`//evil.com`,
   `/\evil.com`, mixed-case and entity-encoded `javascript:`, quote in
   URL, `data:`, `<img onerror>`, unclosed fence, `# <script>`).

Moved to T008: browser cases for the page TOC, heading comment buttons,
draft badge, `#heading` links and 375 px width.

Reviewer (Claude), round 2 note: `hub/test/tasks.test.js` is now in scope
for one change only. Its assertion at line ~96 still expects the task body
in `<pre>`; requirement 5 switched task detail to rendered Markdown.
Update the assertion to check the rendered, escaped output (the
`<script>` text must still appear escaped, never as a tag). Then status
`review`.

Reviewer (Claude), attempt 2, 2026-12-09: **approve, merged**. Hub tests
30/30 on pc-gamer. Checked the server-rendered HTML: multi-line and
nested lists (production-scope-milestones), the T011 decisions table,
external links with noreferrer, task `<script>` text escaped. Visual
check in a browser could not run (Playwright browser download stalled
on pc-gamer); moved to T008 together with the browser cases listed
above.
