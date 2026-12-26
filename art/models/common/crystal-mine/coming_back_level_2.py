"""The Crystal Mine of level 2 coming back by itself (T458): the mine of level 3 without its red cart and crystals.

Hours and ways are those of coming_back_level.py, so what the levels share moves alike.
"""
import coming_back_level as three
from coming_back_level import ORANGE, VIOLET


class Return(three.Return):
    COLOURS = VIOLET, ORANGE
