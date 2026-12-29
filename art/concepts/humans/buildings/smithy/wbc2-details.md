# Human Smithy: what the WBC2 original shows (BPSM)

Source, decoded with `reverse-engineering/scripts/rle_sprite.py`: `BPSM.RLE` (finished). One view only: **there is no
picture of the back**, it is ours. Size here: 8 x 7 cells (16 x 14 m). **ID** marks what identifies it.

| # | Part | Look | Place |
|---|---|---|---|
| 1 | Great stack | **ID** tall round brick stack, narrower above, its head painted in rings of **team colour** | behind, right; more than twice as high as the house |
| 2 | Four roofs | **ID** four lean shingled roofs, one above the other, all falling to the front | over the house |
| 3 | Two furnaces | **ID** round brick feet with a glowing ring behind short posts and an iron cone above; the left cone is high, the right one is cut short | both front corners |
| 4 | Two chimneys | short brick chimneys with a grey cap | on the two back roofs |
| 5 | Walls | red brick | all |
| 6 | Steps with logs | two brick cheeks with logs between them | middle of the front |
| 7 | Handcart | two wheels, two shafts, an iron grate on top | before the steps |
| 8 | Side door | double door in a grey frame, a small **team colour** cloth beside it | right side |
| 9 | Pots | pale clay pots in twos | right of the steps, by the side door |
| 10 | Pen | low fence of thin poles, two fields | left side |

## Options (T607)

- **A, Fiel, "Forja da Grande Chaminé"** (taken by the agent of T607): the original in real materials, a Blender solid (`art/models/humans/buildings/`).
- **B, Nosso estilo, "Ferraria de Aldeia"**: walls of field stone and clay with ash posts, the stack of rough brick with bands of blue limewash, roofs of old shingles patched with boards, furnaces of clay with an iron hoop.
- **C, Moderna, "Fundição de Dois Fornos"**: larger open work front with an anvil seen under the lowest roof, a bellows arm between furnace and house, iron ties round the stack.

B and C are drawn by `../draw.sh smithy <b or c>` from this file.
