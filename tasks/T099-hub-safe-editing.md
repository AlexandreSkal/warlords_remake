---
id: T099
title: Edit balance, mechanics and attributes files safely from the Hub
status: todo
implementer: claude
reviewer: claude
branch: claude/T099-hub-safe-editing
depends_on: [T098]
area: [hub]
scope: [hub/server/**, hub/public/**, hub/test/**, hub/e2e/**, content/AGENTS.md, .gitignore]
validation: [unit, e2e]
critics: [critic-security, critic-data, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). The owner edits game data directly in the Hub. Agents edit the same files.
Nothing is overwritten silently. Ideas adopted from the Mr. Mak workspace
(`desktop/service/card-documents.mjs`, `card-schema.mjs`, `docs/editable-cards.md`).

## Context

- Today the Hub has no edit route; only feedback, update and comparisons POST.
- Validator: `hub/server/schema/index.js`.
- Hub edits stay uncommitted on main (owner, Q13); an agent reviews and commits.

## Requirements

1. One JSON file per item: `content/balance/units/<id>.json`,
   `content/mechanics/<id>.json`, `content/attributes/<id>.json`, each with
   `format` and `version`. Unknown fields and versions are rejected.
2. One validator shared by the server, the browser form and a CLI command for
   agents. A looser draft check lets a form show errors while typing.
3. Save route: the client sends the sha256 it read; the server answers 409 if
   the file changed, re-checks before an atomic replace, and keeps a backup in
   a gitignored folder. A failed save keeps the draft in the browser.
4. "Pending changes" page: files changed since the last commit, with a diff.
5. Mechanics carry `status: proposed | accepted | implemented | verified`.
6. `content/AGENTS.md`: re-read before editing, keep untouched fields,
   validate, write atomically. The Update prompt (`update-hook.js`) includes
   it, and a comment whose edit fails validation stays pending.
7. The LAN Hub has no sign-in: limit writes to these three folders, check the
   Host header as the existing routes do, and cap request size.

## Acceptance checks

- [ ] Test: concurrent save returns 409 and leaves the file unchanged.
- [ ] Test: invalid or unknown-version file is rejected by server and CLI.
- [ ] Test: path outside the three folders is refused.
- [ ] e2e: edit a value, see it in Pending changes.

## Implementer report

## Review
