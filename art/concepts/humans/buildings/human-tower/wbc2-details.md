# Human Tower: what the WBC2 original shows (BWTC)

Source, decoded with `reverse-engineering/scripts/rle_sprite.py`: `BWTC.RLE` (finished). One view only: **there is no
picture of the back**, it is ours. Size here: 3 x 3 cells (6 x 6 m). **ID** marks what identifies it.

| # | Part | Look | Place |
|---|---|---|---|
| 1 | Pointed roof | **ID** four-sided shingled roof with gold edges | top |
| 2 | Golden needle | gold ball and long point | top of the roof |
| 3 | Open platform | four brown posts under the roof, a wooden floor for the archers | below the roof |
| 4 | Merlons | **ID** row of **team colour** merlons on a grey ledge | all round the platform |
| 5 | Shaft | square grey stone shaft with two blind arches on each side | middle |
| 6 | Slits | a narrow slit under a pale lintel in each arch | upper half |
| 7 | Middle band | pale band | half way up the shaft |
| 8 | Blue band | **ID** thin **team colour** band | between shaft and foot |
| 9 | Foot | tall smooth foot that leans outwards | bottom, a third of the height |

## Options (T607)

- **A, Fiel, "Torre das Ameias Azuis"** (taken by the agent of T607): the original in real materials, a Blender solid (`art/models/humans/buildings/`).
- **B, Nosso estilo, "Atalaia de Aldeia"**: foot and shaft of field stone with limewash that comes off, platform of ash posts and planks, roof of old shingles, merlons of blue painted boards.
- **C, Moderna, "Torre de Vigia com Balestreiros"**: the ledge stands out on stone brackets with openings between them, iron straps on the corners, a fire basket at the platform, roof of lead sheets.

B and C are drawn by `../draw.sh human-tower <b or c>` from this file.
