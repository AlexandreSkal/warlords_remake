---
id: T698
title: Edit a shorter gameplay story
status: done
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T698-gameplay-short
depends_on: []
area: [art]             # hub | simulation | gameplay | data | art | infra | docs
scope: [tasks/T698-gameplay-short.md]  # globs this task may edit; used for the overlap check
validation: [manual]      # unit | e2e | manual
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Capture a base battle and tell the owner’s story in a shorter gameplay edit.

## Result

Local edit in ~/Projects/warlords-media/shorts/02/Warlords-Gameplay.mp4.
The first 12 seconds follow a mounted force across Camelot into a Dark Elf base
in a private WBC2 skirmish. The last 12 show a staged L_Match test with 55
guest units and two bases. Portuguese captions paraphrase the owner’s account.
The original score from the first edit is the only audio.

## Validation

Inspected all eight shots, checked both streams at 24 seconds, and decoded
the full vertical 1080x1920 H.264/AAC export. Media stays outside git.
