"""The climates of Etheria, one or more for each civilization. Order matters: maps keep a climate by its place in CLIMATES.

ground: main, second and valley colour. rock: colour of steep rock. snow: height where snow starts. pale: snow on flat ground, 0 to 1.
trees: how many trees stand outside the woods. leaves: how the trees are shared between the kinds of LEAVES.
"""
LEAVES = ("round", "conifer", "palm", "violet", "dusk", "gold", "dead", "yellow")

TABLE = {
    #             main             second           valley           rock             snow pale trees leaves
    "snow":      ((150, 156, 160), (118, 124, 128), (128, 140, 150), (98, 104, 116),  0.0, 0.95, 0.05, dict(conifer=.7, dead=.3)),
    "taiga":     ((112, 112, 82),  (140, 134, 104), (78, 92, 62),    (112, 110, 106), 0.7, 0.42, 0.45, dict(conifer=1)),
    "golden":    ((104, 130, 66),  (142, 150, 80),  (76, 112, 60),   (146, 146, 142), 1.1, 0.00, 1.00, dict(yellow=.17, round=.68, conifer=.15)),
    "horn":      ((164, 130, 70),  (146, 96, 58),   (124, 122, 60),  (150, 98, 66),   2.2, 0.00, 0.12, dict(gold=.6, round=.4)),
    "alpine":    ((104, 108, 78),  (128, 126, 104), (78, 94, 58),    (124, 122, 122), 0.5, 0.35, 0.35, dict(conifer=1)),
    "coal":      ((84, 78, 70),    (62, 58, 56),    (92, 88, 62),    (70, 66, 66),    1.5, 0.00, 0.14, dict(conifer=.6, dead=.4)),
    "feywild":   ((70, 122, 100),  (134, 98, 150),  (46, 116, 112),  (126, 112, 142), 2.6, 0.00, 1.00, dict(violet=.8, round=.2)),
    "savanna":   ((178, 144, 78),  (162, 104, 62),  (128, 122, 62),  (158, 100, 66),  3.2, 0.00, 0.10, dict(gold=.5, round=.4, palm=.1)),
    "desert":    ((200, 162, 108), (176, 126, 82),  (170, 142, 88),  (156, 104, 70),  3.4, 0.00, 0.00, dict(palm=1)),
    "dusk":      ((74, 74, 78),    (96, 82, 100),   (54, 66, 62),    (84, 76, 92),    2.2, 0.00, 0.55, dict(dusk=.75, conifer=.25)),
    "deepwood":  ((54, 76, 48),    (70, 82, 60),    (42, 68, 44),    (84, 82, 86),    2.2, 0.00, 1.00, dict(round=.75, conifer=.15, dusk=.1)),
    "greenwood": ((60, 92, 42),    (88, 110, 52),   (42, 78, 40),    (108, 108, 92),  2.4, 0.00, 1.00, dict(round=.8, conifer=.2)),
    "farm":      ((112, 132, 56),  (156, 148, 74),  (78, 112, 48),   (128, 120, 104), 2.1, 0.00, 0.28, dict(round=1)),
    "badland":   ((158, 126, 88),  (134, 90, 62),   (124, 116, 70),  (144, 92, 66),   2.8, 0.00, 0.07, dict(gold=.5, dead=.5)),
    "moor":      ((102, 108, 72),  (124, 98, 92),   (74, 92, 54),    (116, 114, 112), 1.5, 0.00, 0.20, dict(conifer=.7, round=.3)),
    "jungle":    ((50, 82, 34),    (92, 112, 46),   (36, 70, 34),    (104, 98, 78),   3.4, 0.00, 1.00, dict(palm=.6, round=.4)),
    "swamp":     ((78, 86, 48),    (56, 62, 40),    (62, 84, 58),    (86, 84, 70),    3.2, 0.00, 0.50, dict(round=.35, dead=.4, dusk=.25)),
    "burnt":     ((58, 50, 47),    (82, 62, 52),    (44, 40, 40),    (62, 50, 48),    9.0, 0.00, 0.10, dict(dead=1)),
}
CLIMATES = tuple(TABLE)

# The map in tiles (T716) has two plants more, for its swamps; how these stand there.
PLANTS = (*LEAVES, "mangrove", "reed")
BOG = dict(mangrove=.62, dead=.38)
