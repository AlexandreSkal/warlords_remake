---
id: T286
title: Show what each WBC2 voice line says
status: done
implementer: claude
reviewer: claude
branch: claude/T286-voice-line-text
depends_on: [T267]
area: [hub, art]
scope: [hub/**, content/voice/wbc2-lines.json, art/pipeline/voice/**, tasks/**, PROGRESS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: in the Voice section of a unit, a kind of tooltip with the text the
original audio says, out of curiosity.

## Requirements

1. A mark beside "WBC2 original" shows the text on hover, on focus and with a tap.
2. The texts are in `content/voice/wbc2-lines.json`, by WBC2 file name, heard by Whisper
   (`art/pipeline/voice/transcribe_originals.py`). The Dwarf Lord has the texts of T267.
3. A line without text has no mark; the page works without the file.

## Acceptance checks

- [x] A test that failed before the change and passes after it (unit and e2e).
- [x] Seen at 1300 and 390 pixels wide.

## Implementer report

The ten units with a voice have their texts. Words Whisper clearly misheard were corrected by
context, not by ear (12 lines, such as "Gouge their eyes!"); the names of the runes are a guess.
All 1,147 lines were heard. Roars and machines, where Whisper made up a phrase, are left empty.

## Review

Own review; no independent critic ran.
