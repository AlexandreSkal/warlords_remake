---
id: T556
title: Music in the match, and the hero's own voice
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T556-match-music
depends_on: [T282, T547]
area: [gameplay, hub, art]
scope: [content/music/**, content/mechanics/match-music.json, content/mechanics/unit-voice.json, content/art/dwarves/dwarf-hero/**, art/pipeline/music/**, unreal/**, hub/**, reverse-engineering/notes/sounds.md, content/knowledge/audio.md, AGENTS.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Listen at /game/music in the Hub, ours beside WBC2's, and say which pieces to compose again. Then play a match; F10 has the music (F3, F2).
---

## Goal

The owner (2026-12-27): WBC2 played a series of pieces in the background of a match; recreate all of them after those of
WBC2. Add the lines of the dwarf hero too.

## Requirements

1. All five pieces of WBC2 have one of ours: Intro (start menu, victory, defeat) and four for a match. Same mood, key,
   pace and length; melodies of our own.
2. They play when WBC2 plays them. Those of WBC2 can be chosen to compare, or none, by button and by key.
3. The hero says his own WBC2 lines (`ADHX`), not those of the Dwarf Lord.
4. The voices stay above the music.
5. The owner can listen to everything in the Hub.

## Acceptance checks

- [x] Tests: turns, moments, choice by button and key, music lower under a voice, the hero's own voice.
- [x] All `Warlords.Game` and Hub tests pass.
- [ ] The five pieces composed and measured; a recorded match has them in its sound.
