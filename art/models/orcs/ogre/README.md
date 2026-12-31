# Ogre of the Orcs (T678)

Files are in the Hub (`model/*`, `rig/body`, `animation/*`); nothing heavy is in git. The raw model of Tripo and the views it was made from (the back view
repaired by hand: a cut left hand, thumbs that could give extra fingers): `~/Projects/warlords-media/orcs/t678/`. Axes of the models: front +X, up +Z, longest side 1.

| Piece | High | Light |
|---|---|---|
| body | Tripo HD v3.5 (multiview, 2K, PBR, delight), one run, task `01a2c765-f282-7ad3-af86-26207443016c`; mended by `light/mend_body.py` | 5,350 |
| club | solid in Blender, no credits, `light/make_club.py` | 375 |

```
npx @gltf-transform/cli copy raw/raw.glb raw/dec.glb
blender -b --factory-startup --python-exit-code 1 -P light/mend_body.py -- raw/dec.glb first.glb <views>
blender -b --factory-startup --python-exit-code 1 -P light/mend_body.py -- first.glb mended.glb ends=raw/dec.glb
python3 -I ../../barbarians/units/tune.py mended.glb body-high.glb skin=165 metal=120
blender -b --factory-startup --python-exit-code 1 -P ../../dwarves/hero-bodies/make_light.py -- body-high.glb <out> body 5350 .69 \
  from=.79 blue=keep near=.0 unwrap=45 hands=1.35 more=0,.33,.05,1.7
```

`mend_body.py`: amber eyes, the blue of the cloth, a crack and false wounds in the tunic, the lining of the shoulder flaps, the marks under his arms, and the creases of
the hide out of the approved views. It needs 3.8 GB and one to five minutes.

Last, `light/skin.py` on `ogre.blend` of `rig/body` v003 (T709): the game dyes what is clearly blue, and his slate skin was. It makes the skin a darker violet
slate below what is dyed, and the club brown: `rig/body` v004, whose `T_Ogre_color.png` goes to `SourceArt/Ogre` before `import_light_unit.py`.

Rig and clips, with the kit of the Humans (`KIT_UNITS=<repository>/art/models/orcs`): `join.py`, `rig.py`, `make_clips.py`, `export.py`,
`verify.py -- ogre ...`, from `art/models/humans/kit`. His measures are in `rig/unit.py`, his keys in `animation/keys.py`, both started from the Giant (T674):
he holds the club in the left hand, so the captured blow is mirrored. In the game he is 1.45 times as large, 2.6 m (`unreal/units/ogre.json`).
No effect of his own: WBC2 shows none for his blow (`reverse-engineering/notes/effects.md`) and he casts no spell.
