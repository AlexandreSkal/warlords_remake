---
id: T284
title: A real match on L_Westeros
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T269-westeros-map
depends_on: [T269, T279]
area: [art, gameplay]
scope: [unreal/**, tasks/T284-westeros-match.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-24): bring L_Westeros to `main` and make it a real match: the
player against the computer, two starts, mines, ways between them.

## Acceptance checks

- [ ] Two starts and mines that are as far for both sides.
- [ ] Every way open, no trunk can be walked through, buildings fit in the bases.
- [ ] True clicks and keys place buildings near each start, win, and play again.
- [ ] Computers play whole matches on it; neither side wins them all.
- [ ] L_Match still passes with the changed scripts.
