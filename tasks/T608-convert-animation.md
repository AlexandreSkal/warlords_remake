---
id: T608
title: Units that convert raise their standard, and the art flow knows who converts
status: review
implementer: claude
reviewer: claude
branch: claude/T608-convert-animation
depends_on: [T588, T593]
area: [art, hub, gameplay, data]
scope: [content/balance/units/*.json, content/art/unit-standard.json, content/art/dwarves/dwarf-hero/**, content/mechanics-map/economy.json, art/models/dwarves/dwarf-hero/animation/**, art/pipeline/README.md, hub/server/**, hub/public/**, hub/test/**, reverse-engineering/notes/**, reverse-engineering/scripts/**, unreal/units/dwarf-hero.json, unreal/NOTES.md, unreal/scripts/ue/gpu_units.py, unreal/WarlordsSpike/Source/WarlordsSpike/**, tasks/T608-convert-animation.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at animation/convert v001 of the Dwarf Hero in the Hub and accept it or say what to change
---

## Goal

Owner, in chat (2026-12-28): the Dwarf Hero lacks the animation of converting. When he starts to convert he raises the
standard and waves it, as in WBC2. Every other hero made in the Hub must have this step in its animations, and so must the
champions, like the Dwarf Lord. Find every WBC2 unit that converts and flag it, so that it is known when its art starts.

## Context

- WBC2 has a sheet `c` for it (`ADHXc.RLE`), one direction, 31 frames; record 7 of `ADHX.ani` says the same.
- 27 units have that sheet, and the same 27 have a voice line `Conversion`: 12 heroes, 14 generals and the Phoenix.

## Acceptance checks

- [x] `animation/convert` of the Dwarf Hero in the Hub, in review, checked by `verify.py`
- [x] He plays it in the match while he converts, and stops when it ends or is broken off
- [x] Every WBC2 unit that converts has the rule `conversion` in the balance, tested against the WBC2 files
- [x] The animation step of a hero or of a unit with that rule asks for `animation/convert`; others do not
- [x] The prompt of a Flow button and `art-cli.js step` say that the unit converts, from the first step on

## Implementer report

- `animation/convert` v001 (VA01) of the Dwarf Hero, in review: a loop of 72 frames beside the WBC2 film in the Hub.
  `verify.py` passes on all six clips.
- In the match he turns to the camera (its default yaw), as the one direction of the WBC2 sheet, and waves until the
  order ends. Seen in a match without a window: select, Ctrl+C, he waves; a right click, he walks off. Turning to the
  player is the choice of the implementer: from the side the waving hardly showed.
- 27 WBC2 units convert, listed in `reverse-engineering/notes/sprites.md`: 12 heroes, 14 generals, the Phoenix. The 23
  with a balance sheet have the rule `conversion`; the four heroes without one (AAHX, AFHX, AMHX, AVHX) are known by code.
- The Hub asks for `animation/convert` in the animation step of all of them. So the Dwarf Lord went back to that step:
  his clip is not made. The Phoenix has the flag but does not convert in the Unreal game.
- Tests: Hub 369 pass; Hub e2e, the 48 of art, flow, hero bodies and balance pass, the rest not run; Unreal: `Warlords.Game` 218 pass.
  `test_seed_balance` has one failure, `test_conversion_times`, that `main` has too.

## Review

Self-review by Claude; no independent reviewer ran.
