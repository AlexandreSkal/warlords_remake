# Human Library: what the WBC2 original shows (BPLI)

Source, decoded with `reverse-engineering/scripts/rle_sprite.py`: `BPLI.RLE` (finished). One view only: **there is no
picture of the back**, it is ours. Size here: 6 x 4 cells (12 x 8 m). **ID** marks what identifies it.

| # | Part | Look | Place |
|---|---|---|---|
| 1 | Great roof | **ID** eight-sided pointed roof, wood shingles with a gold rib on every edge | middle |
| 2 | Golden needle | gold ball and long point | top |
| 3 | Two wings | **ID** wings that come forward left and right, each ending in an eight-sided turret with its own ribbed roof | both sides |
| 4 | Small needles | gold balls with spikes | tops of the turrets |
| 5 | Lion banner | **ID** square **team colour** cloth with a pale rearing lion | over the door |
| 6 | Pointed door | brown double door in a thick gold pointed arch, three gold studs | middle of the front |
| 7 | Blind arches | narrow slits in shallow arched panels | every side of the turrets |
| 8 | Sloping foot | grey stone that leans outwards | all round |
| 9 | Walls | grey cut stone with pale ribs on the corners | all |
| 10 | Gold eaves | gold strip along every eave | all roofs |

## Options (T607)

- **A, Fiel, "Salão Octogonal"** (taken by the agent of T607): the original in real materials, a Blender solid (`art/models/humans/buildings/`).
- **B, Nosso estilo, "Escriptório da Vila"**: walls of field stone and plaster with pale oak posts on the corners, roofs of small old shingles, ribs of worn brass, a plain iron-bound door.
- **C, Moderna, "Torre do Saber"**: a lantern of glass under the needle that lights the hall, taller windows with small panes, roofs of lead sheets, a stone reading bench along the front.

B and C are drawn by `../draw.sh library <b or c>` from this file.
