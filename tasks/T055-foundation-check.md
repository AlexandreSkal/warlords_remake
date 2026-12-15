---
id: T055
title: Verify the Phase 1 demo from a clean checkout
status: done
implementer: codex
reviewer: codex
branch: codex/T055-foundation-check
depends_on: [T050, T051, T052, T053, T054]
area: [infra, docs]
scope: [game/**, bridge/**, simulation/**, AGENTS.md]
validation: [manual]
critics: [critic-architecture, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Make the foundation reproducible before starting gameplay.

## Context

Godot 4 prototype, Phase 1. See content/knowledge/simulation-architecture.md.
Player controls, combat and networking are deferred.

## Scope

game/**, bridge/**, simulation/**, AGENTS.md

## Requirements

1. Provide one documented Linux verification command covering native tests, extension build, import and headless scenario checks. Document a separate graphical check and how to replace the frontend. Record versions and results on pc-gamer.
2. Follow home-repo-tdd for behavior changes. Record commands and results for independent review.

## Acceptance checks

- [x] Run in a fresh worktree without the Hub or extracted assets. Verify the expected snapshot and clean git status.
- [x] A missing extension fails the check clearly. Restore it and verify desktop launch, camera framing and reset.

## Implementer report

game/verify_test.sh failed first on missing verify.sh and then a missing default build. Passed in a clean worktree without extracted files or Hub access. Removing the library gave a clear exit 1. Restored it and reran checks. Verified desktop launch, 1080p framing and scripted reset. Clean git status. Godot 4.5.1, GCC 16, JsonCpp 1.9.8, SCons 4.9.1, Radeon RX 9060 XT.

## Review

Independent Codex architecture and UI review approved. Clean checkout checks passed.
