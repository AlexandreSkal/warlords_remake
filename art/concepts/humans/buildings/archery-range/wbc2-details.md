# Human Archery Range: what the WBC2 original shows (BPAC)

Source, decoded with `reverse-engineering/scripts/rle_sprite.py`: `BPAC.RLE` (finished). One view only: **there is no
picture of the back**, it is ours. Size here: 5 x 4 cells (10 x 8 m). **ID** marks what identifies it.

| # | Part | Look | Place |
|---|---|---|---|
| 1 | Long roof | **ID** one steep shingled roof, the right slope longer, drawn down over a porch | top |
| 2 | Walls | very dark horizontal boards | all |
| 3 | Blue posts | **ID** two porch posts with rings of **team colour** | right side |
| 4 | Targets | **ID** three round straw targets on wooden legs | before the front wall |
| 5 | Lane | two low fences of thin poles | to the left of the house, one at each end |
| 6 | Bench | plain wooden bench | by the front fence |
| 7 | Chimney | brick with a grey cap | left slope |
| 8 | Windows | two in pale frames | front wall |
| 9 | Door | brown door in a grey frame | under the porch |
| 10 | Floor | flat grey stones | under the porch |
| 11 | Casks | two small casks | behind the porch |

## Options (T607)

- **A, Fiel, "Casa do Alpendre Azul"** (taken by the agent of T607): the original in real materials, a Blender solid (`art/models/humans/buildings/`).
- **B, Nosso estilo, "Cabana do Arqueiro"**: walls of old weathered ash logs with clay between them, thatch at the eaves, targets of plaited straw on a cloth, posts wrapped in worn blue wool.
- **C, Moderna, "Pavilhão de Tiro"**: a covered shooting stand on the long slope, a rack of longbows under the porch, a low earth bank behind the targets.

B and C are drawn by `../draw.sh archery-range <b or c>` from this file.
