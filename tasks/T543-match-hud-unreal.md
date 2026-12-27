---
id: T543
title: Build the approved Match HUD (VE02) in Unreal
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T543-match-hud-unreal
depends_on: [T538]
area: [gameplay, art, hub]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/scripts/**, content/ui/**, content/art/ui/match-hud/**, hub/server/ui-layout.js, hub/public/pages/game-ui*.js, hub/test/ui-layout.test.js, hub/e2e/game-ui-layout.spec.js]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the pictures of model/assembled of the Match HUD in the Hub, and approve or refuse them
---

## Goal

The screen of a match in the Unreal game looks and works as the approved design `ui/match-hud` `concept/character@v001` (VE02),
with the values of the match. The owner asked for it with the Hub button of the step "unreal" (2026-12-27).

## Context

- The design: `content/art/ui/match-hud/concept/character/v001/`, drawn from `art/concepts/ui/hud/`.
- The code: `unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/`. Places and keys: `content/ui/layout.json`.
- Owner (T538): smaller pictures of saved armies; troops are trained only at their building; the hero sheet opens at any time.

## Requirements

1. Every action works by click and by key, with tests of both (`WarScreenTest.cpp`).
2. The rules of the match do not change to fit a picture. What the game does not have is left out and told to the owner.
3. The text fits at 1280x720 and 1920x1080.
4. `model/assembled` gets a version with one picture of a real match for each state, named `in-match-*`, for review.

## Acceptance checks

- [ ] New tests fail before the change and pass after it.
- [ ] `build_and_test.sh Warlords.Game` passes in the worktree and in the primary checkout.
- [ ] Hub unit tests and the e2e of the layout page pass.
- [ ] Pictures of a real match at both sizes were looked at.

## Implementer report

(below, when done)

## Review

(Reviewer and critic findings, decision.)
