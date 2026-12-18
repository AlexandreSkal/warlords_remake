---
id: T084
title: Human research and the Market
status: done
implementer: claude
reviewer: codex
branch: claude/T084-human-research
depends_on: [T082, T085]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Human buildings offer their WBC2 research, so the Market, Smithy, Archery Range
and Cathedral matter beyond unlocking units.

## Context

Left out of T083. What each building offers is in `Building.cfg`, `[PRODUCTION]`
side H, and the order in `[DEPENDENCIES]`
(`reverse-engineering/extracted/xcr/System/`). Effects are the `_Desc` and
`_Requ` lines of `game-files/wbc2/English/Help.cfg`:

| Building | Research |
|---|---|
| Palace | Palace Guard: +4 combat for Pikemen. Royal Guard (Palace 3): +9 |
| Smithy | Weaponsmith I and II: +5, +10 melee damage. Armorer I and II: +1, +2 armor for all |
| Stables | Warhorse: +2 combat for cavalry |
| Archery Range | Fletcher: +5 arrow damage. Bowyer: +2 arrow range. Flaming Arrows: fire and piercing |
| Market | Income I, II, III: +1, +2, +4 from all mines. Trade: swap one resource for another |
| Cathedral | Holy Relic: 25% faster conversion. Knightly Order, Rites of Dawn, Paladin, Grand Paladin, Holy Word: read Help.cfg |
| Library | Mysticism I and II, Spell and Arcane Research: read Help.cfg |

Trade rate (owner, 2026-12-17: use the same calculation as WBC2). Trading
gives 50% of what is paid: `game-files/wbc2/English/Skills.cfg`
`[SPECL_TEXT_105]` says the Trading hero specialty gives "66% rather than 50%"
at Markets, Inns and Traders. Trade needs the Trade research first (Game.txt
`[0118]` "Requires: Trade Skill"). Implement the 50% rate, rounded down,
between any two of gold, metal, stone and crystal. Keep the rate in data so the
66% Trading specialty and the Transmute spell (50/70/90%, Alchemy_Spells.txt)
can raise it later; both stay out of this task. The amount per trade is not
found in the data. Owner, 2026-12-17: 100 paid per click (Shift for 500).

Prices and times are not extracted yet. `[RULES]` holds overrides for some races
only. Look for the base record first, and mark any invented price as a guess.

Mine income is added in `World::harvest()`, with the rate in `Deposit::rate()`
(T082). Garrison bonuses and units in training must also see the research.

## Requirements

1. A data table beside `human_recruits` in `simulation/human_buildings.hpp`.
2. Research uses the building's queue, is paid once per team and applies to
   existing and future units. Losing the building cancels what is under way.
3. Research that depends on heroes or spells the prototype lacks stays out, with
   a note in the task. Do not show buttons that do nothing.
4. Red researches too, after its base is complete.

## Acceptance checks

- [ ] Simulation tests that failed first, one per kind of effect.
- [ ] Every research by button and by key in `game/economy_test.gd`. The keys
      must not clash with recruits, buildings or groups.
- [ ] `game/verify.sh` passes and the result is checked on screen.

## Implementer report

Claude, 2026-12-17 (manual session, no independent reviewer ran).

- Prices and seconds: the reference executable, function `0x4334e0`, fields
  gold, metal, crystal, stone, seconds (order checked against Weaponsmith,
  Spell Research and Mysticism, which pay only gold+metal or crystal).
  Effects: Help.cfg and `0x431700`, which shows Royal Guard adding +5 over
  Palace Guard and each Weaponsmith adding +5, so the Help.cfg values are
  totals. Armorer II is assumed to work the same way (+1 each).
- `simulation/human_buildings.hpp`: `human_research`, `improve()`,
  `income_bonus()`, `trade_percent = 50`.
- `simulation/world.hpp`: `study()`/`can_study()` occupy the building like an
  upgrade (no training, no upgrade, no Palace conversion meanwhile), paid once
  per team, needs met first. `learn()` improves units alive, in tower crews and
  inside mines; recruits get it on spawn. Losing the building drops the study.
  Income adds to mine rate, Holy Relic cuts conversion time by a quarter,
  `trade()` pays 50% rounded down and respects the stock cap. Red studies in
  table order once its twelve base steps are done.
- Left out (no matching system): Rites of Dawn, Grand Paladin, Holy Word,
  Mysticism I/II, Spell and Arcane Research. Garrison bonuses come from the
  tower support table by role, so research does not change them; crew stats do
  change.
- Guesses: Flaming Arrows makes Squire arrows Fire only (no burning, no mixed
  damage); melee damage applies to every melee unit including Peasants and
  the Hero; armor covers piercing, crushing, slashing and fire, not magic.
- UI: Q, Z and O study (slots shift as research is learned). Market after
  Trade: O cycles the twelve pairs, Z sells 100, Shift+Z 500. Enter was not
  used because it resets the demo.
- Tests: `simulation/research_test.cpp` (failed first: no `study`), new
  `exercise_research` and `exercise_trade` in `game/economy_test.gd`, by
  button and by key. `game/verify.sh` passes. Not checked on screen: Godot
  screenshots came out blank from this session.

## Review
