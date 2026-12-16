---
id: T081
title: Play WBC2 from a script to observe its rules
status: in-progress
implementer: claude      # session opened by the owner, 2026-12-15
reviewer: claude
branch: claude/T081-play-wbc2
depends_on: []
area: [infra, docs]
scope: [reverse-engineering/**, tasks/T081-play-wbc2.md, AGENTS.md]
validation: [unit, manual]
critics: [critic-data, critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

An agent can start WBC2, send mouse and keyboard input, take screenshots and
write down what the game does, without touching the owner's desktop, install
or saves.

## Requirements

1. Run the project copy in a headless gamescope with its own Wine prefix.
2. No prefix folder may link to the owner's home.
3. Input only ever goes to the private display.
4. Stop only the processes this tool started.
5. Record the observed rules in `reverse-engineering/notes/gameplay.md`,
   separating observation, manual and inference.

## Acceptance checks

- [ ] Unit tests for command parsing, prefix isolation and the display check.
- [ ] A skirmish is played from the script, with mines, conversion and workers observed.

## Implementer report

## Review
