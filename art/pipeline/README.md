# Unit art pipeline: concept → Tripo → Blender → Unreal

Standard for every Warlords unit (T128, 2026-12-22). Research sources are at
the end; items marked *(uncertain)* have no primary source and must be
confirmed by our own pilots (see `pilot-dwarf-infantry.md`).

## 0. Art flow: the ten art steps (rule)

Owner, 2026-12-23: every unit follows these steps, in order. The steps, what
each one needs and the limits live in `content/art/unit-standard.json` (shown
in the Hub at `/production/unit-standard`); where this file says something
else, the standard wins.

| # | Step (id) | What to do | Needs before it can be marked |
|---|---|---|---|
| 1 | Three options (`options`) | Faithful, our style and modern versions of the WBC2 unit ("The three options" below), realistic, each with front, front and back at 38 degrees, and a battle scene | three `concept/option-*`, or one the owner approved (T241) |
| 2 | Concept (`concept`) | The owner picks one; refine it; strict front, empty hands, plus its in-game picture | `concept/character` approved by the owner |
| 3 | Body and gear apart (`gear`) | T-pose body without gear; each weapon, shield and headgear alone, a shield also from behind | `concept/body` |
| 4 | Views (`views`) | Front, left, back and right of the body and of the pieces that need them | `views/body` |
| 5 | High detail model (`tripo`) | Body and gear in Tripo: only the source of the detail, never in the game | `model/body` |
| 6 | Light model (`light`) | A low poly version of the same shape | `model/light` |
| 7 | Bake, join and rig (`blender`) | Bake the detail into the texture; one mesh with one material per gear tier; shared skeleton without fingers; walk clips in place | `rig/body` and `model/assembled` |
| 8 | Animation (`animation`) | Idle, two ways to move, attack and death, reused when the skeleton is the same; for heroes and others that convert buildings also that | `animation/idle`, `walk`, `attack`, `death`, for who converts also `convert` |
| 9 | Far versions (`unreal`) | Import; at least three versions by distance; reuse skeleton and clips | the unit in the Unreal audit, without a warning about this step |
| 10 | Check in the game (`audit`) | Audit without warnings; the owner sees it in the game camera | a clean audit and `model/assembled` approved by the owner |

Mark a step when it is really finished, looking at the result and not only at
the files: `node hub/server/art-cli.js step <race> <unit> <id>`. Without an id
it lists the steps and what the next one is missing. `undo` after the id takes
back that step and the ones after it.

- The Hub marks steps by itself when the owner approves (T371): going on in the Flow
  marks the stages before, and a card marks a step once all it needs is approved.
- The Hub refuses a step out of order or with something missing.
- In a "Do everything" run (T650) the agent `art-reviewer` approves in the place of the owner, with `approve ... --by reviewer --reason`;
  see "Do everything" in `agents/profiles/claude-manual.md`.
- From step 3 on, only versions newer than the approved concept count. When a
  new concept is approved, steps 3 to 10 go back to redo. If an older version
  still fits the new concept, link it to it (`art-cli.js link`) and mark again.
- Size: natural proportions between races. A dwarf is a little shorter than a
  human, a skeleton is as tall as a human, an orc a little taller.
- Step 7: name the armature object `Armature`. With any other name Unreal adds
  it as an extra bone above `root`, the root lock holds the wrong bone, and
  the unit walks ahead and jumps back (T146).
- Step 8, speed (rule, owner, 2026-12-23): look up `stats.speed` in
  `content/balance/units/<unit>.json` first. `content/mechanics/move-speed.json` turns
  it into the speed of the match, with cells of 2 m (T324): Speed 4 walks 333 cm/s.
  `tools/pace.py` reads it for the scripts (`pace.of_unit`, `pace.fitting`).
  Every unit has at least two clips that move it (walk and run), because
  bonuses and slopes change its speed in the game, and one of them must play
  at 0.75 to 1.5 times its own speed at the balance speed. When none fits,
  tell the owner and make a clip near that speed. The numbers are `movement`
  in the standard; "Check animations" on `/production/unit-standard` checks
  every unit in the game against the present balance (T189).
- Step 8, who converts (owner, 2026-12-28, T608): every hero and every unit with the rule `conversion` in
  `content/balance/units/` needs `animation/convert`, a loop that starts and ends as it stands. `art-cli.js step` says
  "CONVERTS BUILDINGS" from the first step on, and so do the Hub and its prompts. The rule is
  `converting` in the standard; "The converting sheets" in `reverse-engineering/notes/sprites.md` says what each one does. First
  made for the Dwarf Hero: `Convert` in `art/models/dwarves/dwarf-hero/animation/make_clips.py`.
- Step 9: write `unreal/units/<unit>.json` and follow "Light units" in
  `unreal/NOTES.md` (T177).
- Step 10: run `unreal/scripts/headless.sh art/pipeline/tools/ue_unit_audit.py`
  in the project that has the unit, then commit
  `content/art/unreal-units.json` with the unit. Add the unit to `art` in the
  standard, or the Hub reports it as unknown.

The Hub warns on Home, on the art pages and on `/production/unit-standard`
about each unit in the game that is out of the standard and says which step to
go back to. Do not raise a limit to silence a warning; that is the owner's
decision. Heroes may keep loose gear and more detail; their limits come with
the first hero.

### Shared parts (T645)

Owner, 2026-12-29: what characters have in common is made once. A horse is one bare horse; each civilization adds its
coat, saddle and armour to it. `content/art/shared-parts.json` lists every such part of the whole game, units and buildings
(Hub: `/production/shared-parts`), with three ways of sharing: the same mesh, one named part, or only bones and clips.

- `node hub/server/art-cli.js step <race> <unit>` prints a line `REUSE` for each group the unit is in, with the base, its
  state and what is the unit's own. The art page and the prompts of the Hub say the same. Read it before a concept, a
  Tripo run or a rig.
- `node hub/server/art-cli.js parts sword blade` finds every model made so far with one of these words, loose gear too, with its
  picture and file; without words it lists all (T653). Look there before a weapon, shield, mount or wheel goes to Tripo. In a
  "Do everything" run the `art-reviewer` checks this before anything is paid.
- Concept and views: draw the shared part bare, and its saddle, armour or cloth as pieces of their own, on the approved
  base as reference. Never fuse them into the base.
- Tripo: when the base exists, send only the new pieces. A coat, a mane or a size is a texture or a scale in Blender.
- Blender: start from the light mesh of the base, add the pieces, join and bake, so the unit is still one mesh with one
  material. Use the skeleton and the clips of the group before writing new ones (horses: `art/models/humans/kit/horse.py`,
  `ride.py`, `ride_clips.py`).
- A unit that several civilizations have (`races` in its balance file) has one art; never start a second one.
- When you find something else that two units share, or a base that does not fit, change the file in the same task. The
  test `hub/test/shared-parts.test.js` wants every unit of the balance in a group, in "same unit" or in "own model".
- An `open` text in a group is a decision of the owner: ask before the next model of that group.

**Every hero has a standard** (owner, 2026-12-27): the pole with the banner of its race, in all three options, then in the slots
`concept/standard`, `views/standard` and `model/standard`, apart from the body. Example: Dwarf Hero,
`art/concepts/dwarves/dwarf-hero/views/build_parts.py`.

### The three options (T233)

Owner, 2026-12-24: the options used to be three different ideas, and details of
the original, such as shoulder pads, got lost. Now all three are the same
original, for units and buildings, always in the same slots:

| Slot | Role | What it is |
|---|---|---|
| `option-a` | **Fiel** | As close to WBC2 as possible: every detail, shape, colour and weapon. The original wins over the race style. Only realism and the team blue are ours |
| `option-b` | **Nosso estilo** | The agent's best replica for Warlords: same design and identifying details, with the body, materials and palette of the race |
| `option-c` | **Moderna** | The agent's proposal: faithful but modern. Role, outline, type of weapon and identifying details stay; the rest may be new |

1. Before any prompt, look at the original enlarged and list every visible part
   in `art/concepts/<race>/<unit>/wbc2-details.md`; mark the 3 to 6 that
   identify it. The pictures are small: what is not clear is marked as a guess.
2. Each prompt repeats the list and says keep, adapt or replace for each part.
   Save the prompts beside the list. Never write that WBC2 gives only the role.
3. Check each picture against the list. A lost detail is a `soft_fail`.
4. Titles start with the role: `Fiel: Corrente e Lã`.

The orders the Hub sends are `optionRoles` in `hub/server/art-flow.js`.

### Screens (T538)

A screen of the game (the match HUD, a menu) is art of kind `screen` in `content/art/ui/<screen>/`, listed in the
Hub at `/game/ui`. Its four steps are in `content/art/screen-standard.json`: options, design, built in Unreal, check in
the game. The design is `concept/character`; what the match shows is `model/assembled`, with names that start with `in-match`.
Each version has one picture for each state, `hero.jpg` (nothing open) first, with the same names in every option.
Another option can be added at any time (next free letter), and the design can start again from any option.
How to draw one: `art/concepts/ui/hud/README.md`.

### Panel backgrounds (T551)

Every civilization has its own pictures behind the panels of the match (owner, 2026-12-27; later the player may choose).
They are art of kind `screen` in `content/art/<race>/hud-panels/`, with the four steps of a screen, listed in the Hub at
`/game/ui`, "Panel backgrounds", where the first three options are started. Places, sizes and words come from the match
HUD (`ui/match-hud`) and never change here. The motif comes from the civilization's own buildings and beliefs: for the
Dwarves, a sun of worn gold in a stone gate. The picture is always darker than the words on it.
How to draw them, and how to put them in the game: "Panel backgrounds" in `art/concepts/ui/hud/README.md`.

### Buildings (T173)

Buildings have their own eight steps in `content/art/building-standard.json`:
options, concept, four sides, construction stages, high detail model, light
models, construction animation, check in the game. No T-pose and no rig.
Size and camera come from plain blocks before any picture is generated
(`art/concepts/dwarves/citadel/scale/`): `blockout.py` for the size,
`construction.py` for the four sides, the stages and a draft film.
Every option gets a name, given with `--title`.

The art stays in metres of 2 m a cell, but the match draws buildings and mines half as large
(`cell-cm` in `content/mechanics/building-scale.json`, T530; 0.625 before). So a dwarf of 1.40 m stands beside them as
if he were 2.80 m in the art: make doors, steps and the dwarves of a new scale guide for that size.

The Hub starts and follows them like a unit (T229): the page of a building, or
Flow, has the button for the three concepts. Each stage of the Flow follows the
Dwarf Citadel, the first building that went through all of them:

| Flow stage | Steps | Look at |
|---|---|---|
| Options, Concept | `options`, `concept` | `art/concepts/dwarves/citadel/`: `scale/blockout.py`, `option-prompt.txt`, `concept-prompt.txt` |
| Views | `views`, `construction` | the same folder: `scale/construction.py`, `views-prompt.txt`, `stage-1-prompt.txt`, `stage-1-views-prompt.txt` and those of stage 2 |
| 3D, Animation | `tripo`, `light`, `animation` | `art/models/dwarves/citadel/README.md` and its scripts |
| Unreal | `game` | "Buildings" in `unreal/NOTES.md` |

The Citadel gives the method, not the look: shape and materials come from the
WBC2 building and the style of its race. Copy the scripts to the folder of the
new building and change them there. Draw level 1 only; give the size of the
building in metres, compared with the units of its race.

Levels (T372): Keeps, Eyrie, Summoning Tower, Lightning Spire and mines have more than one;
`levels` in the standard lists them and their steps. They stay in the art of the building, in slots
that start with the level: `concept/level-2`, `views/level-2`, `model/level-2`, `model/level-2-light`.
Only level 1 is built. The others are upgrades: the level below, raised on the same plot, with
`animation/level-2-upgrade` from one finished level to the next. A mine never changes level: each
one has its own `level-2-stage-1`, `level-2-stage-2` and `animation/level-2-construction`.
`art-cli.js step <race> <building> --level 2` says what a level still needs; its steps are not marked.
`concept/levels` of the Citadel is the sheet that compares its five levels.

**Building styles** (owner, T369): a base can exist in more than one style. The Dwarves have
`wbc2`, Original (WBC2), ochre clay like the Tower and the Armory, and `granite-iron`, Granite and
Iron, the first Citadel. Each building in each style is art of its own; all the buildings of a
style must look like one base, so attach only references of that style. The list is
`buildingStyles` in `content/art/<race>/style.json`.

Temples and mines (T231) are in the race `common`: neutral, without the style
of a race, with one clear spot for the colour of the owner. A mine is never
built, only converted, and a razed one comes back by itself: its stage 1 is the
ruin, stage 2 half restored, and `animation/construction` is that return,
without builders or crane. The four mines are one family.
The Shrine and the Mausoleum (T234), where heroes receive quests, are never built
either and have no owner, so no team colour; their stages are the same: ruin,
half restored, finished. So for the Pyramid (T253), which gives no quest in WBC2.
The Clay, Stone and Iron Guardian (T237, in Common) are statues that shoot, summoned
by magic: pedestal, half formed, finished. WBC2's data calls them golems; the golems
of the Dark Dwarves are units, not these. The Spider Eggs (in Dark Elves) are laid by
the Queen Spider: just laid, half grown, finished.
The Wall of Ice (T238), the Wall of Thorns, the Black Portal and the Circle of Power
(T240), in Common, are summoned by magic for some minutes: they grow or are drawn out
of the ground, and the animation runs backwards when the magic ends.

Owner's rules for buildings (2026-12-23): the wall detail of the chosen option
stays in the concept, the views and every stage; never smooth it away.
Unfinished walls end in their own material (brick courses, not mud). A
construction stage is a realistic, orderly site: scaffolding, always one
medieval crane, stock in rows, and every worker busy with a job.

Left and right: in unit views `left` is the subject's own left (its front points
to the left of the picture), as Tripo expects. The Citadel's `left.png` is the
side at the left of the front view, the opposite: swap the two when sending
them to Tripo. Draw new buildings the way units do.

## 1. Stages and versions

Each unit moves through fixed **stages**. Every stage holds numbered,
immutable **versions** (`v001`, `v002`, ...). One version per slot is
**approved**; approving moves a pointer, it never copies or deletes files.
A request for a new version records a note and the version it starts from.

**Version codes** (owner, 2026-12-24): people read an id that says where a
version comes from: `V`, the letter of the option, a number. `VA01` is the first
version of option A, `VB01` of option B. The final concept goes on with the
count of its option (`VA02`), so a code is unique among the concepts. Every
other item (body, hammer, views, model, clips) counts for itself and keeps the
letter: the first body of option A is `VA01`, and a body made later from option
B is `VB01`. The Hub writes the code once, from `--from` and `--based-on`, and it
never changes: always give `--from`. Folders and references stay `vNNN`.
`node hub/server/art-cli.js codes <race> <unit>` lists both. Use the codes when
talking to the owner. A version that comes from no option has no code.

| Stage | Slots | Files |
|---|---|---|
| concept | `character` (full design with gear, approved first), `body` (T-pose, no gear), one slot per gear piece (`helmet`, `shield`, `weapon`, ...) | PNG |
| views | `body-front`, `body-left`, `body-back`, `body-right` | PNG |
| model | `body`, each gear piece | GLB preview, FBX/blend outside git |
| rig | `body` | FBX outside git, GLB preview |
| animation | `walk`, `attack`, `death`, `idle`, ... (several candidate takes per version round) | MP4 preview, FBX clip outside git |
| vfx (T531) | `concept` (moments of the effect, `in-game.png`), `attack` (the effect in Unreal, up close) | PNG; `effect.mp4`, `effect.png` |

The effects go beside the ten steps, at any time, and mark none. An effect in Unreal always comes with a new
`model/assembled`: the pictures and the film of the unit made again with it. Who uses an effect: `units` in
`content/effects/library.json`.

Statuses: `wip`, `review`, `approved`, `retake`, `superseded`.

Every generated image or clip records its prompt, provider and model, the
version it was derived from, and a review verdict: `pass`, `soft_fail` or
`hard_fail` with the reason (front view, framing, pose, identity, cut lines).
A `hard_fail` is never approved. Retries stay within the agreed budget;
repeated failure goes to the owner.

## 2. The concept package per unit

Folder `art/concepts/<race>/<unit-id>/vNNN/`.

| File | Content |
|---|---|
| `character-front.png` | The approved design: full unit with all gear, strict front. Everything below is derived from it. |
| `body-tpose-front.png` | Base body only, **no helmet, weapon, shield or cape**, generated **with `character-front.png` attached as reference** so face, colours and materials match. |
| `body-tpose-{left,back,right}.png` | Same pose, scale and light (drawn, or generated by Tripo multiview and reviewed). |
| `gear-<piece>.png` | One gear piece alone, extracted from `character-front.png` (attached as reference), strict front, nothing else in frame. |
| `callouts.png` *(optional)* | Materials, team-colour regions, scale next to a reference unit. |

### From a WBC2 unit to our concept (T135)

**Reference first** (owner, 2026-12-28, T602). The page `/races/<race>/reference` of the Hub (`content/art/<race>/reference.json`) has the pictures
of WBC2 and of other fantasy games, who the people are, and the **base prompt**. Nothing is drawn for a race before the owner approves that prompt:

1. `art/pipeline/tools/seed_race_references.py <race>` adds what WBC2 has. Add other games with a mythical, Tolkien-like world
   (owner, 2026-12-28, T603): Middle-earth, Heroes of Might and Magic V, Master of Magic, Baldur's Gate. **Not Age of Empires**: its barbarians are
   peoples of real history. The screenshots on the Steam page of a game are official and easy to get (`store.steampowered.com/api/appdetails?appids=<id>`);
   crop to the figure, put it into `~/Projects/warlords-media/references/<race>/` with the page in `url`, else only a page in `links`. Say in `take` what
   to use, and what not. These pictures are for eyes: only the WBC2 sheet is attached to an image prompt.
2. Write `background` and `prompt`: body, face, hair, clothes, the place of the team colour, feeling, and what it must not look like.
3. Proofs: `art/concepts/common/race-proofs/draw.sh <race> <man|woman|elder|body> <sheet.png> <folder>`, then `add.py <race> <folder>`.
   Four people from the text alone. If they are not one people, or could be another race, change the text and draw again.
4. The owner approves or edits it on the page. A change of the prompt takes the approval away.
5. Every prompt of a concept, body or portrait starts with the output of `node hub/server/art-cli.js prompt <race>`, whole and unchanged; it stops when
   the prompt is not approved. After it come the unit, the pose and the picture. What a unit must break is said there, with the reason.

**Faces: every race looks like its own people** (owner, 2026-12-28, T601). The Dwarf heroes came out as short humans because the
style of the race said nothing about the build of a face. Before the first concept or portrait of a race, `content/art/<race>/style.json` needs:

- `face`: head, brow and eyes, nose, cheeks and jaw, ears, skin, hair, women, and a "Test" that tells the race from a human with clothes and
  hair covered. Say what differs from a human, not the mood. For a race of humans: what tells it from the other human races.
- `sources`: where it comes from. WBC2 is always the first, then films, animation, games and miniatures, read about and named with the page;
  their pictures are looked at for the build of a face, never copied.

`art-cli.js style <race>` prints both, and a warning when the face guide is missing. Then: attach a sheet of the WBC2 portraits of the race to
every prompt with a face; count the heads (height divided by the head) in the T-pose and compare with `body`; look at the head large and alone,
beside a human one. A body picture gives clothes and pose, but an image model pulls every face back to a human: say it in the prompt again.
Example: `art/concepts/dwarves/hero-looks/dwarf-faces/`.

The WBC2 portraits of each race, sorted by eye, are on its reference page.

Order: reference and base prompt → race style guide → `character` → owner approval → body, gear, views.
Generate nothing below `character` before the owner approves it.

The owner reviews everything in the Hub on port 5173 (owner, 2026-12-22).
Merge new concepts into `main` as **review** right away and go on with the
next batch; do not wait for the approval and do not use a preview server on
another port (the firewall only opens 5173). Never approve for the owner.

1. Build the reference sheets (`build_reference_sheets.py`, see
   `reverse-engineering/README.md`). Look at `<race>/<id>.png`: the portrait
   gives clothes and gear, the 8 game frames give silhouette and
   proportions, green marks the team-colour region (some units use blue).
2. Run `node hub/server/art-cli.js style <race>` (T159): the look of the race
   from `content/art/<race>/style.json`, also on the race page of the Hub, and
   the approved units to attach. Approved units set the style, WBC2 the
   design (T233). A race without one gets it from its first approved unit.
   Then write or read the guide in `art/pipeline/styles/<race>.md`:
   identity, palette, body classes and, per unit, what stays and what
   changes. Role, silhouette and identifying details stay; how much of the rest
   changes depends on the option ("The three options" in section 0).
3. Generate `character-front` with **two references**: the WBC2 portrait
   (`<id>-portrait.png`, the design to follow) and an approved unit of
   the race (style, proportions, materials). Say in the prompt what each
   image is for and what not to copy from it.
4. Review against the image rules below and the style guide, record prompt,
   provider, verdict and origin (`--from`) with `art-cli.js`, and leave it in review.
   **First show three options** (owner, 2026-12-23): Fiel, Nosso estilo
   and Moderna (section 0, T233), each with two separate pictures:
   `sheet.png`, with the front at eye level and the front and back from the
   game camera (38 degrees), and `in-game.png`, the unit imagined in a battle
   seen from that camera. Never merge them in one file. The owner
   picks or refines one; only then make the full-detail `character-front`,
   and 3D after that is approved. These sheets are for choosing, never an
   input for Tripo.
5. Work in batches of 3–4 units of one race, different from each other
   first; adjust the guide from the owner's answer before the next batch.

Riders and mounts, machines, ships and creatures do not use the T-pose
body: riders and mounts are separate concepts, machines are split in
moving parts, creatures use a neutral standing pose with limbs apart.
Tripo closes the open inside of a machine, which four sides cannot show: when the views
come from a Blender solid, that solid is the high detail model (T311, `art/models/dwarves/ballista/light/`).
A building made with `art/concepts/common/solid.py` gets its light model and stages from the same script (T347, `art/models/common/`).
One painted on its points, like the mines of `character.py`, uses `art/models/common/light_set.py` (T357, `crystal-mine/`).
A living shape on a machine, like the beast head of the Battering Ram, is drawn from its sides
and put on the rendered machine to see that it fits (T337, `art/concepts/dwarves/asba/`).
Without Tripo, such a shape can be modelled on its drawings: the side view as relief, the front view for the widths (T404, `art/models/dwarves/asba/light/make_head.py`).
A whole creature the same way: body, legs and wings of the Dragon (T505, `art/models/dwarves/aadr/light/`).
A whole animal too, from its four sides and a view from above, coloured by the drawings (T504, `art/models/dwarves/aari/light/`).
A bird is edge-on in the four sides: send body and wing apart, the wing with its upper side as the front (T345, `art/models/dwarves/aaeg/light/`).

### Image rules (all inputs)

1. Square, **2048 × 2048 PNG** (never below 1024; no JPEG artefacts).
2. **Plain white background**, no floor, no gradient, no text, no labels,
   no frame. Background colour bleeds into textures.
3. Subject fills **70–90 %** of the frame with a margin on every side;
   anything touching the edge comes back clipped.
4. **Flat, even light**: no cast shadows, rim light or strong highlights.
   Shadows are read as geometry.
5. **Orthographic look**, camera at chest height, no strong perspective.
6. One subject per image. Never a multi-view sheet in one image: split it.
7. **Thin parts drawn thicker** than real (blades, fingers, straps, bones).
   Anything a few pixels wide may not reconstruct.

### Images with Antigravity (T236)

`agy` (Antigravity CLI, the owner's Google account) draws with Nano Banana when
Codex is at its image limit. Each candidate in its own scratch folder:

`agy --add-dir "$D" --mode accept-edits --print-timeout 4m -p "$(cat prompt.txt)" </dev/null`

- At most 3 reference images, named in the prompt by absolute path.
- Tell it to run no terminal command: headless mode refuses them. Never pass
  `--dangerously-skip-permissions`. It answers with the path of the picture,
  under `~/.gemini/antigravity-cli/brain/`; copy it from there.
- It gives 1344 x 756 JPEG, below the 2048 of the rules: for choosing a design,
  not for Tripo without upscaling.
- The owner's plan gives very few pictures: after two, the image model answered
  429 for a week (until 2026-12-31), with 68 % of the general quota left.
  `agy usage` shows only the general quota, not the one of pictures.
- Plain blocks from the game camera as the first reference hold layout and scale
  very well (`art/concepts/dwarves/citadel/fortress/`).

Without any generator, one good drawing can still be put right: `art/concepts/dwarves/aaha/build_front.py` lays wings of another span from
the feathers of the drawing, and `resize_battle.py` changes the size of units in a battle picture (T520).

### Body pose

- **T-pose** (arms horizontal, palms down) when rigging is the priority;
  A-pose (arms ~45°) gives better cloth but needs more rig cleanup.
  Warlords uses **T-pose** for every unit body.
- Clear gap between arms and torso and between the legs; feet shoulder
  width apart; fingers together but outlined, thumb separated.
- Nothing in the hands. Weapons in hands fuse into the body and break the
  rig.

### Gear

- Each piece is its own image and its own Tripo model. In Blender it is
  attached to a bone (weapon → right hand, shield → left forearm, helmet →
  head); in Unreal it becomes a static mesh on a socket. Tiers swap gear
  on the same body.
- **Strict front for every piece**, as it sits on the front-facing unit;
  image models drift to 3/4 hero shots on accessories, so check and retry.
  Side and back views only when needed (see shields).
- Helmets: front view, no head inside.
- Shields: face flat to the camera **plus a back view** (`gear-shield-back.png`)
  and use multi-view; from one image Tripo mirrors the front onto the back
  (pilot). Same for cloaks and anything with an inside.
- Weapons: flat side view, straight, whole object visible. The image generator
  often refuses the other sides of a weapon: render them in Blender from a plain
  solid with the outline and materials of the front (T198,
  `art/models/dwarves/dwarf-crossbow/crossbow_views.py`).

### RTS readability

- Silhouette first: the unit is a few dozen pixels tall in game.
  Exaggerate hands, weapons, helmet and shoulders; no subtle detail.
- Paint the **team-colour region** (tabard, shield face, plume) as one flat
  colour so it can become a mask.
- Same body per race and body type; upgrades change gear, not the body.

## 3. Tripo

| Step | Setting |
|---|---|
| Missing views | `Generate multiview images` from `body-tpose-front.png` (no credits). Review left, back and right before using them; fix or regenerate wrong ones. |
| Body model | **Multi-view to 3D** with the four reviewed views. Same pose, light and size in every view. |
| Gear model | **Image to 3D**, one image per piece. |
| Quality pass | HD v3.1 (quads available) or HD v3.5 (best detail, triangles), PBR on, 2K texture, *Remove lighting / delight* on. |
| Game topology | **Smart Mesh P2 quads** (pilot: 8k limit gave 7.4k quads / 16.5k tris, textured, near-HD look). Try 3–4k for RTS LOD0. HD (~1M tris) is only a bake/reference source; HD + Retopo breaks UVs. |
| Rig (optional) | Tripo rig, topology `biped`, spec `unreal`, on a clean T-pose body: pilot gave 87 bones with UE5 Mannequin names. Presets `walk`, `slash`, `idle`, `hurt` exist. Export **FBX** (keeps skeleton, weights and clips). |
| Export | **FBX** for Blender/Unreal (keeps quads, opens directly). Tripo GLB uses meshopt compression that the distro Blender cannot read: decode with `npx @gltf-transform/cli copy in.glb out.glb` for the Hub preview. |

Downloads: use `curl` with the signed URL. On 2026-12-27 it passed on this machine, over HTTP/1.1 and HTTP/2, also for an export of
2026-12-25, while Python's `urllib` got 403 (T522). From T347 to T505 every download was refused, so those units and buildings have no
Tripo model; why it passes now is not known. Try one old export before spending credits.

Record for every run: task ID, model version, settings, credits, result
notes. Put them in the version's notes.

## 4. Blender

1. Import FBX. Tripo normalises the longest side to 1 (pilot body 0.94):
   scale to the unit's game height, apply scale/rotation; 1 unit = 1 m;
   character faces −Y. Tripo FBX rigs face **+X** (toes along +X): rotate
   −90° about Z. After applying the scale, multiply pose-bone location keys
   by the same factor (T130).
2. Clean: *Merge by distance*, delete loose parts and hidden inner
   geometry, fill holes, recalculate normals, check thin parts in edit mode.
3. Topology for RTS: LOD0 **3–6k triangles** for infantry *(uncertain,
   tune after a scale test)*, 2–3 LODs, one 1–2K texture set.
4. Bake the high-detail Tripo texture onto the cleaned mesh.
   When Tripo's light body has holes or slipped textures, reduce the high model
   instead (T203, `art/models/dwarves/dwarf-crossbow/light/make_light_body.py`).
   Grey patches between fingers come from the normal picture: limit its slope
   (T211, end of `art/models/dwarves/runelord/light/make_light_body.py`).
   Joining body and gear, closing the hands and baking one texture set:
   `tools/join_unit.py` (T212; example `art/models/dwarves/dwarf-lord/rig/`).
   Give `one_texture` `layout=ju.charts` for large UV pieces: fewer points in the game (T303, `art/models/humans/peasant/rig/`).
5. Rig on the shared body skeleton (one skeleton per body type so
   animations are shared). Humanoids: `skeletons/humanoid.json`, built by
   `tools/humanoid_rig.py`, which also copies old clips to it (T168). A machine has its own bones, `root`, `body` and
   `wheel_*` first (T314, `art/models/dwarves/ballista/rig/`; what hangs and swings: T426, `asba/rig/`; an arm that throws: T502, `asca/rig/`). A bird has the bones of
   `art/models/dwarves/aaeg/rig/bird.py` (T351). Four legs and wings, with a beak that opens: `aari/rig/griffon.py` (T507); with wings of skin and a mouth: `aadr/rig/dragon.py` (T506). A bat, no legs: `aafb/rig/firebat.py` (T527); a death that bursts, and stand-in fire in the films: `aafb/animation/` (T541). A person with wings keeps the shared skeleton and gets wing bones, bird legs too: `aaha/rig/harpy.py` (T561), clips in `aaha/animation/` (T563). Five men and a throne, men side by side on the same leg bones: `atdx/rig/titan.py` (T540). Gear as separate objects parented to bones.
   A weapon that slides in the hands or flies off gets one extra bone, `weapon_r` under `hand_r`,
   origin at the grip, +Y to its head (T218, T219; example `art/models/dwarves/dwarf-lord/rig/free_axe.py`).
   Not tested in Unreal yet.
6. Animations as actions: `Idle`, `Walk`, `Attack`, `Death`, ...
   In place (no root motion) for RTS units; Tripo presets move the root
   (`pelvis` and the `ik_*` bones travel). Tripo clips also stand 1.5–2 cm
   below the rest pose: lift each clip by the median of its lowest point.
   Preview video per clip with `tools/render_clip.py` (3/4 RTS view, MP4).
   Model turnaround stills with `tools/render_views.py`.
7. Export FBX: *Apply transform* on, *Add leaf bones* off, *Only deform
   bones* on, smoothing *Face*. Check scale in Unreal (root bone ×100 is
   the common bug).

Every item (body, weapon, helmet, shield) gets its own `views/<item>` slot in
the Hub: front, left, back, right (T147). Review the back before the 3D run;
the dwarf shield came out with its front copied on the back because it had no
back view.

### Assembled preview (T131)

`tools/assemble_unit.py` parents each gear GLB to a bone of the rigged body
using `assembly/<unit>.json` (bone, size, grip point, location, rotation) and
writes `assembled.blend` (keeps the actions) and a static `assembled.glb`.
Render the views with `tools/render_views.py` and the clips with
`tools/render_clip.py assembled.blend`. Add them to the Hub as
`model/assembled` and as a new version of the animation slot; the Hub's
Full unit section shows them next to the WBC2 portrait. This is a preview:
T130 replaces the fixed offsets with sockets.

### Sockets and gear tiers (T130)

One body and one set of actions serve every gear tier. Gear never has keys
of its own; it rides on a socket.

| Socket | Parent bone | Gear pivot (local origin) | Gear axes |
|---|---|---|---|
| `head_helmet` | `head` | Crown: centre top, just under the outer surface | front −Y, up +Z |
| `hand_r_weapon` | `hand_r` | Centre of the grip, where the palm closes | haft +Z (head end), blade edge +X |
| `lowerarm_l_shield` | `lowerarm_l` | Centre of the back of the shield | face −Y, top +Z (towards the elbow, so the emblem is upright with the arm down) |
| `spine_03_back` *(reserved)* | `spine_03` | Centre of the carried item | — |
| `body_armor` *(reserved)* | skinned, not a socket | Same skeleton as the body | — |

- In Blender a socket is an empty named `socket_<name>`, parented to its
  bone. Each gear piece is one object, in a collection of the same name
  (`helmet_t2`), parented to the socket with an **identity** local
  transform. All pieces of a slot share pivot, axes and metres, so swapping
  a tier is only a visibility change.
- A bone lies in the middle of the limb, so a socket on the bone puts the
  haft through the hand. Place weapon and shield on the posed mesh (T137,
  `make_hold.py` of the Dwarf Infantry): haft against the palm at the
  knuckles, fingers and thumb closed round it, the same hand pose keyed in
  every action; shield back on the bracer, close to the wrist.
- Slim the haft where the hand holds it if the fingers cannot close (dwarf:
  4 cm across), and swing the arms out in Idle and Walk so gear clears the
  body. `verify.py` checks grip, shield seat and gear against body.
- Helmets: Tripo makes the back of a helmet shallow. Fit each helmet so the
  dome covers the cranium from every side (ray test, smallest scale and
  lift), and check from above and behind, not only from the front.
- Tripo gear imports with back-face culling and alpha hashing: turn both
  off, or the inside of thin shells disappears.
- The map from upgrade level to gear lives in a `gear-tiers.json` next to
  the model: `sockets` (name → bone), `base` (gear always worn) and
  `tracks` (`armor`, `weapon`, ... → level → socket → gear id). Mesh ids
  only, no engine paths. The engine reads the same file to swap meshes
  when an upgrade completes. Example: `art/models/dwarves/dwarf-infantry/`.

### Clip data (T132)

A `clips.json` next to the model gives what the engine needs from each
action. Engine-neutral, frames counted as in Blender:

```json
{
  "Attack": {"frames": [1, 29], "fps": 24, "loop": false,
             "events": {"hit": 14},
             "keys": [1, 5, 8, 11, 12, 13, 14, 16, 22, 29]}
}
```

- `frames`: first and last frame of the action; `fps`; `loop`: whether
  the game plays it in a loop.
- `events`: frame of each gameplay moment. `hit` is when damage applies
  and the impact sound plays. More names may follow (`release` for
  ranged units, `footstep`).
- `keys` (optional): frames shown in the contact sheet.
- Melee attacks start and end on the Idle frame 1 pose, so Idle → Attack →
  Attack → Idle has no pop. RTS timing: 1.0–1.4 s, wind-up about 40 %,
  strike 3 frames, hit near the middle.
- `sets` (reserved name, not an action; T141): named lists of
  `{"clip", "weight"}` that the engine draws from by weight. Every clip of a
  set has the same frames and `hit`, and starts and ends on Idle frame 1, so
  the draw is visual only and never changes combat timing. Avoid playing
  the same clip twice in a row.
- `striker` (optional): `shield` when the shield lands the hit instead of the
  weapon, for the impact sound and effect.
- Generated motion (Tripo `text_to_motion`) is a starting take only: in
  T132 it spun the body and widened the stance. Hand-keying from the Idle
  pose by script was faster to get right.

### Blender MCP (T132)

The repository's `.mcp.json` declares the `blender` MCP server
([blender-mcp](https://pypi.org/project/blender-mcp/) 2.0.0, run by `uvx`,
telemetry off by environment). It lets an agent look at and run Python in
a Blender the owner has open; build scripts stay the source of truth.

1. Open Blender 5.3 with the GUI (not `-b`). The add-on
   `blender_mcp.py` (v2.11, in `~/.config/blender/5.3/scripts/addons/`)
   starts its server on `localhost:9876` by itself. The previous v2.9
   add-on is saved as `~/.config/blender/5.3/blender_mcp.py.v2.9.bak`.
2. Start a new Claude session in the project and approve the project MCP
   server `blender` when asked.
3. Check the link with the `get_addon_status` tool.

Use `get_scene_info`, `look` and `execute_blender_code` only. Do not use
the paid or cloud tools (`generate_3d`, `rig_model`, `generate_image`,
`generate_video`, `generate_gaussian_world`, `render_cloud`,
`search_assets`, `import_asset`). Anything worth keeping goes back into a
script in the repository.

## 5. Unreal Engine 5

Gear tiers in Unreal (T134): Blender socket empties do not export. Export
each gear piece as its own skeletal mesh on the unit's skeleton, every
vertex weighted 1.0 to its socket's bone, placed where the socket puts it
in the rest pose; in Unreal it follows the body with Set Leader Pose and a
tier swap changes the component's mesh. Only heroes may still do this; the
scripts left with the old Dwarf Infantry (T180).

- Body: skeletal mesh, one skeleton asset per body type; IK Rig + IK
  Retargeter set up by hand (automatic retarget fails often with
  Mixamo/AccuRig skeletons).
- Gear: skinned pieces with leader pose (above). Static meshes on bone
  sockets would also work but need the socket axes recomputed for
  Unreal's bone frames. Deforming armour per tier: skeletal mesh merge.
- Crowds: do not rely on Nanite skinned meshes (experimental). Large
  armies use vertex-animation textures (AnimToTexture) or Mass with ISM at
  distance; skeletal meshes only near the camera.

### The picture on the cards (T533)

The cards, the queue, the groups and the selection of the match show a picture of each unit and building. Without one they show
the initials. **The pictures are paintings in the style of the upgrades, and the place behind belongs to the class** (owner,
2026-12-27, T580 and T587): infantry in the red stronghold, archers in the cold mountains, and so on. The Dwarves have theirs.

#### A painted one

1. `art/concepts/ui/card-style/`: `classes.tsv` has the place and main colour of each class; add the unit to `cards.tsv` (the
   first picture gives the pose: the 3D one below is good for that) and to `scenes.tsv`, with a finished card of its class.
2. `draw.sh d <name> <folder>` draws it with Codex ImageGen; the finished cards `d-*.png` must be in that folder, copied from
   `~/Projects/warlords-media/ui/card-style/`. Exit code 75 is the image limit. Compare it with the design of the unit.
   **A building begins with the WBC2 one** (owner, 2026-12-29, T642): `wbc2:<CODE>` as its first picture in `cards.tsv` gives the view
   and the parts, our light model as the second gives the materials. Drawn from our sheet at eye level it is not known again.
   In a worktree set `HUB_REFERENCE_DIR` to the `reverse-engineering/extracted` of the primary checkout.
3. `node hub/server/picture-cli.js <race> <unit> --painted <drawing>` keeps it as `picture/card` and puts it into the game. Copy
   the drawing to the media folder of step 2 too. A painting covers its card; what is cut out is seen whole.

#### One from the 3D model

It shows until there is a painting: whole, in a pose and from a side close to the WBC2 picture. A new race also begins with it.

The usual way is the Hub (T534): **Picture** in the Flow of the unit, or `node hub/server/picture-cli.js <race> <unit>`; the owner's
approval puts it in the game. By hand, for many at once:

1. Add the unit to `content/ui/pictures/pictures.json` by its id in `content/balance/`: `art` (folder), `clip` and `at` (the
   pose; none for a building, which uses `model/light`), `turn` and `up` (where the eye stands).
2. `blender -b --factory-startup -P art/pipeline/tools/unit_picture.py -- --try <dir> <id>` draws eight turns: compare them
   with `reverse-engineering/extracted/icons/` and write the best one down.
3. The same without `--try <dir>` makes `content/ui/pictures/<id>.png`. The game shows it from the next match on, without a build.

The file is transparent: the black behind it and the golden border belong to the game. Make it again when the model changes.

### The pictures of the upgrades (T553)

Every upgrade a building sells, researches and the next level of the building itself, has a picture on its card: the WBC2 one
painted again, very faithful to it. The owner does not approve them first (owner, 2026-12-27): they go straight into the game,
and what is not liked is asked for again in the Hub.

They are made along with the concept of a building ("Upgrades" in its Flow), or for a whole civilization on `/production/upgrades`.
Only the building of the style the match shows (`gameStyle`) has them.

1. `node hub/server/upgrade-cli.js list <race> [<building>]` names what is missing, with the WBC2 picture of each. Steps I, II, III
   and the levels of a building share one drawing; the number is put on by the command of step 5.
2. Look at each WBC2 picture enlarged and write what it shows, one line each, in `art/concepts/<race>/upgrades/drawings.tsv`:
   building, slot, code, text, with tabs between them. This text keeps small and unclear parts right.
3. `art/pipeline/tools/draw_upgrades.sh <race> <folder> [building]` draws those that are not in the folder yet, four at a time.
   Exit code 75 is the image limit: run it again when it is over. One alone, with a note of the owner: `draw_upgrade.sh`.
   In a worktree set `HUB_REFERENCE_DIR` to the `reverse-engineering/extracted` of the primary checkout.
4. Look at each beside its original: same subject, pose, side and colours, nothing added, no frame, text or number, clear at 60 pixels.
   Draw it again if not.
5. `node hub/server/upgrade-cli.js add <race> <building> <slot> <drawing>` puts it on every step that shares it, as `upgrade/<id>`
   in the art of the building, and into `content/ui/pictures/<race>/<id>.png`. The game shows it from the next match on.

**A race whose buildings have no art yet** (T625) has its pictures in the library, `content/ui/upgrade-drawings/`: 365 cards of WBC2
are only 133 pictures, and one drawing serves every race that has the same one. Before drawing for a race run `upgrade-cli.js list <race>`:
what another race has is there already. `node hub/server/upgrade-cli.js share <race> <CODE> <drawing>` puts a new one on the cards of
all of them (it compares the WBC2 pictures, not the codes: Summon Mana has two pictures); `<race>/<building>/upgrade/<slot>` in place of
the file takes a drawing that exists. The picture of the building's own art always wins. In `drawings.tsv` such a building has its WBC2 code.
Where the WBC2 picture shows naked people, describe them dressed and do not attach the original (Training, Berserker, Gladiators).

**Four cards in one drawing** (T626): on the page of Tripo Studio one free picture of 1024 pixels gave four cards of 512, as faithful as one
by one, and the match shows 256. Prompt and tool to cut them at the real seam: `art/concepts/common/upgrades/`. `drawings.tsv` of the
race that comes first has the text of what races share.

A next level without a picture shows the building, a research its initials. Never add the WBC2 picture itself.

The levels of the Citadel and the messengers no longer follow the WBC2 picture (owner, 2026-12-27, T590): they show our building at
that level and our people, drawn with `art/concepts/ui/card-style/draw.sh` as the units are, each step with a drawing of its own:
`upgrade-cli.js add ... --only`. Keep the high left corner free of what matters: the number stands there.

## 6. Checklist before submitting to Tripo

- [ ] 2048 PNG, white background, 70–90 % fill, margin on every edge.
- [ ] Flat light, no shadows.
- [ ] Body: T-pose, nothing in hands, gaps at armpits and legs.
- [ ] Each gear piece in its own image.
- [ ] All views: same pose, size, light and design; panels line up.
- [ ] Thin parts thick enough to survive.
- [ ] Team-colour region painted flat.

## Sources

- Tripo multi-view input: https://www.tripo3d.ai/product-doc/studio/model-generation/multi-view-to-3d
- Tripo input quality checklist: https://www.tripo3d.ai/help/features/how-to-check-the-image-to-3d-input-quality
- Tripo multi-view references: https://www.tripo3d.ai/blog/multi-view-reference-images
- Tripo game assets workflow (T-pose): https://www.tripo3d.ai/product-doc/studio/workflows/game-assets
- Tripo image preparation (T-pose and Character Extraction templates): https://www.tripo3d.ai/product-doc/studio/model-generation/image-preparation
- Tripo rigging and animation (FBX, UE5 preset): https://www.tripo3d.ai/product-doc/studio/module-post-processing/rigging-animation
- Tripo character before rigging (gaps, components): https://www.tripo3d.ai/blog/ai-character-workflow-before-rigging
- Tripo hands and feet errors: https://www.tripo3d.ai/blog/explore/ai-3d-model-generator-and-hands-feet-anatomy-common-errors
- Tripo Smart Mesh P-series: https://www.tripo3d.ai/product-doc/studio/ai-3d-models/p-series-smart-mesh
- Tripo HD series and Retopo: https://www.tripo3d.ai/product-doc/studio/ai-3d-models/h-series-hd-model, https://www.tripo3d.ai/product-doc/studio/module-post-processing/retopo
- Tripo PBR texture: https://www.tripo3d.ai/product-doc/studio/module-post-processing/texture-pbr
- Tripo export to DCC: https://www.tripo3d.ai/product-doc/studio/export-and-integration/export-dcc
- Tripo segmentation: https://www.tripo3d.ai/product-doc/studio/module-post-processing/segmentation
- Fused sword/shield fixed by separate gear (community case): https://github.com/davetashner/thevesperbell/pull/197
- Turnaround guide: https://www.tripo3d.ai/blog/what-is-a-character-turnaround-a-practical-guide
- RTS readability (StarCraft II): https://www.advances.realtimerendering.com/s2008/SIGGRAPH2008%20-%20StarCraftII.pdf, https://www.gamespot.com/articles/blizzard-talks-starcraft-ii-art-design/1100-6171176/
- Team colour in alpha mask: https://springrts.com/wiki/Units:Textures
- UE5 sockets: https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-sockets-in-unreal-engine
- UE5 modular characters: https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-modular-characters-in-unreal-engine
- Blender FBX to UE: https://forums.unrealengine.com/t/blender-fbx-export-transform-issues/149525
- Crowds with vertex animation: https://forums.unrealengine.com/t/community-tutorial-animtotexture-plugin-how-to-use-it-to-make-vertex-animation-textures-for-crowds/746648
- Character sheet and part extraction from one approved front, review verdicts, motion takes: https://github.com/witnesstodark/mr-mak-workspace (`.claude/skills/character-sheet-pipeline`, `motion-reference-workflow`)
- Version review reference (lightbox of versions, accept, never overwrite): https://github.com/StephenSHorton/pipeline (docs/decisions.md D16, D20, D25, D26)
- Review tools: https://kitsu.cg-wire.com/review/, https://support.syncsketch.com/hc/en-us/articles/32393992531092-Compare-Items
