---
id: T477
title: Temples and their creatures in the Unreal game
status: blocked
implementer: codex
reviewer: codex
branch: codex/T477-temples-unreal
depends_on: []
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/mechanics/**, content/mechanics-map/**, content/balance/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Say when to start it (backlog)
---

## Goal

Owner, 2026-12-26: what the Godot prototype had and Unreal does not becomes a
task. Neutral temples stand on the map; who converts one trains its creatures.

## Context

- Cards `neutral/temples`, `neutral/temple-creatures`, `neutral/temple-razing`:
  Celestial (Archon), Infernal (Daemon), Elemental (four Elementals), Dragon
  (Dragon). Any race may use one; each adds 2 to the army limit (WBC2 points,
  see `content/mechanics/army-limit.json`).
- A temple is never gone: at 0 hits it is a neutral ruin for 120 s, then
  stands again. The prototype took 240 s, the time of its mines.
- Prices differ between sources: the Daemon is 200 gold and 200 metal on the
  card, 550 and 550 in T094. Check `Building.cfg` and the unit data first.
- In Unreal conversion works for mines, and the Daemon has its model and fights
  (T389), but nothing trains it. No temple has art, nor have the other
  creatures. Only units inside `content/art/unit-standard.json` enter the game.
- Prototype: `simulation/temple_test.cpp`, `game/economy.gd`; T094.
- Read the prototype with `git show godot-final:<file>`; it is a reference, not
  code to copy (T144, T473).

## Requirements

1. First step: the Infernal Temple with the Daemon, the only creature with art.
   The other three follow as their creatures pass the art flow.
2. A temple starts neutral, placed by the map, and is converted like a mine;
   converting it from an enemy cancels its queue.
3. Its owner trains its creature by button and key, at the reference price.
4. At 0 hits it becomes a ruin and returns neutral after its time.
5. Fog of war remembers the last seen owner, as for mines.
6. The computer converts temples it knows and trains from them, or the report
   says it does not.

## Acceptance checks

- [ ] Tests: convert, train, enemy takes it, ruin and return, army limit.
- [ ] Training by click and by key in `Game/Hud/WarScreenTest.cpp`.
- [ ] Values come from `content/`; the cards of the mechanics map get their new
  `unreal` state in the same commit.
- [ ] `unreal/scripts/build_and_test.sh Warlords.Game` passes.

## Implementer report

## Review
