---
title: "AI: strategic and tactical"
area: AI and movement
order: 1
status: draft
---

## Summary

RTS AI is not one brain but a stack: a **strategic** layer (economy, build order, tech, when to attack), a **tactical** layer (where squads go, what to target, when to retreat), and **reactive unit control** (micro, spell casting, kiting). Research on StarCraft bots frames it exactly this way and shows that most weaknesses appear at the seams between layers. For Warlords the stack must also handle heroes and spells, which reward spatial reasoning (where is the enemy clustered, where is it safe). The AI must be deterministic because it runs inside a lockstep simulation, and it should be data-driven so designers can tune personalities per race without code changes.

## Good practices

- **Separate the layers explicitly.** Strategic planner -> army/squad managers -> unit behaviours. Each layer runs at its own tick rate (strategy every 1-2 s, tactics every ~0.5 s, units every sim tick) and talks through requests ("build 6 casters", "defend area X"), not direct calls.
- **Use the right tool per layer.** Strategy: scripted build orders plus rules or utility scoring for transitions. Tactics: utility AI (score each option with response curves, pick the best, add commitment/hysteresis so squads do not flip-flop). Units and heroes: small behaviour trees or state machines for readable, debuggable sequences.
- **Shared influence maps.** Compute once per side, read by everyone: threat, own strength, visibility, resource value. Use them for attack-target selection, safe retreat points, wall/chokepoint detection, and especially for **area spell targeting** (find enemy clusters) and keeping casters behind frontline units.
- **Expose AI as data.** Personalities and difficulty as tunable parameters (gatherer ratios, aggression, preferred army mix, timing of first attack) that designers and modders can edit, similar to the "strategic numbers" model.
- **Respect fog of war by default.** Make the AI read the same visibility data as the player; add cheats only as an explicit, labelled difficulty option.
- **Difficulty by handicaps that feel human**: reaction delay, APM cap, worse target selection, slower scouting response, rather than only resource bonuses.
- **Build AI debug views early**: overlay influence maps, show current plan per squad, log decisions with scores. Make AI-vs-AI headless matches runnable in batch for balance and regression tests.
- **Determinism**: AI uses only the synced RNG and sim-time; no wall-clock, no unordered container iteration, no floats that vary per platform if the sim is fixed-point.

## Lessons from reference games

- **Age of Empires II**: the original AI was scrapped and rebuilt as a script-based expert system; designers tuned it by letting scripts play against each other, and the team took pride that it did not cheat. The postmortem credits this rewrite with a much more responsive opponent.
- **Age of Empires II (modding)**: the AI runs on rule scripts plus hundreds of numeric "strategic numbers"; community docs show that many shipped parameters became dead or misleading over time. Lesson: keep the parameter set small, documented, and tested.
- **Age of Empires II DE / IV**: players report that top difficulty historically relied on resource or map-vision cheats, and that non-cheating top AIs still fall short for skilled players. Plan from day one how hard difficulty is achieved.
- **Age of Empires IV**: the team presented ML experiments for its AI at GDC 2022, a sign that even large teams treat learned AI as experimental, not as a replacement for authored behaviour.
- **StarCraft (Brood War) bot research**: the strongest bots split strategy, tactics and micro, and still lose to experts mainly through poor adaptation and scouting interpretation, not through weak micro.

## Common risks

- Single monolithic AI that is impossible to debug or tune per race.
- Squads oscillating between attack and retreat (missing hysteresis).
- AI that ignores heroes and spells because they were added after the AI architecture was fixed.
- Desyncs caused by AI code using non-deterministic data.
- Difficulty that scales only through cheating, which players detect and resent.
- AI CPU spikes during large battles; budget per tick and time-slice planners.

## Open questions for Warlords

1. Which difficulty levels allow cheating (vision, resources), and must the top level be non-cheating?
2. Does each race get its own AI personality set, and how many personalities per race at launch?
3. Should AI scripts be moddable (exposed scripting language/data files) or internal only?
4. How much should the AI use heroes (levelling, items, spell priorities) vs. treat them as strong units?
5. Is a campaign AI (scripted, scenario-driven) a separate system from the skirmish AI?
6. Is ML-assisted tuning (self-play to find balance issues) in scope, or only authored AI?

## Sources

- [Postmortem: Ensemble Studio's Age of Empires II: Age of Kings (Game Developer)](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [AI Scripting Encyclopedia: Strategic Numbers index (airef)](https://airef.github.io/strategic-numbers/sn-index.html)
- [Dave Mark, "Modular Tactical Influence Maps", Game AI Pro 2 ch. 30](https://www.gameaipro.com/GameAIPro2/GameAIPro2_Chapter30_Modular_Tactical_Influence_Maps.pdf)
- [Champandard & Dunstan, "The Behavior Tree Starter Kit", Game AI Pro ch. 6](https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter06_The_Behavior_Tree_Starter_Kit.pdf)
- [Mark & Dill, "Improving AI Decision Modeling Through Utility Theory", GDC 2010](https://gdcvault.com/play/1012841/Improving-AI-Decision-Modeling-Through)
- [Ontañón et al., "A Survey of RTS Game AI Research and Competition in StarCraft" (PDF)](https://www.cs.mun.ca/~dchurchill/publications/pdf/starcraft_survey.pdf)
- [GDC 2022 AI Summit: Age of Empires IV machine learning trials and tribulations](https://gdcvault.com/play/1027936/AI-Summit-Age-of-Empires)
- [Critch & Churchill, influence maps + heuristic search for RTS sneak attacks (PDF)](https://www.cs.mun.ca/~dchurchill/publications/pdf/cog2021sneak.pdf)
- [Forum: AI difficulty levels discussion (Age of Empires forums)](https://forums.ageofempires.com/t/ai-difficulty-levels/107341)
