---
id: T153
title: Unit standard with Hub warnings
status: review
implementer: claude
reviewer: codex
branch: claude/T153-unit-standard
depends_on: [T150]
area: [hub, art, docs]
scope: [content/art/unit-standard.json, content/art/unreal-units.json, art/pipeline/**, hub/**, AGENTS.md, content/AGENTS.md, PROGRESS.md, tasks/T153-unit-standard.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at Unit standard in the Hub and say if the warnings and limits make sense
---

## Goal

Owner, 2026-12-23: the steps for light characters become a rule; if something
in the game does not follow them, the Hub warns, saying what is missing (for
example the low poly version or the Blender step).

## Requirements

1. Steps and limits in one content file, read by agents and the Hub.
2. What is in the game comes from Unreal, not from what somebody typed.
3. The Hub warns on Home and the art pages, and one page shows each unit, what
   it misses and the step to go back to.
4. A unit in the game that the Hub does not know is reported too.

## Implementer report

- `ue_unit_audit.py` reads each `*Unit` character blueprint in
  `/Game/Warlords`; it runs without a window.
- The warning is as fresh as the last audit: running it is part of the rule,
  nothing runs it automatically.
- Limits are proposals; T151 tests them with a light Dwarf.

## Review

No independent reviewer ran.
