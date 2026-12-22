---
id: T125
title: Correct Skeleton proportions, rig and animate three actions
status: done
implementer: codex
reviewer: codex
branch: codex/T125-skeleton-motion
depends_on: []
area: [art]
scope: [art/models/undead/**, AGENTS.md, PROGRESS.md]
validation: [manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Correct proportions against published skeletal measurements before rigging.

## Context

Continue the editable T124 Skeleton.

## Scope

Skeleton model, previews, checks and documentation.

## Requirements

Keep gear attached and make Walk, Attack and Death playable separately.

## Acceptance checks

- [x] Inspect revised anatomy first, then verify actions after reopening and inspect motion.

## Implementer report

Original leg lengths failed the proportions check. After correction, the missing rig failed the animation check. Blender 5.3.1 reopened the final file and passed verify.py for all actions. Inspected four stills and motion samples. All four MP4 files decoded cleanly. No engine changes.

## Review

Independent Codex visual review approved the corrected proportions and key poses.
