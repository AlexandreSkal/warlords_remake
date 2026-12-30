# Hero items (T641)

The pictures of the items a hero wears, shown in the Hub at `/heroes/items`. Pictures only: values and the powers of the
sets are decided with the balance (owner, 2026-12-29).

- `items.tsv`: id, slot, name, kind, set, origin, what is drawn. Origin: `artifact` (the 24 of WBC2), `wbc2` (a name of
  WBC2 for its scenarios), `new` (ours: WBC2 has no gloves, belts, axes or hammers). All designs are ours; the original icons were not found.
- `style.txt` is the look of all, `kinds.tsv` the view of each slot. The look follows modern dark action RPGs such as Path
  of Exile 2; no picture of it was used.
- `draw.sh <id> <folder>` draws one with Codex; to draw one again, delete its picture first. `publish.py <folder>` writes
  `content/heroes/items/<id>/`. The drawings, 1254 pixels: `~/Projects/warlords-media/hero-items/v001/`.
- Weapons, shields, helms, armor and standards change the look of the hero, so each gets a 3D model; the rest is only a picture for the
  inventory (owner, 2026-12-29).
- Shield worn: the hero has the basic standard, `plain-standard` (origin `basic`), on his back. An item of the kind standard worn: he
  carries that one, more elaborate, in the hand (owner, 2026-12-29).
- Weapons, shields and standards are drawn straight from the side or the
  front, whole and alone, as Tripo needs. The cloth of a standard is plain royal blue, the part that takes the colour of the player.
