---
id: T543
title: Build the approved Match HUD (VE02) in Unreal
status: review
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

- [ ] New tests fail before the change and pass after it. (Partly: see the report.)
- [x] `build_and_test.sh Warlords.Game` passes in the worktree and in the primary checkout.
- [x] Hub unit tests and the e2e of the layout page pass.
- [x] Pictures of a real match at both sizes were looked at.

## Implementer report

Built (Claude, 2026-12-27), as VE02: army, idle builders and next building at the top left; resources and clock at the top
right; saved armies down the left edge; hero plate at the bottom left with his sheet (I or its button, at any time);
selection, 4 x 3 orders and minimap at the bottom right; pages with tabs, cards, words of the card and queue over them.
Pictures: `model/assembled` v001 of `ui/match-hud`, seven, on L_Match with the test hero that `play_match.sh --hands` leaves.

Left out, because the match does not have it: mana and spells of the hero (F1 to F4), items, bag and quick spells, points
spent during the match (still after it), formation (F), attack mine (T). Cards use the pictures from the 3D models, and
initials where there is none (Titan, researches, spells, attitudes), not drawn heads. The hero does not build.

Differences to know: attitudes are three orders (V, D, J) when there is room; Ctrl+D (tear down) is also an order, and does
nothing while a page is open. The hero sheet is narrower than drawn, since it has no bag. A smaller reason stands on the
card ("Needs Citadel 2"), all of it in the text under the cards. Panels are plain; the stone of VE03 (T548) is a later step.

Checked: `Warlords.Game` in the worktree and, after the merge, in the primary checkout; Hub `npm test` (334) and the e2e of the layout page; `check_hud.sh` at 1920x1080
and 1280x720; `play_match.sh` --hands, --menu, --level, --fog and --raise (Citadel to level 3). The pictures were looked at.
Red run: with the old code only Faces and Layout were seen failing before the engine stopped at Orders, so the other new
tests were not seen failing first. No independent reviewer or critic ran.

## Review

(Reviewer and critic findings, decision.)
