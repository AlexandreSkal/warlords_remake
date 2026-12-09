---
title: Vision and design pillars
area: Design
order: 1
status: draft
---

## Summary

Warlords is a "role-playing strategy" hybrid: a base-building RTS where a persistent, customizable hero levels up, gains skills and items, and leads an army. Pillars are 3-5 short statements of the experience the game must deliver. They act as a filter: any feature that does not serve a pillar is cut or deferred. For an RTS+RPG hybrid the pillars must also say which side wins when the two genres conflict (for example, hero power vs. army size).

## Good practices

- Write pillars as player experiences, not adjectives or features ("My hero is the heart of my army", not "fun" or "has an inventory").
- Keep 3-5 pillars and rank them, so conflicts resolve by priority.
- Make every pillar testable in a prototype within weeks. Shelley's rule from Ensemble: designers are only guessing until they play.
- Aim for "easy to play, difficult to master": few early decisions that multiply over a match (Sid Meier's "inverted pyramid of decisions").
- State the scope in one sentence. Ensemble deliberately narrowed each Age game's theme instead of covering all of history.
- Decide early whether multiplayer or single-player shapes the systems. Blizzard designs the multiplayer core first because a solid competitive core can carry a campaign, while the reverse rarely works.
- Name the anti-pillars too (what Warlords is not: e.g. not a 200-unit APM race, not a full CRPG).

Candidate pillars to test:
1. **The hero is the general** - the hero's build changes how the army fights (auras, leadership, spells), not just adds a strong unit.
2. **Every resource is a decision** - four resources tied to map control and faction needs, not passive counters.
3. **Distinct races, readable counters** - asymmetric factions with legible damage/armor interactions.
4. **Progress that carries over** - campaign heroes persist between battles.

## Lessons from reference games

- **Warlords Battlecry**: its creator called the series "roleplaying strategy"; the hero-building system (professions, skills, magic spheres) was the core differentiator, and critics praised the mix. But it sold poorly in the US at launch and later entries were faulted for little innovation, so a hybrid needs a clear hook in marketing and in the first minutes of play.
- **Warcraft III**: began as a squad-based "role-playing strategy" game with small hero parties and quests, then pivoted to a conventional RTS with RPG elements. Upkeep kept armies small so heroes mattered. The pivot shows that hero-centric RTS ideas need an early decision on army scale.
- **Age of Empires**: built on a familiar theme for accessibility, prototyped as board games, and playtested weekly by the whole studio.
- **Age of Empires III**: the persistent home city behaved like an RPG character improving over a match, an example of borrowing RPG progression without a literal hero.

## Common risks

- Two half-games: an RPG too shallow for RPG fans and an RTS too slow for RTS fans.
- Hero snowball: a high-level hero decides matches alone, making armies irrelevant.
- Pillars drifting into feature lists; scope creep. The Age of Kings team lost focus with a long wish list (diplomacy, religion, off-map trade) and had to reset to the AoE baseline.
- Copying a reference game's feel without its reasons (e.g. upkeep came from hardware limits in Warcraft III).

## Open questions for Warlords

- Ranking: when hero power and army strategy conflict, which pillar wins?
- Target army size per player (15-30 units vs. 100+) - this sets hero impact, UI and engine needs.
- Is the hero a persistent character across a campaign and/or skirmishes, or created fresh each match?
- Can a player win without fielding their hero? What happens when the hero dies (respawn timer, XP loss, defeat)?
- Primary audience: single-player campaign players, competitive multiplayer, or co-op vs. AI? This decides balance priorities.
- Which one-sentence hook appears in the first 5 minutes of play?

## Sources

- [Interview: Bruce Shelley - The Mythology of Empires (Game Developer)](https://www.gamedeveloper.com/design/interview-bruce-shelley%2D%2D%2Dthe-mythology-of-empires)
- [GCDC: Age of Empires - The Retrospective (Game Developer)](https://www.gamedeveloper.com/game-platforms/gcdc-i-age-of-empires-i-the-retrospective)
- [GDC: The Blizzard Approach to Multiplayer Design (Game Developer)](https://www.gamedeveloper.com/game-platforms/gdc-the-blizzard-approach-to-multiplayer-design)
- [Postmortem: Age of Empires II: Age of Kings (Game Developer)](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [Warcraft III evolution guide (Warcraft Wiki)](https://warcraft.wiki.gg/wiki/Warcraft_III_evolution_guide)
- [Warlords Battlecry (Wikipedia)](https://en.wikipedia.org/wiki/Warlords_Battlecry)
- [Design Pillars: The Core of Your Game (Game Developer)](https://gamedeveloper.com/design/design-pillars-the-core-of-your-game)
