# Human Stable: what the WBC2 original shows (BPSB)

Source, decoded with `reverse-engineering/scripts/rle_sprite.py`: `BPSB.RLE` (finished). One view only: **there is no
picture of the back**, it is ours. Size here: 8 x 7 cells (16 x 14 m). **ID** marks what identifies it.

| # | Part | Look | Place |
|---|---|---|---|
| 1 | Tower | **ID** square stone tower under a roof of four bulging slopes | back left |
| 2 | Cap | **ID** round **team colour** cap on a grey ring | top of the tower |
| 3 | Long house | stone house with a steep shingled roof, gable to the front with a dark hay opening | right |
| 4 | Four chimneys | short square stone chimneys | two on each slope of the long house |
| 5 | Yard wall | **ID** low stone wall with **team colour** merlons | left and front |
| 6 | Gate of the yard | five-barred timber gate | middle of the front |
| 7 | Hay | three round golden stacks | in the yard |
| 8 | Trough | long wooden trough with dark water | left in the yard |
| 9 | Doors | brown doors in grey frames | foot of the tower, gable of the long house |
| 10 | Stone feet | rounded sloping stones against the walls | corners and long walls |
| 11 | Hitching rails | two thin rails before the wall | front |

## Options (T607)

- **A, Fiel, "Torre e Pátio de Ameias Azuis"** (taken by the agent of T607): the original in real materials, a Blender solid (`art/models/humans/buildings/`).
- **B, Nosso estilo, "Coudelaria de Taipa"**: walls of field stone below and plaster above, merlons of limewashed blue stone much worn, thatch on the long house, ash rails.
- **C, Moderna, "Haras com Baias Abertas"**: the long house has three open boxes with half doors to the yard, a hoist beam over the hay opening, the tower has a gallery under its roof.

B and C are drawn by `../draw.sh stable <b or c>` from this file.
