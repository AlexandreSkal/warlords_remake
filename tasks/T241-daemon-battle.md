---
id: T241
title: Daemon battle picture, and the Flow stuck on three concepts
status: review
implementer: claude
reviewer: claude
branch: claude/T241-daemon-battle
depends_on: [T239]
area: [art, hub]
scope: [content/art/daemons/aade/**, art/concepts/daemons/daemon/**, hub/server/art-steps.js, hub/test/art-steps.test.js, hub/test/runs.test.js, art/pipeline/README.md, tasks/T232-daemon-options.md, tasks/T239-daemon-bigger-wings.md, tasks/T241-daemon-battle.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the battle picture of VA03 in the Hub, then choose option A in the Flow
---

## Goal

Owner, 2026-12-24: "Faça a cena de batalha. As novas asas estão ok. E veja esse
bug": the Flow still said "Create three concepts" with option A approved.

## Acceptance checks

- [x] `concept/option-a` v003 (VA03) has the sheet of v002 and `in-game.png`.
- [x] With one option approved and another missing, the Flow lets the owner
      choose; without an approval it still asks for the three.
- [x] A newer version of the approved option does not undo that.
- [ ] Owner accepts the picture.

## Implementer report

- Cause: the step needs three `concept/option-*`; only A and C exist (B was never
  drawn, T232). The missing battle picture had no part in it. Fixed in
  `hub/server/art-steps.js`; the new tests failed before the change.
- Unit tests all pass; `flow.spec.js` and `flow-building.spec.js` pass (8).
- Codex refused the picture again (429 until 19:02), so `battle-scene.py` makes it
  from pictures we have. v002 is approved and takes no more files, hence v003.
- The montage shows size and colour. Poses are those of the sheet.

## Review

Self-check only: no independent reviewer ran.
