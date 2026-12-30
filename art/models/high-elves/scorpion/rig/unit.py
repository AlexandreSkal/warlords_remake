"""Measures of the Scorpion of the High Elves (T703): 3.2 m, a rack of 24 bolts at the front, wheels under it, two legs and a winch with a lever at the rear."""
U = dict(wbc2='ASSC', stands=1, sheets={}, name='Scorpion', slug='scorpion', height=1.5, view=4.4)
K = 3.2 / 3.6                                    # the numbers below are read from a drawing of the light model at 3.6 m; they count times K
LONG, WHEEL = 3.2, .305 * K
AXLE = (0, -1.02 * K, .305 * K)
at = lambda x, y, z: (x * K, y * K, z * K)
COLUMNS = [.49, .30, .10, -.10, -.32, -.51]      # x of the six columns of bolts, from its left
