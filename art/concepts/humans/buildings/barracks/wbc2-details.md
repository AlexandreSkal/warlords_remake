# Human Barracks: what the WBC2 original shows (BABA)

Source, decoded with `reverse-engineering/scripts/rle_sprite.py`: `BABA.RLE` (finished). One view only: **there is no
picture of the back**, it is ours. Size here: 8 x 8 cells (16 x 16 m). **ID** marks what identifies it.

| # | Part | Look | Place |
|---|---|---|---|
| 1 | Ring of roofs | **ID** eight shingled roofs round an open yard, corners cut off, dark timber on every ridge | top |
| 2 | Yard | dark open yard in the middle, seen from above | middle |
| 3 | Gate | **ID** tall round arch with a raised iron portcullis | middle of the front |
| 4 | Lion banners | **ID** two tall **team colour** banners with a pale rearing lion | left and right of the gate |
| 5 | Upper wall | dark upright boards with small pale windows | from 2.7 m to the eaves |
| 6 | Lower wall | red brick | below 2.7 m |
| 7 | Boulders | big rounded stones leaning on the corners | at every corner |
| 8 | Dormers | small gabled dormers | two on the front slope, two on the right, one on the others |
| 9 | Chimneys | four square stone chimneys | on the ridges of the yard |

## Options (T607)

- **A, Fiel, "Fortim de Oito Telhados"** (taken by the agent of T607): the original in real materials, a Blender solid (`art/models/humans/buildings/`).
- **B, Nosso estilo, "Paliçada de Freixo e Reboco"**: lower wall of field stone in clay, upper wall of limewashed plaster between ash posts, roofs of thatch-edged grey shingles, banners of frayed wool.
- **C, Moderna, "Quartel de Pátio com Guaritas"**: the gate stands in a slightly raised stone gatehouse, a covered walk of timber runs round the yard under the inner eaves, iron straps on the doors.

B and C are drawn by `../draw.sh barracks <b or c>` from this file.
