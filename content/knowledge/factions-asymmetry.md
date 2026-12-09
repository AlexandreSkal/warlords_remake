---
title: Factions and asymmetry
area: Design
order: 3
status: draft
---

## Summary

Asymmetry is a spectrum from mirror factions (shared roster, small bonuses) to fully distinct races (own units, buildings, economy rules). More asymmetry means more identity and replay value but far more balance work: every starting option must be fair against every other. Warlords' reference point had many races, each with its own buildings, units, hero type and resource dependencies, which is expensive. The key decision is how many races ship and how deep each one differs.

## Good practices

- Choose the asymmetry level per layer: economy rules, roster, tech tree, hero options, magic access. Not every layer must differ.
- Fewer, deeper races beat many shallow ones. Ship 3-4 polished races first; add more once the balance pipeline works.
- Give each race a one-line identity tied to a mechanic (e.g. "trades resources", "summons instead of trains"), not only to visuals.
- Keep a shared grammar: every race fields answers to each damage/armor archetype, even if through different means. Unique units should still obey the counter system.
- Asymmetric units need not have one-to-one counterparts; "every unit has a counter" matters more than mirrored rosters.
- Balance goal (Sirlin): many viable options at expert level; equal-skill players win about equally regardless of starting choice. Track per-matchup win rates and keep a tier list with playtesters, emptying the top tier first.
- Use races to shape resource demand: different races prefer different resources, so maps play differently per matchup.
- Make faction silhouettes and colors readable; a unit should signal its role at a glance.

## Lessons from reference games

- **StarCraft**: Blizzard's first game with three truly asymmetric factions; it took heavy iteration. Pardo's rules: every side should feel unbeatable, every strong ability must be answerable, avoid superweapons that are only fun for the user.
- **Age of Empires series**: the team said StarCraft's strongly distinct races pushed them toward clearer civilization differentiation. Age of Kings kept a largely shared tech tree with per-civ bonuses and one or two unique units that still follow the same counters, a cheaper, lower-risk model.
- **Age of Empires (1997)**: a region (Asia) was added late for market reasons, with extra art/design cost - plan faction count early.
- **Warlords Battlecry II**: twelve playable races, each with its own buildings, hero type and resource dependencies, about 140 units. Rich, but a large balance and content surface for a small team.
- **Warlords IV** (same designer): Dark Elf units were weak alone and relied on allied races, an example of asymmetry through dependency.

## Common risks

- Content cost scales linearly with races (units, art, VO, AI behaviors, campaign).
- One dominant race or matchup; asymmetric fairness is harder to see in stats with few players.
- "Reskins": races that differ only in art and +10% bonuses.
- AI cost: each race needs its own build orders and tactics.
- Hero options multiplying asymmetry (race x profession x magic school) beyond what can be tested.

## Open questions for Warlords

- How many races at first playable and at launch (3, 4, 6)? Which pairs share a building set?
- Is the hero tied to race (race-specific classes) or free (any profession on any race)?
- Do races differ in economy rules (e.g. which of gold/metal/crystal/stone they depend on) or only in roster?
- Are magic schools race-locked, profession-locked, or open?
- Mirror buildings with race-specific upgrades, or fully separate tech trees per race?
- Are races allied in groups (lore and gameplay), and can mixed-race armies exist?

## Sources

- [Balancing multiplayer games, part 1: definitions (Sirlin)](https://www.sirlin.net/articles/balancing-multiplayer-games-part-1-definitions)
- [Balancing multiplayer games, part 3: fairness (Sirlin)](https://www.sirlin.net/articles/balancing-multiplayer-games-part-3-fairness)
- [GDC: The Blizzard Approach to Multiplayer Design (Game Developer)](https://www.gamedeveloper.com/game-platforms/gdc-the-blizzard-approach-to-multiplayer-design)
- [GCDC: Age of Empires - The Retrospective (Game Developer)](https://www.gamedeveloper.com/game-platforms/gcdc-i-age-of-empires-i-the-retrospective)
- [Postmortem: Ensemble's Age of Empires (Game Developer archives)](https://www.gamedeveloper.com/game-platforms/the-game-developer-archives-postmortem-ensemble-s-age-of-empires-)
- [Warlords Battlecry II (Wikipedia)](https://en.wikipedia.org/wiki/Warlords_Battlecry_II)
- [Warlords IV: Heroes of Etheria developer interview (Worthplaying)](https://worthplaying.com/article/2003/6/25/interviews/10851-warlords-iv-heroes-of-etheria-developer-interview/)
