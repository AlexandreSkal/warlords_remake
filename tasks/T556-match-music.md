---
id: T556
title: Music in the match, and the hero's own voice
status: review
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
- [x] The five pieces composed and measured; a recorded match has them in its sound.

## Report (2026-12-27, claude)

- Five pieces composed with ACE-Step on the CPU, seed 1 each (`art/pipeline/music/README.md`). Likeness of the notes used
  (key and harmony, not melody) to WBC2's piece: intro 0.97, ambient-1 0.94, ambient-2 0.99, ambient-3 0.99, ambient-4 0.97.
  Lengths 115, 215, 241, 301 and 323 s, 3 to 7 s shorter than theirs. Ambient 1 and 4 have less treble than theirs.
  Ambient 4 has about two seconds of near silence before its middle.
- `unreal/scripts/check_voices.sh --music <dir>`: a recorded match has our intro in the menu, then ours and WBC2's in the
  match, at 0.45 of the file as set; both lines of the hero stand above the music. Panel F10 seen in a picture.
- Tests: 185 `Warlords.Game`, 344 Hub unit, 228 Hub e2e, all passed. The music code was not written test-first.
- **Nobody has listened**: every check is a measurement. No independent critic.
- The hero's lines for spells and mana are imported but wait for his spells; WBC2 gives him no Ready line.
