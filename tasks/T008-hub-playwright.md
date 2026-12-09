---
id: T008
title: Playwright end-to-end suite for the Hub
status: done
implementer: codex
reviewer: claude
branch: codex/T008-hub-playwright
depends_on: [T002, T011]   # tests T002 labels and the T011 board
area: [hub, infra]
scope: [hub/package*.json, hub/playwright.config.js, hub/e2e/**, hub/server/index.js, hub/README.md, .gitignore]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
---

## Goal

Browser behaviour of the Hub is checked by an automated, headless suite
that the task runner uses as the gate for any UI change.

## Context

- Hub: Node, `npm start`, port from `HUB_PORT`; content root and
  reference dir are configurable (`HUB_REFERENCE_DIR`). Tests must start
  their own server on a free port with fixture content and fixture
  reference data, never the live `content/`.
- Runs on `pc-gamer` (CachyOS, Chromium headless) and on Windows.

## Scope

- `hub/package.json`, `hub/package-lock.json`
- `hub/playwright.config.js`, `hub/e2e/**` (tests and fixtures)
- `hub/server/index.js` only if a content-root override is needed
  (`HUB_CONTENT_DIR`), with a unit test
- `hub/README.md` (how to run), `.gitignore` (reports)

## Requirements

1. `npm run test:e2e` starts the Hub against fixtures and runs Chromium
   headless. Pin `@playwright/test`.
2. Cover: navigation to each section; a reference table renders with
   icons; record detail opens; posting a comment creates a feedback file
   in the fixture dir; Update button calls `/api/update` (stubbed); the task board (T011) shows
   groups and Closed expands on click.
3. On failure, keep trace and screenshot under `hub/test-results/`
   (gitignored).

## Extra cases from reviews (T005, T011)

- Task board: Closed state restored from localStorage and works without
  it; menu highlight; Closed opens with the keyboard.
- Knowledge: page TOC links, heading comment buttons, draft badge,
  `#heading` links, 375 px width without horizontal scroll.
- Security cases in the browser: symlinked task hidden; double-encoded
  ids 404.
- Install note: on pc-gamer `npx playwright install chromium` stalled
  after the download (2026-12-09); check the cache and document a working
  install (or a pinned system browser) in `hub/README.md`.

## Acceptance checks

- [ ] Each e2e test seen failing once (e.g. against a wrong selector or
      before the fixture exists), then passing.
- [ ] `npm test` and `npm run test:e2e` pass on Windows; reviewer runs both
      on `pc-gamer`.

## Implementer report

### Changed files

- `hub/package.json` and `hub/package-lock.json` pin Playwright 1.58.2 and expose `npm run test:e2e`.
- `hub/playwright.config.js` runs Chromium headless and retains failure traces and screenshots.
- `hub/e2e/hub-fixture.js` starts one Hub per worker on a loopback port allocated by the OS, with temporary copies of the committed fixtures under `hub/e2e/fixtures/`.
- `hub/e2e/{navigation,reference,feedback,tasks,knowledge}.spec.js` cover navigation, reference labels and icons, record details, feedback files, the stubbed Update request, Tasks, Knowledge and rejected IDs.
- `hub/README.md` documents the headless-only browser install and cache inspection. `.gitignore` excludes local dependencies and Playwright artifacts.

### Failing runs on Windows

Excerpts from `npm run test:e2e` before adding fixture data or correcting deliberate negative checks:

```text
Navigation:
locator.click: Test timeout of 30000ms exceeded.
waiting for getByRole('navigation', { name: 'Main navigation' }).getByRole('link', { name: 'Task board', exact: true })
1 failed

Reference and feedback:
Locator: getByRole('row', { name: /Moss Sentinel/ }).getByRole('cell', { name: 'Rangers', exact: true })
Locator: getByRole('link', { name: 'Moss Sentinel (URES)' })
Locator: getByRole('link', { name: 'Frontier Rangers' })
Locator: getByText('Update request saved with 2 pending comments.', { exact: true })
Expected: visible
Error: element(s) not found
4 failed, 1 passed

Tasks, Knowledge and encoded IDs:
Working group: Expected "Working (2)", Received "Working (1)"
Locator: getByText('Closed tasks (1)', { exact: true })
Locator: getByRole('link', { name: 'Patrol rules' })
Expected: visible
Error: element(s) not found
Expected: 403
Received: 404
4 failed, 1 skipped, 5 passed

Symlink negative control (a regular copy at the link path):
Locator: getByRole('link', { name: /T098|External task/ })
Expected: 0
Received: 1
```

Playwright reported a screenshot and a trace for the deliberate failures.

### Passing runs on Windows

```text
npm test
ℹ tests 30
ℹ pass 29
ℹ fail 0
ℹ skipped 1

npm run test:e2e
Running 10 tests using 5 workers
1 skipped
9 passed (4.9s)
```

### Blockers and open questions

- Windows denied file symlink creation. The unit test and browser test for file symlinks skipped. The browser test's regular-file negative control failed as expected. Verify the real symlink case on pc-gamer.
- Chromium Headless Shell 145.0.7632.6 (revision 1208) installed successfully on Windows using `install chromium --only-shell`. The CachyOS install and both Hub suites remain for reviewer verification.
- The additional `python3 -m unittest` command in the workflow could not start because this Windows environment has no Python interpreter.
- Git could not create the worktree's `index.lock` in the sandbox. The implementation and this report are present in the worktree for the coordinator to commit.

### Changes round (attempt 1)

- `hub/README.md` documents the reviewer-verified Chromium installation fallback for pc-gamer and the source of both pinned versions.
- `hub/e2e/hub-fixture.js` runs a temporary copy of the Hub and its static assets, so the Update hook resolves logs inside the fixture tree. The child server overrides inherited `CLAUDE_BIN` with a missing path in that tree.
- `hub/e2e/feedback.spec.js` checks the real Update endpoint's disabled launch and temporary log. The browser Update button still uses its stubbed request. The comment test seeds prior feedback, compares the directory before and after saving, then checks the new file.
- `hub/e2e/knowledge.spec.js` checks the Draft badge on the index and establishes the heading's offscreen position before checking TOC navigation and direct fragment loading.
- `hub/e2e/navigation.spec.js` checks `aria-current="page"` on each section link. `hub/e2e/tasks.spec.js` uses Tab to reach Closed and checks symlink exclusion on the board and both task API routes.
- `hub/playwright.config.js` rejects focused tests in all environments.

Windows red runs (output excerpts):

```text
npm run test:e2e -- --grep "fixture server disables"
Error: expect(received).toBeDefined()
Received: undefined
1 failed

npm run test:e2e -- --grep "saving a race comment"
expect(others).toEqual([])
Expected: []
Received: ["9a907e70-a975-49fe-9994-6855e520485b.json"]
1 failed
```

The isolation red run used an inherited missing executable as a safe control. Update returned 503 without the expected log filename. The green run passed with a different inherited missing executable, confirming the fixture override. Both red runs retained traces and the browser comment failure also retained a screenshot. Each focused green run reported `1 passed`.

Windows full runs (Chromium Headless Shell used a worktree-local cache):

```text
npm test
tests 30
pass 29
fail 0
skipped 1

npm run test:e2e
Running 11 tests using 5 workers
1 skipped
10 passed (9.4s)
```

Windows skipped one file-symlink case in each suite. The reviewer can exercise the new API assertions on pc-gamer. The workflow's `python3 -m unittest` could not start because no Python interpreter is installed. Git staging failed with `index.lock: Permission denied`, so the changes and report are left in the current worktree for the coordinator.

## Review

Reviewer (Claude), attempt 1, 2026-12-09: **request changes**.

On pc-gamer: `npm test` 30/30, `npm run test:e2e` 10/10 (symlink case
runs on Linux). `npx playwright install chromium` hangs during
extraction there (Node 26). Working install, verified by the reviewer:

```sh
V=1208; CFT=145.0.7632.6   # from node_modules/playwright-core/browsers.json
cd ~/.cache/ms-playwright && mkdir -p chromium-$V chromium_headless_shell-$V
curl -fL -o /tmp/c.zip https://cdn.playwright.dev/builds/cft/$CFT/linux64/chrome-linux64.zip
curl -fL -o /tmp/h.zip https://cdn.playwright.dev/builds/cft/$CFT/linux64/chrome-headless-shell-linux64.zip
unzip -q /tmp/c.zip -d chromium-$V && unzip -q /tmp/h.zip -d chromium_headless_shell-$V
touch chromium-$V/INSTALLATION_COMPLETE chromium_headless_shell-$V/INSTALLATION_COMPLETE
```

critic-ui findings to fix:

1. **F1 (blocking)** `hub/README.md`: document the working install above
   as the pc-gamer/CachyOS fallback, with the note that revision and CfT
   version come from `node_modules/playwright-core/browsers.json` and
   change with the Playwright version. Remove the unverified
   `--only-shell` claim.
2. **F2 (major, security)** `hub/e2e/hub-fixture.js`: the spawned Hub
   must never reach the real Claude CLI. Set `CLAUDE_BIN` to a stub
   inside the temp dir that exits 0 (or a missing path), and point any
   content/feedback/log dirs at the temp dir.
3. F3: compare the feedback dir before/after saving instead of expecting
   exactly one file. F4: assert the heading is not in the viewport before
   the TOC click / hash load. F5: reach Closed with `Tab` and check
   `toBeFocused()` before Enter. F7: symlinked task also 404 on
   `/api/tasks/T098` and absent from `/api/tasks`. F8: `forbidOnly: true`
   (at least when `CI` is set). F6 (test part): check `aria-current` in
   the navigation loop where it exists. N3: test the Draft badge on the
   knowledge index.

Moved to T013 (app code, outside this scope): feedback `<dialog>`
accessible name (F11), "1 pending comments" plural (F12), aria-current
on sub-pages (F6 app part).

Reviewer (Claude), attempt 2, 2026-12-09: **approve, merged**. On
pc-gamer `npm test` 30/30 and `npm run test:e2e` 11/11; fixture Hub uses
a disabled `CLAUDE_BIN`; README documents the manual browser install
that works on pc-gamer. critic-ui blocking findings F1/F2 fixed; app
follow-ups moved to T013.
