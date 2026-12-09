---
title: Audio and feedback
area: Player experience
order: 2
status: draft
---

## Summary

In an RTS, audio is an information channel first and atmosphere second. The player looks at one part of the map, so sound must report what happens elsewhere (base under attack, research done, hero down) and confirm every command instantly. Unit acknowledgements are heard dozens of times per match, so they define a race's personality and must not become irritating. Large battles create hundreds of simultaneous sound sources, so the mix needs priority, voice limits and ducking designed from the start. Music should follow game state (economy vs. battle) without fighting the gameplay cues.

## Good practices

- **Layered event taxonomy with priorities**: (1) critical alerts (base/hero under attack, defeat warnings), (2) player feedback (command acks, invalid action, not enough resources), (3) local combat (weapons, impacts, spells), (4) ambience and music. Higher tiers duck lower ones.
- **Alert rules**: cooldown per alert type and per map area, escalate only when it matters (do not shout "under attack" for one scout), always pair with a minimap ping and a "jump to last alert" key.
- **Command acknowledgements**: per unit type and race, separate sets for select / move / attack / ability; several variants each; no repeat of the same line twice in a row; one ack per command for a group, not one per unit. Optional repeated-click easter eggs add personality.
- **Voice and instance limits**: global and per-sound caps (e.g. max N sword clashes), kill finite sounds when inaudible, virtualise loops; aggregate large battles into crowd/battle beds instead of hundreds of individual hits.
- **Listener model**: place the listener on the camera focus point (ground under screen centre) with distance attenuation tuned to screen size, so off-screen fights are quiet but audible.
- **Distinct sonic signatures** per race, per damage type and per spell school, so players can identify threats without looking. Low-frequency for heavy units, sharp transients for incoming ranged fire.
- **Adaptive music** with at least calm/tension/battle states and per-race themes; transitions on bar boundaries; music volume drops under critical speech.
- **Middleware** (Wwise or FMOD) for priority, limits, RTPCs and mix snapshots; audio events triggered from the presentation layer, never from deterministic sim code paths that could differ.
- **Accessibility**: subtitles or text log for alerts, separate volume sliders for voice, alerts, music, effects.

## Lessons from reference games

- **Age of Empires (1 and 2)**: immediate audio/visual acknowledgement on click helped hide lockstep command latency; players adapted to a consistent delay.
- **Warcraft III**: memorable per-unit acknowledgement sets (yes, attack, what, ready, warcry) plus hidden lines on repeated clicks became a defining identity feature; players note the number of lines per unit is small (3-5), so variety must come from writing quality.
- **Company of Heroes**: the original shipped tens of thousands of speech files; squads tell the player what is happening to them (e.g. pinned by a machine gun), making speech gameplay information. Company of Heroes 3 states the goal of enhancing awareness first while keeping a cinematic mix, with distinct cues such as a sharp crack for incoming infantry fire.
- **Halo Wars 2**: around 30,000 chatter lines report units under fire and by what enemy type, friendly losses and hero arrivals.
- **Age of Empires IV**: the music system was designed and built in pre-production, with an adaptive, largely live-recorded score and per-civilisation instrumentation.

## Common risks

- Alert fatigue: too many or too severe alerts, which players mute.
- Ack lines that become annoying after the hundredth repetition.
- Mud in large battles: masked critical cues, CPU and voice starvation.
- Music cues that mislead (battle music when no real threat).
- Recording large VO sets before unit roster and names are stable.

## Open questions for Warlords

1. Is there an announcer/advisor voice, and is it per race or neutral?
2. Do heroes have rich personal VO (lines on level up, kills, spell casts) and how many lines per hero?
3. Which languages are voiced at launch, and do races speak invented languages (cheaper localisation) or the player's language?
4. Wwise, FMOD, or the engine's built-in audio?
5. Music: adaptive stems per race or a shared adaptive score?
6. Budget for VO: number of units x lines x languages.

## Sources

- [Bettner & Terrano, "1500 Archers on a 28.8" (Game Developer)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
- [Company of Heroes 3: How Relic brings WWII to life through audio (Cosmocover press release)](https://www.cosmocover.com/newsroom/company-of-heroes-3-how-relic-brings-wwii-to-life-through-audio/)
- [Interview with John Tenant, Company of Heroes audio (PC Games, German)](https://www.pcgames.de/Company-of-Heroes-Opposing-Fronts-Spiel-20322/Specials/Interview-mit-John-Tenant-602998/)
- [The Sound Architect: Halo Wars 2 audio interview](https://thesoundarchitect.co.uk/?p=17154)
- [Audiokinetic blog: The music of Age of Empires IV](https://blog.audiokinetic.com/en/the-music-of-age-of-empires-iv/)
- [Audiokinetic: How to get a hold on your voices, optimising for CPU](https://www.audiokinetic.com/en/how-to-get-a-hold-on-your-voices-optimizing-for-cpu-part-1)
- [UX Collective: "Disruptive audio: when sound works against the game design goals"](https://uxdesign.cc/disruptive-audio-when-sound-works-against-the-game-design-goals-e134a9b2a117)
- [Blizzard forums: unit voices in Warcraft III Reforged](https://us.forums.blizzard.com/en/warcraft3/t/unit-voices-in-reforged/7465)
- [PC Gamer: favourite things strategy units say when clicked](https://pcgamer.com/whats-your-favorite-thing-a-unit-in-a-strategy-game-says-when-you-click-on-them)
