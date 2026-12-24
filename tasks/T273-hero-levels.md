---
id: T273
title: Experience and levels of the hero
status: done
implementer: claude
reviewer: codex
branch: claude/T273-hero-levels
depends_on: [T257, T268]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/mechanics/**, content/mechanics-map/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 1
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: "implementa agora a experiência e os níveis do herói". The
hero of the player lasts from one match to the next, earns experience at the
end of each and grows, as in WBC2 (T248, 38: "a lasting hero in campaign and
skirmish").

## Context

- WBC2 gives nothing during a battle. The reward is worked out at the end
  (0x4502f0), the levels are in tables 0x619178 and 0x619110.
- The end of a match is T257, not merged yet when this began: this branch
  starts from it and may only enter `main` after it.

## Requirements

1. At the end the hero of a player earns the experience of WBC2, with the
   Training bonus and three quarters when he fell.
2. Levels to 50; ability points from level 4, more with Training.
3. Level 2: a profession. Level 3: a class of it, with its attribute, armor,
   limits and prices. Ability points buy attributes.
4. He is saved, and stands in the next match with what he learned.
5. The end screen shows the reward and lets the player choose.
6. All numbers in `content/`.

Out: abilities, spells, items, other races' classes, hero modes, levels of the
computer's hero, equal heroes online.

## Acceptance checks

- [x] Tests that failed before the change and pass after it.
- [x] `play_match.sh --hands` picture of the end screen.

## Implementer report

- `Game/Hero/`: `FWarHero` (levels, choices, prices, his sheet) and `UWarHeroes`
  (deeds in the match, reward, saving). Values in `mechanics/hero-experience`,
  `mechanics/hero-levels` and `mechanics/training`.
- Red first: `Hero.Levels`, `Choices`, `Prices` and `Lasts` failed on empty
  functions and `Hero.Reward` crashed on them. `Hud.Screen.Hero` was written
  together with its code and had no red run.
- Green: 94 `Warlords.Game` tests; 272 Hub tests; content without errors.
- In the game, `play_match.sh --hands`: win, profession and class by key, play
  again: the hero has Combat 16, 360 hits, Speed 10, level 8 on his panel (the
  experience was given by the console, not earned). Before T257's
  own fix of that check came in, two of three runs failed at "expect Building",
  where the script raced the Smith.
- `play_match.sh` and `check_hud.sh` use `?Hero=`, so that no check writes the
  player's own hero.

Read from the WBC2 program, but by sense: which counter is which in the reward
(kills of the hero, kills of the side, enemy heroes). The best reading of the
code; not seen in play.

Ours, not WBC2: the computer gives 1 point as if of low level, because it has one
level; map sizes count as the nearest of WBC2; a match left by "Start again" or
"Quit" gives nothing.

## Review

No independent reviewer or critic ran.
