# Human Cathedral: what the WBC2 original shows (BPCA)

Source, decoded with `reverse-engineering/scripts/rle_sprite.py`: `BPCA.RLE` (finished). One view only: **there is no
picture of the back**, it is ours. Size here: 7 x 6 cells (14 x 12 m). **ID** marks what identifies it.

| # | Part | Look | Place |
|---|---|---|---|
| 1 | Tower with spire | **ID** square tower astride the front of the ridge, a skirt of shingles and a slender spire above it | front |
| 2 | Lion banners | **ID** a **team colour** cloth with a pale rearing lion on each side of the tower | below its roof |
| 3 | Golden needle | long gold point | top of the spire |
| 4 | Ribbed roof | **ID** shingled gable roof with broad gold ribs down both slopes | nave |
| 5 | Gold edges | gold along ridge, eaves and gables, two small gold balls with spikes at the ends | roof |
| 6 | Pointed windows | **ID** groups of three tall lights in gold frames, warm glass | four on each side, two at the front |
| 7 | Portal | round brown door in a thick gold arch | middle of the front |
| 8 | Gold bands | two thin gold bands under the windows | all round |
| 9 | Buttresses | short white sloping stones | between the windows and on the corners |
| 10 | Walls | grey cut stone | all |

## Options (T607)

- **A, Fiel, "Nave de Costelas Douradas"** (taken by the agent of T607): the original in real materials, a Blender solid (`art/models/humans/buildings/`).
- **B, Nosso estilo, "Igreja de Vila"**: walls of field stone with limewash that comes off, ribs and edges of worn brass over timber, spire of old shingles a little crooked, banners of frayed wool.
- **C, Moderna, "Abadia de Arcobotantes"**: taller windows with stone tracery, slender flying buttresses instead of the short ones, spire of lead sheets, gold only on the needle and the portal.

B and C are drawn by `../draw.sh cathedral <b or c>` from this file.
