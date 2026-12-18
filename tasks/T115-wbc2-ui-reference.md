---
id: T115
title: WBC2 user interface reference in the Hub
status: todo
implementer: claude
reviewer: claude
branch: claude/T115-wbc2-ui-reference
depends_on: []
area: [hub, data]
scope: [hub/**, reverse-engineering/scripts/**, reverse-engineering/notes/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). Before redesigning the game UI, collect how WBC2 lays out its interface.

## Requirements

1. Screenshots of WBC2 screens (in-game HUD with hero, unit group, building
   selected, production dialog, spellbook, minimap, message log, menus) using
   the scripted sessions (`reverse-engineering/scripts/play_wbc2.py`) and the
   interface sprites already extracted.
2. A Hub page under Reference: WBC2 > UI with each screen, labelled regions
   (what sits where, size on a 1024x768 screen), and the hotkeys
   (`Hot_Keys.txt`).
3. Extracted images stay out of git; the Hub serves them from the extracted folder.

## Acceptance checks

- [ ] Test: the UI reference page lists the screens and regions.
- [ ] e2e: the page shows images when the extracted data exists and an empty
      state when it does not.

## Implementer report

## Review
