# Dwarves: race style guide (T135)

The look of the race (body, proportions, colours, rules) is in
`content/art/dwarves/style.json` and shows in the Hub at `/races/dwarves`
(T159). Before any prompt run `node hub/server/art-cli.js style dwarves`: it
prints the style and the approved pictures to attach. This file keeps what is
only for making the art: runes, body classes, units and the prompt.
The approved units set the style; WBC2 gives the design and its details (T233).

## Runes

Our own set, in `dwarves-runes.svg`: `stone`, `forge`, `hammer`, `gate`,
`deep`, `oath`. Straight thick strokes, readable at a few pixels. Use only
these: image models invent runes that read as letters, so attach the rune
as a reference image. Never use historical runes. The Runelord carries
`stone` (a peak over two courses of masonry).

## Faces

`face` and `sources` in `content/art/dwarves/style.json` (T601); how to use them: "Faces" in `art/pipeline/README.md`. The first Dwarf Hero
bodies and portraits failed for want of it. T-pose: from that of the Dwarf Hero, `art/concepts/dwarves/hero-looks/views/draw_hero.sh` (T700).

## Body classes

| Class | Units | Shared rig |
|---|---|---|
| Dwarf standard | infantry, crossbow, smith, runelord, lord | yes, the Dwarf Infantry body |
| Dwarf bare | runner | same rig, own body mesh |
| Dwarf heavy | berserker | same skeleton, wider mesh with armour skinned on |
| Titan | titan-dwarf | a group: throne and poles as a machine, king and four bearers on the shared skeleton (to be decided in the 3D steps) |
| Creature | griffon | own quadruped + wings rig |
| Machine | ballista, battering-ram, catapult | no T-pose; parts and wheels as separate objects |

## Units: what stays, what changes

| Unit | Keep from WBC2 | Warlords version |
|---|---|---|
| Dwarf Infantry | one-handed axe, large shield | bare head with long brown hair (no hat: owner, T197), worn leather coat, blue shoulder cloth, bearded axe, tall curved shield on the forearm |
| Dwarf Crossbow | wide hat, crossbow held low, quiver | wide soft blue felt hat, pale sheepskin coat, no metal armour, heavy crossbow, round quiver on the back |
| Dwarf Berserker | sealed spiked armour, blades on both arms, no visible face | sealed round helmet with three thick spikes, dark plates under a long blue tabard, one curved spiked blade on each forearm |
| Runelord | tall staff with a winged head, sash, bare-faced elder | staff topped by a floating rune-stone in a square brass frame, long braided grey beard, stone tablet on the chest |
| Dwarf Lord | long two-handed poleaxe, tall plumed helm, big pauldrons | gilded iron, stepped crown helm, cape piece in team colour |
| Dwarf Hero | bald, steel band round the face, great golden collar with wings, fan-shaped banner with hammer-axe and five stars, steel war hammer with a spike, three steel bands on each hip; no helmet, no cape | option A, the original with real materials; final concept (T567), pieces and views (T572) approved; the emblem is drawn in `art/concepts/dwarves/dwarf-hero/emblem.svg` |
| Dwarf Runner | bare arms, no armour, belt tool | stout messenger, wrapped fists, rolled sleeves, climbing rope |
| Dwarven Smith | apron, hammer, cap | leather apron with brass tools, sledgehammer, goggles on the brow |
| Titan (Dwarf) | dwarf king in a winged helmet with a square hammer, on a horned wooden throne under two banners, on two spiked poles carried by four bare-chested dwarves | option A, the original with real materials; final concept approved (T513), pieces and views wait for the owner (T518) |
| Griffon | eagle head with orange hook, mane in the team colour, cream wings with one dark line and a barred edge, lion body and paws, four coloured ankle bands | option A; final concept approved (T495), views wait for the owner (T499) |
| Ballista | four-wheeled wooden bolt thrower | iron-bound low carriage, stepped side plates |
| Battering Ram | horned beast head, bark log in two rope slings, ridge pole on three A frames, round half-and-half shields, row of spikes, six solid wheels; no roof, no crew | the original with real materials (option A, owner, T320): warm red-brown wood, blue-grey iron, goat-like head of worn copper-bronze, blue on the log band, the front half of the shields and the spike bands |
| Dragon | all red, long wedge head on a thin neck, two yellow lyre-shaped horns, four legs, bat wings with four finger bones each whose outer half is team colour; no rider, no gear | option A, final concept waits for the owner (T493) |
| Firebat | red and black bat, fat egg body with two black stripes and the team stripe on its back, horn-like ears, scalloped wings with a black arm and one finger bone; no legs seen, no gear | option A, the original as a real animal; final concept approved (T517), body, wing and views wait for the owner (T521) |
| Harpy | grown woman with a round straw blond mop, big two-tone wings (dark brown front, orange brown rear), short ragged garment in the team colour, black bird shanks, crimson claws on hands and feet; no weapon | option A, the original as a real being; final concept approved (T520), body, wing and views approved (T526), 3D models wait for the owner (T542) |
| Catapult | long arm over two fan-shaped towers, round-bellied counterweight with stones, yellow teardrop sling with an iron ball, half-moon plates, riveted plough ends, four drum wheels; no crew | three options wait for the owner (T484) |

## Prompt skeleton

> Full-body character design for a fantasy strategy game: [unit in one
> sentence]. [Silhouette kept from the reference]. [Clothes, materials,
> emblem from this guide]. Team colour: one worn medium blue (#2F5FA8) [region].
> Strict front view, facing the camera, standing straight and symmetrical,
> arms slightly away from the body, feet apart, whole figure and equipment
> inside the frame with margin. Orthographic look, camera at chest height.
> Realistic worn materials, natural proportions, not cartoonish.
> Flat even light, no cast shadows, no rim light. Plain pure white
> background, no floor, no text, no frame, one figure only.
> The first image is the original DESIGN: keep these parts, at these places:
> [numbered list from `wbc2-details.md`, each one keep, adapt or replace].
> The second image is an approved unit of the race and gives realism, body
> proportions, face and materials: match them closely, but do not copy its
> hat, coat, gear or pose.

This is for option B, C and the final concept. In option A (Fiel) every part
is "keep", and the second image gives only realism and light.
