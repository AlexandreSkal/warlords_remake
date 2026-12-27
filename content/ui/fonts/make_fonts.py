#!/usr/bin/env python3
"""Puts the lining figures of Alegreya in the place of the old-style ones: Slate has no OpenType features.

python3 content/ui/fonts/make_fonts.py <folder with the fonts of github.com/google/fonts, ofl/alegreya*>
The changed fonts carry the name "Warlords", as the Open Font License asks where a name is reserved.
"""
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

for name in ("AlegreyaSans-Medium", "AlegreyaSans-Bold", "AlegreyaSC-Bold"):
    font = TTFont(Path(sys.argv[1]) / f"{name}.ttf", recalcTimestamp=False)
    lining, table = {}, font["GSUB"].table
    for record in table.FeatureList.FeatureRecord:
        if record.FeatureTag == "lnum":
            for index in record.Feature.LookupListIndex:
                for part in table.LookupList.Lookup[index].SubTable:
                    lining.update(getattr(getattr(part, "ExtSubTable", part), "mapping", {}))
    for cmap in font["cmap"].tables:
        if cmap.isUnicode():
            for code in range(ord("0"), ord("9") + 1):
                cmap.cmap[code] = lining.get(cmap.cmap[code], cmap.cmap[code])
    for record in font["name"].names:
        if record.nameID in (1, 3, 4, 6, 16):
            text = record.toUnicode()
            record.string = text.replace("Alegreya", "Warlords")
    font.save(Path(__file__).parent / f"{name.replace('Alegreya', 'Warlords')}.ttf")
