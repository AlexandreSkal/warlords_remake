"""The Quarry of level 2 coming back by itself (T455): its own hours, on the code of level 3.

Two carts, two ladders, two signs and six kegs. The first cart lay upside down, the second on its side: it gets on three
wheels, stands empty half restored, and is filled out of the last rubble while that drains.
"""
from coming_back import FOOT
import coming_back_level as three

one = three.one  # the return of level 1, for the export to Unreal


class Return(three.Return):
    HIGH, SUNK = 3.9, 3.25
    CARTS = 1, 2
    STAND = {1: (.335, .400), 2: (.362, .425)}
    LEVEL = {2: (.600, .636)}
    FILL = {2: (.690, .845), 1: (.872, .905)}
    FULL = 2, 1
    LADDER = {1: (.478, .528), 2: (.448, .500)}
    SIGN = {1: ((.418, .468), (.580, .610)), 2: ((.436, .492), (.590, .620))}
    SIGNS = {1: FOOT, 2: (3.72, -2.12, 0)}
