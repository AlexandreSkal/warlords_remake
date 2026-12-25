---
id: T356
title: Citadel with fire, banners and an open window, and into the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T356-citadel-va08-unreal
depends_on: [T329, T350]
area: [art, gameplay]
scope: [art/models/dwarves/citadel/**, content/art/dwarves/citadel/**, unreal/scripts/**, unreal/NOTES.md, PROGRESS.md, tasks/T356-citadel-va08-unreal.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Build a Citadel in the game (unreal/scripts/play_match.sh, "build freely") and approve model/body v008, model/light v005 and model/assembled v002 or leave a note
---

## Goal

Owner (2026-12-25, on a picture of `model/body` v007): put the fire in the forge, the banners, correct the window in the
middle, then put the Citadel in Unreal in place of the old one, to test and validate.

## Acceptance checks

- [x] Fire in the forge, banners on both gate towers and the keep, window over the door open
- [x] Light model from it, under the limits of `content/art/building-standard.json`
- [x] In the game: finished, three versions by distance, construction by `Progress`, banners in the colour of the side
- [x] Old Citadel out of the game and kept outside git
- [ ] Owner has tested it

## Notes

- 13,600 / 6,799 / 2,448 triangles; site 46,130, only while it is built (31,210 before).
- The model used to stand 90 degrees off its footprint; `faced()` in the export corrects it.
- No independent review. Not measured: a large battle with many Citadels. Not looked at: `L_Westeros`.

## Validation results

In the primary checkout: `play_match.sh --check` all ok (30 m round a new Citadel); `Warlords.Game.Buildings` 17 of 17.
In the worktree, same files: `--hands` (built in a match), the film of the construction to the end, units walking round.
