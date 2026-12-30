# Editing content files

Rules for any agent (Codex, Claude, Hub Update) that edits files under
`content/`. The owner edits the same files from the Hub, so nothing may be
overwritten silently.

## Editable item files

One JSON file per item, each with `format` and `version`:

| Folder | Format | Version |
|---|---|---|
| `balance/units/<id>.json` | `warlords-balance-unit` | 1 |
| `mechanics/<id>.json` | `warlords-mechanic` | 1 |
| `attributes/<id>.json` | `warlords-attribute` | 1 |

The file name is the `id`: lowercase letters, digits and single hyphens.
The fields are defined in `hub/public/editable.js`. Unknown fields and
versions are rejected. Mechanics carry `status`: `proposed`, `accepted`,
`implemented` or `verified`.

Every rule on a balance sheet names a mechanic id from `mechanics/`, and its
`params` keys must be parameters that mechanic declares. Attribute
`mechanics` lists must name existing mechanics too. Unknown ids fail
validation. Hero skill attributes end in `-skill` (`command-skill`) so they
never clash with unit stats (`combat`, `speed`).

## Rules

1. Re-read the file right before you edit it. The owner may have saved a
   change from the Hub since you last read it.
2. Change only the fields you were asked to change. Keep every other field
   and its value as it is, including fields you do not understand.
3. Validate after editing:
   `node hub/server/schema/cli.js content/<folder>/<id>.json` from the
   repository root (exit code 0 means valid). Without arguments it checks
   the whole content folder. Inside the Hub Update sandbox the validator is
   not available; the Hub validates the files after the run and sets the
   comments whose file fails back to `pending`.
4. Write atomically: write a temporary file in the same folder, then rename
   it over the original. Never leave a half-written file.
5. If the edit would not validate, do not keep it. Restore the file and leave
   the comment `pending` with the reason in your report.
6. Edits saved from the Hub stay uncommitted on `main`. The agent that
   reviews them uses the **Pending changes** page (`/production/changes`)
   and commits them. Hub Update runs never commit.
7. Never put secrets, tokens or passwords in content files.

## Mechanics map (`mechanics-map/<segment>.json`)

Every game mechanic by segment, drawn at `/game/mechanics` in the Hub (T251).
The format is in `mechanics-map/README.md`; values stay in `mechanics/` and
`balance/`. When a mechanic is decided, added or built in Unreal, change its
`decision`, `ours` or `unreal.state` in the same commit. Only the owner makes
something `unused`. Validate with
`node hub/server/schema/cli.js content/mechanics-map/<segment>.json`: links and
`values` must exist; a link to a segment without a file is only a warning.

## Unit standard (`art/unit-standard.json`, `art/unreal-units.json`)

The rule for every unit in the game, and what Unreal really has. The second
file is written only by `art/pipeline/tools/ue_unit_audit.py`; never edit it by
hand. Limits change only when the owner decides. `steps` are the ten art steps
of the art flow (T155); the Hub reads `needs` to say what a unit is missing.
`movement` is the speed rule (T189): after changing `stats.speed` of a unit
that is in the game, look at "Check animations" on `/production/unit-standard`
and tell the owner when its clips no longer fit.
Keep the step ids: the warnings and the marks in `art.json` use them.

## Shared parts (`art/shared-parts.json`)

What units and buildings share, so that it is made once (owner, 2026-12-29; T645). Edit by hand. A group has `id`, `name`,
`summary`, `base` (`art` as `race/unit` and `slot`, or null) and `uses`: `unit` (a balance id) or `building` (a WBC2 code
with a `name`), `how` (a key of `levels`) and `own` (what stays its own). `open` holds a decision the owner still has to
take. Rules of use: "Shared parts" in `art/pipeline/README.md`.

## Race style (`art/<race>/style.json`)

How every unit of the race looks (`warlords-race-style`, version 1): `summary`,
`basis`, `body` (name, value), `palette` (name, hex, use), `rules` (name, text).
The race page of the Hub shows it. The units with an approved
`concept/character` join it as references by themselves; do not list them.
Change it when the owner approves a unit that changes the look.
`node hub/server/art-cli.js style <race>` checks and prints it.
`buildingStyles` (id, name, summary; optional, T369) are the styles a base can have, the
original first. To add one, add it to the list; the Hub offers it by itself. Never change
or reuse an id. `art-cli.js create ... --kind building --style <id>` starts a building in a
style, `art-cli.js set <race> <unit> --style <id>` corrects one.

`heroBodies` (id, name, summary, art, portraits; optional, T598) are the bodies a player can
choose for the hero, looks only. `art` is the art folder of the body, a unit with its own ten
steps; `portraits` are option slots of `hero-portraits` of the race, each used by one body.

## Unit art (`art/<race>/<unit>/art.json`)

The art pipeline manifests (`warlords-art`, version 1) are written only by
the Hub or by `node hub/server/art-cli.js`; never edit `art.json` by hand.
Versions are immutable: add a new version, approve an older one to go back.

- `art-cli.js create <race> <unit> <name>` starts a unit.
- `art-cli.js add <race> <unit> <stage> <slot> <file> --author <you> --note
  <why> [--based-on vNNN] [--from <stage/slot@vNNN>,...] [--tool '<json>'] [--verdict pass|soft_fail|hard_fail
  --reason <text>]` adds a version; `--version vNNN` appends another file to
  the latest unapproved version.
- Give every option a name (owner, 2026-12-23): `--title "Barro e Ferro"` on `add`, or
  `art-cli.js title <race> <unit> <stage> <slot> <title>`. The Hub shows "A · Barro e Ferro".
- A building is created with `--kind building` (or `set ... --kind building`) and follows
  `art/building-standard.json` (T173): `views/body` is the finished building, `stage-1` and
  `stage-2` its construction stages, `animation/construction` the work.
- Start `--note` with a short plain statement of what the picture is and why
  ("Same Veteran, simpler shapes for the RTS camera"). Up to the first `;` or
  full stop it is the only text on the Hub card. Reviews go in `--reason`,
  settings and prompt in `--tool`, inspiration in its `references`.
- `art-cli.js step <race> <unit>` lists the ten art steps; run it before you
  work on a unit and do the next one. `step <race> <unit> <id> --author <you>`
  marks it when it is really finished. Rules: `art/pipeline/README.md`, section 0.
- Always record the origin: `--based-on` for the earlier version in the same
  slot, `--from` for what it was made from in other slots (`model/axe` from
  `concept/axe@v001`; a refined concept from the chosen `concept/option-a@v001`;
  an assembled model, rig or clip from the rig or parts it used). The Hub draws
  the genealogy from it. `art-cli.js link <race> <unit> <stage> <slot> <vNNN>
  <stage/slot@vNNN>...` corrects it. Record only what is known.
- A whole-unit concept (`concept/character`, `concept/option-<x>`) is always two
  files in one version, never one merged image (owner, 2026-12-23): `sheet.png`
  (front, front from 38 degrees, back from 38 degrees) and `in-game.png` (the
  unit imagined in the game). Add the second with `--version vNNN`.
- Every model version has a GLB, so it opens in the Hub; an FBX is an extra.
- `model/assembled` also gets `in-game.jpg` or a short `in-game.mp4` from the
  engine at 38 degrees (`art/pipeline/tools/ue_in_game_shot.py`).
- `art-cli.js request ... <note>` records a request; `approve ... vNNN` is
  the owner's call unless the task says otherwise.
- `art-cli.js delete <race> <unit> [<stage> <slot> [vNNN]]` removes a
  version, a slot or the unit art; files move to `<media>/.trash/`.
- `art-cli.js validate` checks every manifest.

Unit pages find art by unit id, by the manifest's `unitId` (set with
`create ... --unit-id <catalog id>`) or by the same name in the race, so a
unit named like its catalog entry ("Dwarf Infantry" for `adix`) links by
itself. Creating art for a name that already has art in the race fails.
Keep the unit name identical to the catalog name.

Images stay in `content/art/`; videos, GLB, FBX and blend files go to the
media folder outside git (`HUB_ART_MEDIA_DIR`, default
`~/Projects/warlords-media/art/`). The standard for stages, slots and
verdicts is `art/pipeline/README.md`.
