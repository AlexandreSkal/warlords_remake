# Mechanics map

Every game mechanic, one file per segment. It says what WBC2 does, what
Warlords does and how far Unreal is. The Hub draws it as a canvas (T251).
Values live elsewhere: `content/mechanics/`, `content/balance/`. Point to them.

Segments: `economy`, `match`, `construction`, `production`, `combat`, `control`
(orders, movement), `terrain`, `vision`, `weather`, `attributes`, `heroes`, `magic`,
`neutral` (temples, quests, creatures).

```json
{
  "format": "warlords-mechanics-map",
  "version": 1,
  "segment": "economy",
  "name": "Economy",
  "summary": "One sentence.",
  "mechanics": [
    {
      "id": "mine-income",
      "name": "Mine income",
      "group": "Mines",
      "origin": "wbc2",
      "decision": "changed",
      "wbc2": {
        "rule": "What it does, with numbers.",
        "source": "manual p. 12; notes/gameplay.md",
        "certainty": "confirmed"
      },
      "ours": { "rule": "What Warlords does.", "decided": "T248, 7" },
      "question": { "text": "...", "recommendation": "..." },
      "values": "mechanics/conversion",
      "links": ["match/army-limit"],
      "firstPlayable": true,
      "unreal": { "state": "none", "note": "" }
    }
  ]
}
```

- `attributes` has one card for each file of `content/attributes/`, with the same id
  (T261). Another segment links to it and does not repeat it.
- `id`: kebab-case, unique in the segment. A link is `segment/id`.
- `origin`: `wbc2`, `aoe2` or `own`. `wbc2` is left out when WBC2 has nothing like it.
- `decision`: `same` (as in WBC2), `changed` (ours is derived from it), `own`
  (ours alone), `unused` (WBC2 has it, we do not want it), `later` (wanted, not
  now), `open` (the owner must decide). Only the owner makes something `unused`.
- `certainty`: `confirmed` (program or data files), `observed` (seen in play),
  `manual`, `guess`.
- `ours` is needed for `changed` and `own`; `question` for `open` only.
- `firstPlayable`: needed for the first match of Dwarves against Dwarves.
- `unreal.state`: `none`, `partial`, `done`.
- Optional: `group`, `ours`, `question`, `values`, `links`, `unreal.note`.
