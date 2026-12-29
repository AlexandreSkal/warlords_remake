---
id: T608
title: Units that convert raise their standard, and the art flow knows who converts
status: in-progress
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

- [ ] `animation/convert` of the Dwarf Hero in the Hub, in review, checked by `verify.py`
- [ ] He plays it in the match while he converts, and stops when it ends or is broken off
- [ ] Every WBC2 unit that converts has the rule `conversion` in the balance, tested against the WBC2 files
- [ ] The animation step of a hero or of a unit with that rule asks for `animation/convert`; others do not
- [ ] The prompt of a Flow button and `art-cli.js step` say that the unit converts, from the first step on

## Implementer report

## Review
