---
title: Economy and resources
area: Systems
order: 1
status: draft
sections: [/mechanics/economy]
---

## Summary

Economy is a core RTS pillar and a measure of player agency: how much the player can act. Warlords uses four resources (gold, metal, crystal, stone), with costs mixing gold and one secondary resource. Each resource must create a distinct decision (where to expand, what to defend, which units to favor), otherwise four counters are just noise. Pacing mechanisms decide how fast economies grow and how hard it is to come back.

## Good practices

- Give every resource a job: e.g. gold as universal currency, metal for heavy/armored units, crystal for magic and heroes' spells, stone for buildings and fortifications. Each unit/building should cost gold plus at most one secondary resource for readability.
- Tie income to map position (mines, nodes, territory) so economy and combat interact: raiding and defending mines is the economic game.
- Prefer few, meaningful worker decisions (how many, where, protected or not) over click-heavy harvesting.
- Offer optional economic investments with trade-offs (mine upgrades, markets, trade) rather than mandatory chores.
- Use speed bumps the player plans around (housing, tier costs) and soften snowballs: reduce sunk costs, add multiple points of interest, allow recovery.
- Provide a market or exchange with poor rates so a missing resource is a cost, not a dead end.
- Make all numbers data-driven (tables editable without programmers) from day one.
- Design maps and economy together: income per mine sets expansion spacing and match length.

## Lessons from reference games

- **Age of Empires**: varied food sources (hunt, berries, fish, farms) are widely cited as a model: early decisions, harassment targets, and a natural shift from finite to renewable income. Stats lived in 40+ data tables so designers tuned without code.
- **Warlords Battlecry II**: unit and building costs combine gold with metal, stone or crystal (e.g. heavy cavalry uses gold+metal, mages gold+crystal); a market upgrade boosts income from all mines.
- **Warcraft III**: upkeep reduces income as army size grows, keeping armies small and heroes central. It began as a hardware-performance fix; developers said they likely would not include it in a new design, and the community never loved it.
- **Company of Heroes**: no gathering; income comes from capture points that must connect to the base, so cutting supply lines is an economic attack. Its manpower upkeep reduces income gradually, which feels better than hard cutoffs.
- **Command & Conquer**: few economic speed bumps produce volatile early rushes; Tiberium fields regenerate and harm infantry, making the resource itself a battlefield feature.
- **Grey Goo / Act of Aggression**: heavily automated economies removed economic play as a path to victory and frustrated veterans.
- **Supreme Commander**: wreckage can be reclaimed as resources, turning losses into counterplay instead of permanent deficits.

## Common risks

- Four resources with one dominant bottleneck (usually gold), making the others trivial.
- Harvesting busywork competing with hero micro for attention.
- Snowballing: early mine control compounding into an unrecoverable lead.
- Resource caps or limits set so high they never bind.
- Economy so automated that it stops being a decision.

## Open questions for Warlords

- Workers mining at nodes, mines that produce passively once captured, or both? Can heroes capture mines faster?
- Is each secondary resource tied to a role (metal = armor, crystal = magic, stone = buildings) across all races, or do races depend on different ones?
- Is there a population cap, upkeep, or hero-based leadership limit on army size?
- Finite vs. renewable mines; do mines deplete to force expansion?
- Market/exchange: available to all, rates, and does it scale with upgrades?
- Do hero skills affect economy (e.g. merchant/mining skills) and is that a viable hero build?

## Sources

- [How do we improve resource harvesting in RTS games? (Game Developer)](https://gamedeveloper.com/design/how-do-we-improve-resource-harvesting-in-real-time-strategy-games-)
- [RTS economics and player agency (Game Developer)](https://gamedeveloper.com/game-platforms/rts-economics-and-player-agency)
- [The importance and challenge of speed bumps in RTS economies (Game Developer)](https://www.gamedeveloper.com/game-platforms/the-importance-and-challenge-of-speed-bumps-in-rts-economies)
- [The balance of power: progression and equilibrium in RTS games (Game Developer)](https://www.gamedeveloper.com/design/the-balance-of-power-progression-and-equilibrium-in-real-time-strategy-games)
- [What makes Warcraft III: Reforged different from the original (Game Informer)](https://gameinformer.com/interview/2020/01/28/what-makes-warcraft-iii-reforged-different-from-the-original)
- [Warlords Battlecry II: Humans (StrategyWiki)](https://strategywiki.org/wiki/Warlords_Battlecry_II/Humans)
- [Postmortem: Ensemble's Age of Empires (Game Developer archives)](https://www.gamedeveloper.com/game-platforms/the-game-developer-archives-postmortem-ensemble-s-age-of-empires-)
