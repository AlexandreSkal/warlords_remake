---
title: Balancing, data and telemetry
area: Content and production
order: 2
status: draft
sections: [/mechanics/combat, /mechanics/economy, /mechanics/progression]
---

## Summary

Warlords combines asymmetric races, heroes with build choices, items and spell schools. That is a large number of possible combinations. Balance needs three things: all tuning values kept in data rather than code, automatic logging of every match from the first playable build, and a process that combines statistics with playtesting and expert judgement. Raw win rates on their own are misleading.

## Good practices

- **Keep every number in data,** for example tables or JSON for units, spells, items and XP curves. Version-control those files so designers can tune without code changes and every patch can be compared with the last.
- **Log match telemetry from day one.** Record race, hero class, level timeline, skills picked, items, spells cast and their effects, army value over time, duration and result. Record the same in the campaign per mission, including retries and quits.
- **Use adjusted win rates, not raw ones.** Matchmaking pushes raw rates toward 50%, so control for skill rating. Slice results by skill bracket, map and game length.
- **Set tolerance bands.** As one example, matchups within about 55:45 count as balanced and beyond about 60:40 get investigated. Always weigh pick rate and sample size before acting.
- **Use the right balance goals.** Aim for many viable options with no dominant strategy, and fair asymmetric starts in which equal skill gives about equal odds. Heavy customization (hero builds, items) adds apparent choice faster than real choice. Constrain it.
- **Run automated balance simulations** (AI against AI, or unit fights in a headless build) on every data change to catch outliers before human testing.
- **Pair data with playtests.** Telemetry shows what players do, not why. Unit feel, pathing and acceleration don't show up in spreadsheets.
- **Change little and deliberately.** Avoid churn that changes the game's identity. Watch the community's metagame shift for a while before reacting.

## Lessons from reference games

- **StarCraft II (Blizzard):** uses adjusted win percentages from millions of games, and treats them as one input among many. Results differ sharply by region and league, so one global number hides problems.
- **StarCraft II (David Kim):** the team said it avoids changes unless necessary, and fears turning the game into a different game more than living with small imbalances.
- **Blizzard (Pardo, GDC):** whether players believe the game is fair matters as much as the numbers. Make every option feel strong. Details such as pathing and acceleration escape spreadsheet balance.
- **Northgard:** the team used a real-time data-logging tool while balancing, but said actual playtesting could not be replaced.
- **Age of Empires II DE community:** community win-rate models pull estimates toward 50% and are skewed by low pick rates and small high-Elo samples. Forum debate shows how balancing only on win rate misleads.
- **Warlords Battlecry II:** in retrospect, balance was not a priority and some races were clearly stronger. This is the main thing Warlords should improve on.

## Common risks

- Balancing on raw win rate or on pro-only samples that are too small.
- Hero, item and spell combinations growing faster than testing can cover.
- Balance made in code with magic numbers, so every tweak needs an engineer.
- Telemetry that is added late, without stable event names or versions, so data across patches can't be compared.
- Overreacting to a short-lived metagame trend.
- Campaign difficulty spikes going unnoticed because only multiplayer is measured.

## Open questions for Warlords

1. Which data format and tooling does the team use: spreadsheets exported to JSON, or an in-engine editor? Who owns the data?
2. What is the minimum telemetry event schema for the first playable build, and where is it stored (local files or a server)?
3. Is multiplayer balance a priority, or is it campaign-first? This decides whether items and carried-over heroes are allowed in multiplayer.
4. What tolerance band and minimum sample size trigger a balance change?
5. Will there be a headless AI-against-AI simulation harness, and which matchups are run on every commit?
6. How is campaign difficulty measured: retries per mission, quit points, time to win?
7. How will balance patches be versioned and announced so replays and telemetry stay comparable?

## Sources

- [StarCraft II: The Balancing Act – Blizzard News](https://news.blizzard.com/en-us/article/1136961/starcraft-ii-the-balancing-act)
- [Q&A with David Kim – Blizzard News](https://news.blizzard.com/en-us/article/4135187/q-a-with-david-kim)
- [Balancing Multiplayer Games, Part 1: Definitions – Sirlin](https://www.sirlin.net/articles/balancing-multiplayer-games-part-1-definitions)
- [Balancing Multiplayer Games, Part 3: Fairness – Sirlin](https://sirlin.net/articles/balancing-multiplayer-games-part-3-fairness)
- [GDC: The Blizzard Approach to Multiplayer Design – Game Developer](https://www.gamedeveloper.com/game-platforms/gdc-the-blizzard-approach-to-multiplayer-design)
- [Crafting the multiple victory states of the RTS Northgard – Game Developer](https://gamedeveloper.com/design/crafting-the-multiple-victory-states-of-the-rts-i-northgard-i-)
- [Telemetry-Supported Game Design – Game Developer](https://www.gamedeveloper.com/design/telemetry-supported-game-design)
- [Samples why win rate alone shouldn't determine balance – Age of Empires Forums](https://forums.ageofempires.com/t/samples-why-winrate-only-shouldnt-be-rely-on-determine-the-balance/110827)
- [Warlords Battlecry 2 retrospective – Gamepressure](https://www.gamepressure.com/newsroom/strategy-with-unique-dynamics-in-which-character-development-was/z97990)
