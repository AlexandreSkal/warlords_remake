---
id: T590
title: Our Citadel and our messengers on the upgrades of the Citadel
status: review
implementer: claude
reviewer: codex
branch: claude/T590-citadel-upgrade-paintings
depends_on: [T553, T587]
area: [art, hub]
scope: [art/concepts/ui/card-style/**, art/pipeline/README.md, content/ui/pictures/dwarves/**, content/art/dwarves/citadel-wbc2/**, hub/server/upgrades.js, hub/server/upgrade-cli.js, hub/test/upgrades.test.js, PROGRESS.md, tasks/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the cards of the Citadel in a match; ask for another picture in the Hub (upgrade/... of the Citadel) where one is not right.
---

## Goal

The owner (2026-12-27): make the levels of the Citadel and the messengers again; they showed a castle and people of WBC2.

## Acceptance checks

- [x] Levels 2 to 5 each show our Citadel at that level; the two messengers are two dwarves of ours.
- [x] `upgrades.test.js`: a step can have a drawing of its own (failed before `only`).
- [x] Seen in a match, from level 1 to level 4 of the Citadel, with both messengers.

## Implementer report

`upgrade-cli.js add ... --only` puts a drawing on one step. The old pictures are still there as v001. The other 20 upgrades of the
Dwarves are still those after WBC2.

## Review

No independent critic ran.
