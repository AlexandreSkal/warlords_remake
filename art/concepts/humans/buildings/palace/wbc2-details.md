# Human Palace: what the WBC2 original shows (BKP0)

Source, decoded with `reverse-engineering/scripts/rle_sprite.py`: `BKP0.RLE` (finished), `BKP1.RLE` to `BKP4.RLE` are its levels 2 to 5. One view only: **there is no
picture of the back**, it is ours. Size here: 9 x 8 cells (18 x 16 m). **ID** marks what identifies it.

| # | Part | Look | Place |
|---|---|---|---|
| 1 | Gabled roof halves with an open court | **ID** two long shingled slopes left and right of a court without a roof; brown shingles, gilded edges | top, from front to back |
| 2 | Gilded edges | **ID** gold strips along every ridge, eave and gable, small gold spikes on the ends | all roofs |
| 3 | Columns | **ID** pale grey round columns with gold feet and heads, five or more on a side | front and both sides |
| 4 | Plinth | high grey stone floor with a pale rail of short posts | all round, 1.5 m high |
| 5 | Stairs | broad straight stairs between two cheeks | middle of the front |
| 6 | Porch | two pairs of columns, a small gabled roof with a gold edge and a **team colour** field | over the door |
| 7 | Niches | two round-headed niches with a small gold figure under a **team colour** arch | left and right of the door |
| 8 | Door | brown double door in a pale frame | under the porch |
| 9 | Walls | grey cut stone with small windows | behind the columns |
| 10 | Row of openings | dark square openings above the court | inside, front and back |

## Options (T607)

- **A, Fiel, "Templo de Pátio Aberto"** (taken by the agent of T607): the original in real materials, a Blender solid (`art/models/humans/buildings/`).
- **B, Nosso estilo, "Salão de Vila com Colunas de Freixo"**: columns are whole trunks of pale ash with bronze rings, the walls are limewashed plaster over field stone, the gilding is worn brass, mended shingles.
- **C, Moderna, "Cúria de Pedra e Chumbo"**: the court has a gallery of slender stone arches, the slopes are lead sheets with standing seams, gold only on the ridge and the capitals, larger bronze doors.

B and C are drawn by `../draw.sh palace <b or c>` from this file.
