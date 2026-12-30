---
id: T614
title: The Axe Woman raises her standard while she converts
status: review
implementer: claude
reviewer: claude
branch: claude/T614-axe-woman-convert
depends_on: [T608, T612]
area: [art]
scope: [content/art/dwarves/dwarf-hero-axe-woman/**, art/models/dwarves/dwarf-hero-axe-woman/animation/**, tasks/T612-axe-woman-head.md, tasks/T614-axe-woman-convert.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/convert v001 (VA01) of the Axe Woman in the Hub and accept it or say what to change.
---

## Goal

Owner request in the chat (2026-12-28): the clip she plays while she converts a building, asked of every hero since T608.

## Acceptance checks

- [x] Loop that starts and ends as she stands; she lifts the standard, waves it to both sides and plants it again, as WBC2 sheet `c`.
- [x] Hand on the pole, nothing cut, feet still, FBX equal to the source: `animation/verify.py` passes on all six clips.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted the clip.

## Implementer report

The keys are those of the Dwarf Hero, with her axe held a little further out. The other five clips did not change. Not seen in Unreal.

## Review

Self-review by Claude, by eye and `verify.py`; no independent reviewer ran.
