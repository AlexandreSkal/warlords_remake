---
title: Buildings and tech tree
area: Systems
order: 2
status: draft
sections: [/mechanics/economy]
---

## Summary

Buildings and research are commitment and gating tools: they force players to choose a strategy, set when power arrives, and define faction identity. Warlords uses buildings with upgrade levels (a main building whose level gates other buildings and units) plus research. The best tech choices are dramatic and readable (they change how a unit plays); the weakest are hidden +1 stat upgrades that only punish forgetting to click.

## Good practices

- Use the main building's level as the tier gate (similar to ages): clear milestones, costly enough to be a real decision vs. more army.
- Keep the tree shallow and wide: 3-4 tiers, several branches per tier, each branch a distinct playstyle.
- Prefer mutually exclusive or limited picks (choose 2 of 4 upgrades) over "research everything eventually".
- Make upgrades visible: new model, effect, ability or behavior. Avoid many invisible percentage bumps.
- Let heroes and buildings interact: hero skills that cheapen or speed up buildings, buildings that train hero items or teach spells.
- Show the full tech tree in-game with requirements and costs.
- Drive everything from data tables (prerequisites, costs, times) so designers iterate without code.
- Building placement can matter (defensive towers, walls, proximity bonuses), but keep housing/supply chores light.
- Give defensive structures a role in early pacing, so rushes are answerable.

## Lessons from reference games

- **Age of Empires**: buildings unlock technologies, and Age advancement at the main building unlocks new units and techs, with costs rising each Age. It is clear and historic, but analysts argue much of the tree is unused in competitive play and the opening is slow.
- **Age of Kings**: added an in-game tech tree view and idle-worker/town-bell conveniences; the team reset units to the first game's baseline after the design lost focus.
- **StarCraft / Warcraft**: research sits in buildings and permanently modifies unit types; armor/weapon level upgrades are precise but considered dull as choices.
- **Dawn of War / Universe at War**: mutually exclusive marks or limited picks among tech paths (e.g. six of twelve upgrades) force trade-offs and define playstyle; Universe at War let players swap picks with lead time.
- **Grey Goo**: an upgrade converting a unit's single-target shot into a line attack is cited as a meaningful, visible choice.
- **Command & Conquer**: tech largely comes from placing buildings, with little separate research, which is simple and readable.
- **Warlords Battlecry II**: buildings require a main-building level (e.g. a market requiring the palace at level 2) and costs mix gold with stone or other resources.

## Common risks

- Long dead-tech lists (upgrades nobody buys) inflating UI and balance load.
- Tier-up timing that makes one rush or one tech timing dominant.
- Mandatory research chores that new players forget.
- Hero leveling and building tiers both gating power, making progression feel doubly slow.
- Building-upgrade levels duplicated per race multiplying content.

## Open questions for Warlords

- How many tiers, and is tier gated by the main building, by hero level, or both?
- Do individual buildings have their own levels (e.g. barracks level 3 trains elites), or only the main building?
- Mutually exclusive branches per race (e.g. choose a magic school building) or a full tree?
- Can heroes construct or upgrade buildings, and does a hero skill speed this?
- Are weapon/armor upgrades per damage type (piercing/crushing/slashing) or global?
- Which buildings are fortifications vs. production, and how strong is early static defense?

## Sources

- [Some thoughts about research and upgrades in RTS games (Game Developer)](https://www.gamedeveloper.com/design/some-thoughts-about-research-and-upgrades-in-rts-games)
- [Technology Trees: Freedom and Determinism in Historical Strategy Games (Game Studies)](https://gamestudies.org/1201/articles/tuur_ghys)
- [Postmortem: Age of Empires II: Age of Kings (Game Developer)](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [Postmortem: Ensemble's Age of Empires (Game Developer archives)](https://www.gamedeveloper.com/game-platforms/the-game-developer-archives-postmortem-ensemble-s-age-of-empires-)
- [The importance and challenge of speed bumps in RTS economies (Game Developer)](https://www.gamedeveloper.com/game-platforms/the-importance-and-challenge-of-speed-bumps-in-rts-economies)
- [Warlords Battlecry II: Humans (StrategyWiki)](https://strategywiki.org/wiki/Warlords_Battlecry_II/Humans)
- [Technology tree (Wikipedia)](https://en.wikipedia.org/wiki/Technology_tree)
