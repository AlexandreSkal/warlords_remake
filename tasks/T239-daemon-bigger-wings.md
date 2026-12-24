---
id: T239
title: Daemon option A with bigger wings
status: review
implementer: claude
reviewer: claude
branch: claude/T239-daemon-bigger-wings
depends_on: [T232]
area: [art]
scope: [content/art/daemons/aade/**, art/concepts/daemons/daemon/**, tasks/T232-daemon-options.md, tasks/T239-daemon-bigger-wings.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at VA02 of the Daemon in the Hub and approve it or ask for a new version
---

## Goal

Owner request (Hub button, 2026-12-24), a new version of `concept/option-a`
from v001: "siga o estilo do A mas com asas maiores, veja in game quie as asas
dele sao bem grande". Change nothing else.

## Acceptance checks

- [x] `concept/option-a` v002 (VA02) has `sheet.png`, based on v001.
- [x] Wing span against height as in WBC2: 0.75 in v001, about 1.8 in v002
      (WBC2 portrait: 1.8).
- [x] Body, head, belt, cloth and whip are those of v001.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] `in-game.png`: missing, no image generator has quota.
- [ ] Owner approves VA02.

## Implementer report

- Codex is at its image limit until 19:02 and Antigravity until 2026-12-31, so
  v002 is an edit of v001: `art/concepts/daemons/daemon/bigger-wings.py` cuts out
  the wings of the back view and enlarges them round the shoulder joint.
- The front of the wings had no blue in v001; now it has, as in the WBC2 frames.
- The other faults of v001 stay (see the verdict). They need a new drawing.
- Next: the battle picture with VA02, together with the rest of T232.

## Review

Self-check only: no independent reviewer ran.
