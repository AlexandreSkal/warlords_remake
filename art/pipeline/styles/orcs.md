# Orcs: race style guide (T665)

The look of the race (body, face, colours, rules, also those of the buildings) is in `content/art/orcs/style.json` and shows in the
Hub at `/races/orcs`. This file keeps what is only for making the art. Before any prompt or model:

1. `node hub/server/art-cli.js prompt orcs`: the base prompt, first in every prompt with a being in it, whole and unchanged.
2. `node hub/server/art-cli.js style orcs`: the style and the approved pictures to attach.
3. `node hub/server/art-cli.js step orcs <unit>`: the next step and its `REUSE` lines.

The owner approved the concepts of all 11 units and 10 buildings (T633, 2026-12-30). They are the design now: views, stages and models
follow them; do not draw new options. Every part of each one is listed in `art/concepts/orcs/<unit>/wbc2-details.md` or
`art/concepts/orcs/buildings/<building>/wbc2-details.md`. **When that list or this guide and an approved picture disagree, the approved
picture counts**, sheet and `character-front` before battle pictures. Do not put a lost detail back, and do not fail a model for it; the known
ones are under "Known faults".

## The sign

A black disc with a ring of ragged white rays, painted by hand on worn blue. Banners of the Hero and the Titan, shields of the Goblin
Tower and the Orchold. No other sign, no letters, no runes. Take it from the banner of the Hero (`concept/standard`), where it is clearest.
The shields on the drawings of the Orchold 2 to 5 show only an iron boss: paint the sign on them as on level 1.

## Kinds and bodies

The base prompt describes the Orc. His nose is flat, green and pressed into the face; the first proofs came out with the snout of a pig and
a broad grin, which the text now forbids. Attach the approved `character-front` of the Orc to every face. For the others, say after it what differs, with these words:

| Kind | Height | Differs from the Orc | Shared (`shared-parts.json`) |
|---|---|---|---|
| Orc | 1.85 m stooped | the base prompt itself | gives rig and clips to `green-large` |
| Wolfrider | the Orc on a wolf | a little leaner | part: the rider starts from the body of the Orc |
| Orc Hero | 1.95 m, straighter | less belly, a sharp look, a small pale ring in the nose, bare tusks, gold and blue plates | own mesh; bones and clips of the Orc |
| Rider of the Titan | see below | colossal and old, two tusks from below with small teeth between them, a short green chin | rider: own mesh; beast: `stone-lizard`, same mesh as the Basilisk |
| Goblin | 1.35 m | wiry, narrow shoulders, arms to the knees, large head, very long ears, yellower green; about 5 heads | gives the mesh of `green-small` |
| Goblin Shaman | 1.40 m, straighter | the Goblin, old and wrinkled, grey hairs | same mesh as the Goblin |
| Crew of the Gobshooter | the Goblin, seated | the Goblin | part: the Goblin himself |
| Kobold | 1.75 m bent | back higher than the head, arms to the shins, small bald head before the chest, small torn ears, bony knobs on the spine | gives the mesh of `green-hunched` |
| Troll | 2.9 m | a hill of a back, moss and ochre hide with stone lumps and bristles, dark leathery mouth, two straight white tusks, small ears | own mesh; bones and clips of the Kobold |
| Ogre | 2.6 m | slate blue-grey skin, barrel body, small round ears, black ropy hair, closed mouth **without tusks** | own mesh; bones and clips of the Orc |
| Giant | 3.8 m | deep moss green, long black hair, closed mouth **without tusks**, no long ears, gold plates and long horns; about 7 heads | own mesh; bones and clips of the Orc |

"Own mesh" means: never stretch the Orc or the Kobold into it, only the skeleton and the clips are shared.

Size of the Titan, proposed, for the owner to judge: 6 m from the ground to the skulls on the poles, as tall as the Titans of the Dwarves
and Humans in the game (capsule in `unreal/units/titan-*.json`). By the approved sheet the rider then sits 1.9 m high and would stand about
3.5 m: nearly twice an Orc.

Blue is on cap and shoulders of the Orc, on shoulder flaps and back patch of the goblins (their cap is brown), on cloth round the hips of
Kobold and Troll, on shoulders and breeches of the Ogre, on sash and wrists of the Giant, so that it is seen from above
and behind. Gold belongs only to Hero and Giant. Two units of this race are drawn elsewhere: the Harpy (`dwarves/aaha`) and the lizard of
the Titan (`minotaurs/basilisk`).

## Buildings: one base

Start every prompt of a building with this block, unchanged (T633, all approved buildings were drawn with it), not with the base prompt:

> BUILDERS: the Orcs, a crude horde on bad land, in a dark, realistic, grown-up fantasy real-time strategy game.
> MATERIALS: raw bark-stripped logs with pointed ends; low walls of dark red mud brick, uneven, bulging, smeared with clay; roofs of
> ochre-orange straw and hide in thick rough layers; thick pale hemp rope wound round every joint; long curved ivory-coloured horns and
> tusks of giant beasts; pitted dark iron; rough grey field stones. Real old use: rain streaks, soot, mud at the foot, frayed edges. No
> cut stone, no fine carpentry, no crackle over everything.
> TEAM COLOUR: worn greasy blue (#2F5FA8), only on the parts named below; nothing else is blue.

`art/concepts/orcs/buildings/write_prompts.py` writes it with the list of parts; `art/concepts/orcs/buildings/<building>/` has each prompt.
Attach the approved sheet of the building itself, and for materials only the sheet of the **Orc Tower** (brick, horns, rope) or the
**Hovel** (straw, logs, stones). No picture of another race.

### Pieces that come back

Same shape and same material on every building, so that ten chats make one base. What differs is only size and number.

| Piece | How it looks | On |
|---|---|---|
| Horn | ivory, one curve, thick at the root, dark cracks and dirt there, tip worn smooth; grows out of the thing, never stuck on straight | Battleyard, Beast Pit, Bone Walls, Orc Tower, Prison, Shaman's Hut, Totem, Orchold 2 to 5 |
| Beast skull | pale and long, of an ox-like beast with two horns of its own | Orchold 1, Goblin Tower |
| Humanlike skull | pale, weathered; huge with small embers in the eyes on the Totem, small in rows on the walls | Totem, Bone Walls |
| Straw roof | thick layers like a hat or bee hive, frayed edge; spiral ropes dark red on Battleyard and Hovel, thin and brown on the Shaman's Hut; on the turrets of the Orchold 5 none, only rings of straw. Here the approved sheet wins over the word "red" in `wbc2-details.md` | Battleyard, Hovel, Shaman's Hut, Orchold 5 |
| Hide roof | large stitched ochre-orange hides, sagging between the posts, soot at the ridge | Orchold |
| Mud brick wall | uneven dark red courses, bulging, wider at the foot, smeared with clay; round wherever it can be | Battleyard, Orc Tower, Prison, Shaman's Hut, Orchold 2 to 5 |
| Log | raw, thick, sharpened and pale at the tip, rope at each joint; ends stick out under roofs | all but Bone Walls; on Orc Tower and Shaman's Hut only the ends of beams |
| Window and door | small and square with iron or wooden bars; crooked raw planks, two bands of iron or bone | all houses |
| Blue band | brushed on by hand a hand above the ground, or round the middle of a post, edge uneven | Orc Tower, Bone Walls, Totem |
| Shield | round, planks and iron rim, the sign on blue | Orchold, Goblin Tower; on the Hovel one of pale hide with a blue cross of four points |

The first chat that models one of these pieces leaves it, with its material, in `art/models/orcs/buildings/kit/` and lists it in
`content/art/shared-parts.json`; the next ones take it from there. Look on `main` for it before making your own.

### Size

The sizes in `wbc2-details.md` are those **in the match**, beside an orc of 1.85 m. The match draws buildings at half the size of their
model (`cell-cm` in `content/mechanics/building-scale.json`, T530): **make the model twice as large** as that list says, 20 m wide for the
Orchold, and put an orc of 3.7 m beside it when you check doors and stairs. An orc must fit through the door.

| Building | In the match (wide x deep x high) | Model |
|---|---|---|
| Orchold, level 1 / 2 / 3 / 4 / 5 | 10 x 8 x 6 / 6.5 / 8 / 8.5 / 10 m | 20 x 16 x 12 / 13 / 16 / 17 / 20 m |
| Battleyard | 8 x 7 x 6 m | 16 x 14 x 12 m |
| Beast Pit | 7 x 6 x 4 m | 14 x 12 x 8 m |
| Prison | 7 x 7 x 7 m | 14 x 14 x 14 m |
| Shaman's Hut | 7 x 5 x 5.5 m | 14 x 10 x 11 m |
| Hovel | 5 x 4 x 4 m | 10 x 8 x 8 m |
| Goblin Tower | 4 x 4 x 7.5 m | 8 x 8 x 15 m |
| Orc Tower | 3.5 x 3.5 x 7.5 m | 7 x 7 x 15 m |
| Totem | 3 x 2.5 x 6 m | 6 x 5 x 12 m |
| Bone Walls, block / piece | 2 x 2 x 2.8 / 2 x 1 x 2.4 m | 4 x 4 x 5.6 / 4 x 2 x 4.8 m |

The Orchold of level 1 measures 18.5 x 17.4 m with its boulders: narrower than the plot of 20 on purpose, the brick house of level 2 takes the rest.

The footprint in cells comes from the balance file of the buildings; when it disagrees with this table, the footprint wins.

### Stages

Built by orcs, but an orderly site, as the owner wants for every race (README of the pipeline, "Buildings"): stage 1 is the ring of field
stones and earth with the first posts; stage 2 has the brick courses or logs half up, the bare rafters, scaffolding of raw poles tied
with rope and one crane of logs. Straw, hide, horns and skulls come last, in stage 3. Unfinished walls end in brick courses, not in mud.

## Known faults of the approved pictures

- `views/body`, `views/level-2`, `views/level-3` of the Orchold and `views/body` of the Shaman's Hut are partly mirrored: draw them again
  before the 3D; the sheet counts.
- The sheets of the Orchold 2 to 5 have no view from behind.
- The front drawing of the Orchold 2 to 5 shows terrace and wing flush; their corner views and WBC2 show the terrace standing out, with
  shields round its corner. The model follows those two (reviewer of T667).
- The Gobshooter has no right side of its own; the crank is missing there.
- The blue is turquoise on the Hovel, Goblin Tower and Battleyard and violet on the walls: use #2F5FA8 in the models.
- The Orc has a strip of cloth on both wrists in the T-pose; right is the sheet, only his right wrist.
- Details of WBC2 that the approved pictures do not have: the iron ring on a tusk of the Orc Hero (he has a ring in the nose), the four tusks and
  long dark chin of the rider of the Titan (he has two and a green chin). The approved pictures count until the owner says otherwise.
- Battle pictures are only for mood; the sheet decides every detail.

## Against the other races

| Beside | What keeps the Orcs apart |
|---|---|
| Barbarians | also logs and leather, but men with human faces and hair; the Orcs have red brick, straw, tusks, no beards |
| Minotaurs | horns grow on the Minotaurs; the Orcs wear and hang up those of others. No fur, no maze, no old bronze |
| Undead, Dark Elves, Daemons | bone there is death or cult; here it is a trophy, yellow, tied on with rope, beside straw and mud. No black iron spires, no glow but the embers of Totem and Titan and the fire holes and hearths |
| Dwarves | squared stone, runes and good iron; the Orcs have none of them |
