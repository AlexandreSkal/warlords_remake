---
id: T267
title: Unit voices, first audio of the game
status: review
implementer: claude
reviewer: claude
branch: claude/T267-dwarf-lord-voice
depends_on: []
area: [docs, art, hub]
scope: [content/voice/**, content/knowledge/audio.md, content/art/dwarves/dwarf-lord/**, art/pipeline/voice/**, reverse-engineering/notes/sounds.md, hub/**, tasks/**, PROGRESS.md, AGENTS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Listen to and approve the voices of the ten units in the Hub Flow
---

## Goal

Owner, 2026-12-24: start the audio of the game with the Dwarves. Study how WBC2,
War for Westeros, Age of Empires and StarCraft answer when units are selected and
ordered, and as a test recreate the WBC2 voice of the Dwarf Lord: same lines, close tone.

## Requirements

1. Findings and proposed rules in `content/knowledge/audio.md`.
2. The eleven WBC2 lines of the Dwarf Lord in a voice of our own, near the WBC2 tone.
3. The owner can hear them in the Hub, beside the original.

Out of scope: sounds in Unreal, buildings, other units.

## Acceptance checks

- [x] Hub test for voice files failed before the change and passes after it.
- [x] Every chosen take says the right words, checked by Whisper.
- [ ] The owner likes the voice.

## Review

- Owner, 2026-12-24: refused all eleven. The voice was different in each line; he wants a
  dwarf who clears his throat, hoarse and rough, in the spirit of Gimli in the films.
  Two or three lines in one voice first, to approve before the rest.
- The voice is described in words only; no recording of an actor is used.
- Owner, 2026-12-24: refused A, B and C: too human, without the expression of the original. He
  asked to start from the original recordings and change the tone a little, as near as possible.
- Owner, 2026-12-24: chose Voice D for every unit with lines, as a step of the flow in the Hub
  (last or in parallel), and ten runs at the same time instead of three.
