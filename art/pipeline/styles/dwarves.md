# Dwarves: race style guide (T135)

Read this before writing any prompt for a Dwarf unit. References: the WBC2
sheets from `build_reference_sheets.py` for silhouette and role; the Dwarf
Infantry (`art/concepts/dwarves/dwarf-infantry/`) for our look.
Status: approved by the owner (2026-12-22).

## Identity

**Mountain masons and smiths.** Everything a dwarf wears looks quarried,
forged or riveted. WBC2 gives each unit its role and outline; the clothes,
emblems and ornament are ours.

| Topic | Rule |
|---|---|
| Shape | Squares and wide trapezoids. Low centre of gravity, wide shoulders, short legs. |
| Proportions | About 5.2 heads tall, natural and not squat (owner, 2026-12-23). A little shorter than a human. |
| Beard | Always visible unless the helmet closes. Braided with metal rings; length shows rank. |
| Edges | Chamfered metal plates, large hex or pyramid rivets. No thin filigree. |
| Ornament | Angular runes and stepped geometric bands. No Celtic knots, no skulls. |
| Emblem | The **anvil**, flat and simple. Replaces the WBC2 axe and rune badges. |
| Realism | A grown-up war game, never cartoonish: worn, dirty clothes and used metal, like Dwarf Infantry `concept/character` v005. |

## Runes

Our own set, in `dwarves-runes.svg`: `stone`, `forge`, `hammer`, `gate`,
`deep`, `oath`. Straight thick strokes, readable at a few pixels. Use only
these: image models invent runes that read as letters, so attach the rune
as a reference image. Never use historical runes. The Runelord carries
`stone` (a peak over two courses of masonry).

## Palette

| Use | Colour |
|---|---|
| Main metal | dark iron `#4A4C50`, worn edges `#8C8F94` |
| Accent metal | aged brass `#A8823A` |
| Leather | brown `#5A3A26` |
| Cloth | charcoal `#2E3033`, undyed wool `#8B7D66` |
| Magic | ember orange `#FF7A1A`, only on casters and the titan |
| Beards | copper, brown, grey |

**Team colour** is painted flat blue `#1F5FBF` in concepts, on one large
cloth or painted region per unit that is visible from above and behind
(tabard, sash, shoulder cloth). Nothing else on the unit is blue.

## Body classes

| Class | Units | Shared rig |
|---|---|---|
| Dwarf standard | infantry, crossbow, smith, runelord, lord | yes, the Dwarf Infantry body |
| Dwarf bare | runner | same rig, own body mesh |
| Dwarf heavy | berserker | same skeleton, wider mesh with armour skinned on |
| Titan | titan-dwarf | own body and rig |
| Creature | griffon | own quadruped + wings rig |
| Machine | ballista, battering-ram | no T-pose; parts and wheels as separate objects |

## Units: what stays, what changes

| Unit | Keep from WBC2 | Warlords version |
|---|---|---|
| Dwarf Infantry | one-handed axe, large shield | dark sheepskin hat, worn leather coat, blue shoulder cloth, bearded axe, tall curved shield on the forearm |
| Dwarf Crossbow | wide hat, crossbow held low, quiver | wide riveted iron brim hat, heavy arbalest, box quiver on the hip |
| Dwarf Berserker | sealed spiked armour, blades on both arms, no visible face | walking furnace of forged plates, two broad forearm cleavers, one thick crest |
| Runelord | tall staff with a winged head, sash, bare-faced elder | staff topped by a floating rune-stone in a square brass frame, long braided grey beard, stone tablet on the chest |
| Dwarf Lord | long two-handed poleaxe, tall plumed helm, big pauldrons | gilded iron, stepped crown helm, cape piece in team colour |
| Dwarf Runner | bare arms, no armour, belt tool | stout messenger, wrapped fists, rolled sleeves, climbing rope |
| Dwarven Smith | apron, hammer, cap | leather apron with brass tools, sledgehammer, goggles on the brow |
| Titan (Dwarf) | winged helm, warhammer emblem, giant king | living stone king, molten seams, anvil-headed hammer |
| Griffon | pale plumage, eagle head, lion body | heavier mountain griffon, thick neck ruff, brass leg rings |
| Ballista | four-wheeled wooden bolt thrower | iron-bound low carriage, stepped side plates |
| Battering Ram | roofless log ram on wheels, beast head | ram with an anvil-shaped iron head under a plank roof |

## Prompt skeleton

> Full-body character design for a fantasy strategy game: [unit in one
> sentence]. [Silhouette kept from the reference]. [Clothes, materials,
> emblem from this guide]. Team colour: one flat blue [region].
> Strict front view, facing the camera, standing straight and symmetrical,
> arms slightly away from the body, feet apart, whole figure and equipment
> inside the frame with margin. Orthographic look, camera at chest height.
> Realistic worn materials, natural proportions, not cartoonish.
> Flat even light, no cast shadows, no rim light. Plain pure white
> background, no floor, no text, no frame, one figure only.
> The first image gives only the role and silhouette: do not copy its
> clothes. The second image gives the art style, face and materials: do
> not copy its pose.
