# Undead projected scale

The local comparison PDF is in `reverse-engineering/extracted/undead-study/undead.pdf` in the primary checkout. Original game images stay outside Git. The concept PNGs interpret the top 144 × 144 portraits in the corresponding i.RLE files. Team colours differ in gameplay.

Use GamePicts palette 0 and the following native pixel crops (width × height + x + y, origin top left). Ignore magenta shadow markers and detached shadow pixels. Measure the visible figure at the same camera angle and pose.

| Unit | RLE | Crop | Measurement | Relative to Pikeman height |
|---|---|---|---|---|
| Pikeman | AHIX | 120x87+0+348 | helmet to feet, 52 px | 1.00 |
| Skeleton | AUIX | 76x57+0+228 | skull to feet, 46 px | 0.88 |
| Liche | AUMX | 80x72+0+288 | hood to hem, 50 px | 0.96 |
| DragonLiche | AADU | 200x99+200+756 | wingtip to wingtip, 161 px | 3.10 |

These are approximate single-frame screen targets. Match projected renders, allowing for pose and foreshortening. The dragon ratio describes width only. No world-space heights are implied.
