---
id: T582
title: Lightning of the Titan's attack and death in Unreal
status: review
implementer: claude
reviewer: claude
branch: claude/T582-titan-lightning
depends_on: [T571]
area: [art, gameplay]
scope: [unreal/scripts/**, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, content/effects/**, content/mechanics/missile-flight.json, content/mechanics/death-explosion.json, content/mechanics-map/combat.json, content/balance/units/titan-dwarf.json, content/art/dwarves/atdx/**, art/models/dwarves/atdx/animation/README.md, tasks/T582-titan-lightning.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 2
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the two films of `vfx/attack` v002 of the Titan (the beam, and the death) and approve it or say what to change
---

## Goal

Owner, in chat (2026-12-27): make the lightning of the attack and of the death. The orb and its burst stay as approved
(`animation/death` VA03). The pieces that fly off as if he broke up go away. Instead small balls of lightning fly out of him;
where one strikes the ground it bursts and opens a ring of lightning over the area, as the ring of sparks of WBC2.

Second round, owner in chat: the attack is no ball but a straight ray that reaches the target like a laser, with a very light
spread on the way; he never saw the balls of the death; and yes, the death does damage, by those balls.

## Context

- WBC2, `0x517b30`: a dying titan throws ten missiles to fixed places (table `0x61a300`, cells from him), in arcs, 5 cells a
  second. Card `combat/titans` of the mechanics map is decided "same": 150 damage less armor, whoever owns what is hit.
- The orb begins on frame 7 and bursts on frame 28 of `Burst` (24 fps); then the figure is hidden.

## Acceptance checks

- [x] The Titan throws lightning, with its own flight, hit, light and mark
- [x] The attack is one straight beam from the hammer to the target, as a laser, with only a light spread (owner, second round)
- [x] His own player sees the whole death with the fog of war on
- [x] He dies in the orb; no piece of him flies; no pool of blood
- [x] Ten balls leave him at the burst; each opens a ring on the ground and hurts what stands within it, on every side
- [x] Numbers in `content/`, tests failed first
- [x] Film and pictures in the Hub, in review
- [x] Imported and tested in the primary checkout

## Implementer report

- Rules: missile kinds `lightning` (same speed and damage as the magic he threw before) and `lightning-ball`; `BlastDamage` of a shot hurts everybody
  around the place where it lands. A unit bursts when its sheet has the rule `death-explosion` and `bursts` has a row for it.
- Looks: puffs Orb, Bolt and Glow, material `M_FxShock` for lightning on the ground. See "Effects" in `unreal/NOTES.md`.
- The owner asked for the look; the damage came with it because the card `combat/titans` is decided "same" as WBC2. `damage` 0 in
  `death-explosion.json` is not a switch: without damage the balls would act as common shots. To take the rule out, remove it from the sheet.
- A blast takes a circle of 4 cells, not the square of 8 x 8 of WBC2, so that the ring shows exactly who is hurt.
- The rings climb the walls of a building they pass (up to 1.9 m).
- No sound: the game has none for blows yet. The film of the clip in `animation/death` VA03 still shows the pieces.
- Not measured: the frame time with the rings of several titans at once.

- Second round. Attack: `Beam` in `WarEffects.cpp`, and the missile kind `lightning` flies at 200 cells a second, so it strikes at once. Reference:
  the lightning of WBC2, 5 strands from shooter to target ("Lightning" in `reverse-engineering/notes/combat.md`). The web pages of other games
  (Tesla Trooper of Red Alert 2) could not be read, so no picture of them was used.
- Death: the fog of war hid it. The sight of a Titan ends as he dies, and an effect in the fog is not drawn. What began in sight is now shown to its end.

## Validation results

`Combat.TitanDeath` failed first (0 blasts of 10, no damage), then passed. `Effects.Titan` and `Effects.Lightning` ask for things that did not
exist, so before the change they did not compile. Filmed three times in the game camera and tuned.
After the merge, in the primary checkout: 199 of 199 `Warlords.Game` and 344 of 344 Hub tests pass.

Second round: `Effects.TitanInFog` failed first (0 of 11 marks of the burst), then passed. Filmed in `L_Match` with fog: the beams of two Titans, and an enemy
one dying, twice. The player's own Titan dying in the fog is proved by the test, not on film. In the primary checkout after the merge: 211 of 211
`Warlords.Game` and 346 of 346 Hub tests pass.

## Review
