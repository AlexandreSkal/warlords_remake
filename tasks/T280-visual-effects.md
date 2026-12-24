---
id: T280
title: Blood and special effects, first set, with a section in the Hub
status: review
implementer: claude
reviewer: claude
branch: claude/T280-visual-effects
depends_on: []
area: [gameplay, hub, docs]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarMissiles.*, unreal/scripts/**, content/effects/**, content/knowledge/visual-effects.md, hub/**]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch the films at /game/effects and answer the five points under "To decide"
---

## Goal

The game has blood and special effects. The owner (2026-12-24) asked to study
Age of Empires IV, StarCraft II and War for Westeros first, then to open a
section for effects in the Hub and put some there, on a character.

## Requirements

1. Study of blood and effects in the three games, with sources.
2. A Hub section with our films beside what each game does, open to comments.
3. First effects in Unreal: blood on a hit, stain under the dead, fireball,
   thrown stone, dragon breath.

## Acceptance checks

- [x] Tests `Warlords.Game.Effects` failed on an empty class and pass now.
- [x] Hub tests `e2e/effects.spec.js` failed before the page and pass now.
- [x] Films watched frame by frame.
- [ ] The owner decides the open points.

## Implementer report

- Unreal: `Game/Effects/` (`UWarEffects`), materials by
  `unreal/scripts/ue/make_effects.py`, films by `unreal/scripts/film_effects.sh`.
  Console: `warlords.Effect blood|death|fireball|stone|breath`,
  `warlords.Blood 0|1|2`.
- Hub: `/game/effects`, data in `content/effects/library.json`, films in
  `~/Projects/warlords-media/effects/`.
- Study: `content/knowledge/visual-effects.md`.
- Not done: the cost in a large battle was not measured, because other editors
  were running. There is no dragon model, so its fire comes from a point in the
  air. The films of fireball, stone and breath are staged.
- Two research subagents were started against the profile and stopped; nothing
  of theirs was used.

## Review

Own review only; no independent critic has seen it.
