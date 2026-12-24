---
id: T277
title: Test battles on a map of their own, to judge balance
status: review
implementer: claude
reviewer: codex
branch: claude/T277-balance-arena
depends_on: [T272]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Arena/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, unreal/scripts/**, content/mechanics/test-battles.json]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: open the arena (unreal/scripts/play_arena.sh), watch the battles and say which results are wrong
---

## Goal

The owner (2026-12-24) wants tests in Unreal where units are placed and fight,
to test balance: a map with Ballistas, archers and Towers, to try how they do
against each other. He also decided that Siegecraft keeps its bonus of WBC2.

## Requirements

1. A map of its own, flat and open, apart from the match.
2. Battles are data (`content/mechanics/test-battles.json`): a new one needs no code.
3. The owner can watch a battle, lead one side himself, set it up again, and
   see range and sight of what he selects.
4. The same battles run many times without a window and give a table.

## Acceptance checks

- [x] `Warlords.Game.Arena`: battles are read, set up, fought and won.
- [x] `Combat.FullReach` failed before the fixes below and passes after them.
- [x] Panel clicked with true clicks, pictures looked at (`play_arena.sh --check`).
- [ ] The owner used it.

## Implementer report

`UWarArena` (rules), `AWarArenaMode` (panel, circles), `L_Arena`,
`scripts/play_arena.sh`, `scripts/measure_battles.sh`. How to use them:
"Test battles" in `unreal/NOTES.md`.

The first table showed two errors of the combat, now fixed:

1. The range of a Tower was counted from its centre, that of who shoots at it
   from its wall. So the Ballista (11) still outranged the Tower (12).
2. The bolt of a Ballista stopped short of a target at full range.

Twenty fights of each battle, both sides cost about the same (counting all
resources alike) but for the last. "Left" is the share of its cost the winner keeps.

| Battle | Wins | Left |
|---|---|---|
| Ballistas v Tower | Tower 100% | 96% |
| The same with Siegecraft | nobody in 120 s; the Tower at 55%, no Ballista hurt | |
| Catapults v Tower | Catapults 100% | 100% |
| Rams v Tower | Rams 100% | 92% |
| Crossbows v Tower | Tower 100% | 97% |
| Infantry v Tower | Tower 100% | 28% |
| Ballistas v Crossbows | Ballistas 100% | 47% |
| Infantry v Ballistas | Infantry 100% | 82% |
| Infantry v Crossbows | Infantry 95% | |
| Army v defended place | Army 100% | 33% |

The limit of the Siegecraft battle is 300 s since then.

Damage checked against WBC2 at the word of the owner, who found the Ballista weak
against the Tower: it is so in WBC2 (one eighth to buildings, 2 a hit; a Catapult
does 30). The tables of armor, hit chances and attack rate match the program,
and 141 of 144 unit sheets its records; the other three are two heroes, made from
their own rules, and the Dragon (range 4, 2 in the record). Found: the Scorpion
should do full damage to buildings; noted on its card.

No value was changed: these are for the owner to judge. A row takes 500 units a
side (tried once without a window: 5 minutes for 120 s of battle).

Limits: two sides, no heroes; nobody retreats or repairs. Both sides fight as
units do by themselves, so a player who leads his does better.

## Review

No independent critic has reviewed it.
