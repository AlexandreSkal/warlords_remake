---
id: T535
title: The player customizes the UI in the pause menu, first the pictures of the units
status: todo
implementer: claude
reviewer: claude
branch: claude/T535-ui-customization
depends_on: [T533]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/ui/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The owner (2026-12-27) wants a UI section in the settings of the game, opened from the pause and start menus. For later: do not
start before the owner asks.

## Requirements

1. First option: pictures of the units from the 3D model (default) or the WBC2 originals. Our concepts are not an option.
2. Second option: with the golden border (default) or without it, only the picture, as in Age of Empires II.
3. The choice changes the open screen at once and stays for the next match.
4. One without the chosen picture shows the other, then the initials.

## Context

The WBC2 pictures are in `reverse-engineering/extracted/icons/`, which is not in git and must stay out of it. The game reads them
from there when they exist; without them the option says so.

## Acceptance checks

- [ ] Each option by click and by key, in the test of the screen
- [ ] The choice is there after the game opens again
