# Human Market: what the WBC2 original shows (BPMA)

Source, decoded with `reverse-engineering/scripts/rle_sprite.py`: `BPMA.RLE` (finished). One view only: **there is no
picture of the back**, it is ours. Size here: 9 x 7 cells (18 x 14 m). **ID** marks what identifies it.

| # | Part | Look | Place |
|---|---|---|---|
| 1 | Hall | **ID** L of brick with steep shingled roofs that curve out at the eaves and end in sharp upturned points | back right |
| 2 | White edges | pale boards along every roof edge | hall |
| 3 | Three stalls | **ID** three long stalls under gabled awnings striped in **team colour** and white | in a row before the hall |
| 4 | Side awning | short striped awning | right wall of the hall |
| 5 | Dormers | two small dormers with white edges | front slope |
| 6 | Two chimneys | brick with a grey cap | ends of the long ridge |
| 7 | Weather vane | thin black iron | on the ridge |
| 8 | Covered waggon | cream cloth on hoops, a cart beside it | left at the back |
| 9 | Two tents | pointed tents of undyed cloth | front left |
| 10 | Pen | low fence of poles | front |
| 11 | Bales | four square straw-coloured bales, two by two | right |
| 12 | Pots and casks | rows of small ones | front right and far left |

## Options (T607)

- **A, Fiel, "Salão de Beirais e Três Bancas"** (taken by the agent of T607): the original in real materials, a Blender solid (`art/models/humans/buildings/`).
- **B, Nosso estilo, "Feira de Aldeia"**: the hall of limewashed plaster between ash timbers on a foot of field stone, stalls of rough poles with faded homespun cloth, baskets and sacks.
- **C, Moderna, "Casa de Mercadores"**: an open arcade with counters on the ground floor of the hall, a hoist in the gable, scales on the middle stall.

B and C are drawn by `../draw.sh market <b or c>` from this file.
