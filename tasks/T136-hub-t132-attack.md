---
id: T136
title: Show the T132 one-handed attack in the Hub art pipeline
status: review
implementer: claude
reviewer: claude
branch: claude/T136-hub-t132-attack
depends_on: [T132, T133]
area: [hub, art]
scope: [hub/**, content/art/**, tasks/T136-hub-t132-attack.md, PROGRESS.md]
validation: [e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action: Approve the merge, then approve or reject attack v002 and attack-t2 v002 in the Hub.
---

## Goal

Owner request (2026-12-22): import the new T132 Dwarf Infantry attack into
the Hub. The `animation/attack` and `attack-t2` slots still hold the T130
Tripo slash. The owner also asked, on `attack-t2` v001, for a less stiff
motion with the head up and no axe or shield hitting the body.

## Requirements

1. `animation/attack` v002 (tier 1) and `animation/attack-t2` v002 (tier 2)
   from `art/models/dwarves/dwarf-infantry/previews/`, with the contact
   sheet, the Idle → Attack chain clip and the clip data from `clips.json`
   (29 frames at 24 fps, hit on frame 14). Left in review for the owner.
2. The rejected Tripo take as `animation/attack-tripo` v001 (hard_fail).
3. In animation slots the video is the main file even when the version also
   has images (the contact sheet becomes a link).

## Acceptance checks

- [x] e2e: an animation version with a sheet and a video shows the video.
- [x] Manual: the dwarf page plays the new attack per tier.

## Implementer report

Claude, 2026-12-22, manual session.

- Hub: `primaryFile(version, stage)` puts the video first in animation slots;
  the e2e for it failed before the change.
- Imported: `animation/attack` v002 (attack-tier1.mp4, chain-tier1.mp4,
  attack-sheet.png), `animation/attack-t2` v002 (attack-tier2.mp4, closes
  the owner's request r001 as done in v002), `animation/attack-tripo` v001
  (hard_fail, the rejected Tripo take). Both v002 stay in review: the owner
  asked for changes after T132 closed, so the owner approves them in the Hub.
- Before the worktree existed, a chained command ran in the primary checkout
  and changed the e2e fixtures there; reverted (only my files). The owner's
  Hub requests in `content/art/dwarves/dwarf-infantry/art.json` were committed
  to main first (a158179).
- Checks: `npm test` 183/183, `npx playwright test` 151/151; page checked on
  a private port: the new attacks play per tier, no console errors.

No independent reviewer ran.

## Review
