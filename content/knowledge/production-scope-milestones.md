---
title: "Production: scope and milestones"
area: Content and production
order: 3
status: draft
---

## Summary

RTS games with RPG elements are among the most scope-heavy genres: multiple races, heroes, spells, AI opponents, campaigns, multiplayer and an editor each look like a full project. Even Ensemble, with a full studio, slipped Age of Kings by a year after an overloaded wish list. A solo owner with AI agents can produce code fast, but design decisions, art, balance and playtesting do not scale the same way. The plan should be: prove the core loop in a grey-box prototype, then a **vertical slice** with one race, one hero and one map at near-final quality, then grow horizontally only through milestones with explicit cut lists.

## Good practices

- **Write the "one sentence" and the pillars** (e.g. "AoE-style economy + WC3-style heroes") and use them to reject features.
- **Milestones with exit criteria**, each playable:
  1. *Sim core:* headless deterministic sim, units move/fight/gather, tests green.
  2. *Grey-box loop:* one race, worker economy, 3 units, 1 hero with 2 spells, skirmish vs scripted AI, placeholder art.
  3. *Vertical slice:* the same at representative quality (art style, audio, UI, feel); answers "is it fun and can I produce this?"
  4. *Horizontal expansion:* second race, more heroes/spells, more maps.
  5. *Content/feature complete,* then polish/beta, then release.
- **Make it end early:** a winnable match (victory/defeat screen) exists from milestone 2.
- **Cut list per milestone:** campaign, multiplayer, editor, extra races are explicit "later" items, each with an entry condition.
- **Scope by track record:** size the project against games you have actually finished, not your skills.
- **Outside playtests early** (non-developers reveal whether the core works); release small builds.
- **Plan for patches**: an update pipeline and version/data hashing before release.
- **Agent workflow:** small vertical tasks with tests as acceptance criteria; keep one owner (you) for design decisions and data balance.

## Lessons from reference games

- **Age of Empires:** codebase grew from 100k to 220k lines; Asian civilisations added mid-project increased art/design load; public beta came too late to change gameplay; no patch plan made the 1.0a patch expensive. Frequent honest communication about slips with the publisher helped.
- **Age of Empires II: Age of Kings:** initial wish list (off-map trade, renewable resources, facings, diplomacy, religion) overloaded the design; the one-year plan became two. What worked: cutting features that did not fit, resetting units to an AoE baseline, and good internal tools (combat simulator, art tool).
- **DotA (Warcraft III mod):** a small team built a genre-defining game by scoping to one map and leaning on an existing engine and editor.
- **They Are Billions:** a small studio reached Early Access by focusing on one strong hook (huge hordes) rather than breadth.
- **Spelunky (Derek Yu):** finishing reliably is the key indie skill; avoid both endless projects and over-investing in tools; wrap up lukewarm projects quickly.

## Common risks

- Starting several races/heroes before one plays well.
- Multiplayer and editor creeping into v1.
- Engine evaluation turning into months of tech exploration.
- Art and audio production underestimated (code is now the cheap part).
- No external feedback until late, as in AoE's late beta.
- Burnout from an open-ended schedule.

## Open questions for Warlords

1. **What is the smallest shippable Warlords?** (e.g. 2 races, 4 heroes, skirmish vs AI, 6 maps, no campaign, no online multiplayer?)
2. **Vertical slice definition:** which race, hero, spells and map, and what quality bar for art and audio?
3. **Engine decision deadline:** time-box the evaluation (e.g. 2-4 weeks of spikes against criteria from the Simulation page).
4. **Art strategy:** commissioned, asset store, AI-assisted, or stylised low-poly made in Blender (the existing Warlords Blender/MCP setup)?
5. **Release path:** itch.io prototype, Steam Next Fest demo, Early Access, or full release?
6. **Milestone cadence and review:** fixed dates or feature-based gates, and how progress is tracked in the Hub.

## Sources

- [Postmortem: Ensemble's Age of Empires](https://www.gamedeveloper.com/game-platforms/the-game-developer-archives-postmortem-ensemble-s-age-of-empires-)
- [Postmortem: Ensemble Studios' Age of Empires II: Age of Kings](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [Spelunky designer: want to be an indie? Learn how to finish games reliably (Derek Yu)](https://gamedeveloper.com/design/-i-spelunky-i-designer-want-to-be-an-indie-then-learn-how-to-finish-games-reliably)
- [Finish your game (Rosstin Murphy)](https://gamedeveloper.com/business/finish-your-game)
- [Your first milestone: vertical slice (Unity Learn)](https://learn.unity.com/tutorial/your-first-milestone-vertical-slice)
- [Why we should stop saying "vertical slices" (Game Developer)](https://gamedeveloper.com/design/why-we-should-stop-saying-vertical-slices-)
- [The making of early access hit They Are Billions (GamesBeat)](https://gamesbeat.com/the-making-of-early-access-hit-they-are-billions/)
- [Postmortem: Defense of the Ancients (Game Developer)](https://gamedeveloper.com/design/postmortem-i-defense-of-the-ancients-i-)
