"""Write world.json, the plan of the larger Etheria: python3 plan.py. Edit the plan here; points are pixels of the flat WBC2 map."""
import json
from pathlib import Path

# realm: (race, climate, what the land is like, old provinces)
REALMS = {
    "undead": ("Undead", "snow", "Dead white plains and frozen rivers round Bane's Citadel.", [1, 2, 3, 12, 14]),
    "frost-tribes": ("Barbarians", "taiga", "Cold steppe and dark pines behind the mountains.", [0]),
    "high-elves": ("High Elves", "golden", "Bright woods, golden trees among the green, up to the isle of the Moon King.", [13, 15, 25, 26, 27, 41]),
    "minotaurs": ("Minotaurs", "horn", "Ochre highland, dry grass and red earth trampled by herds.", [4, 5, 6, 7, 16]),
    "white-mountains": (None, "alpine", "The roof of Etheria.", [28]),
    "dark-dwarves": ("Dark Dwarves", "coal", "Strip-mined, black with coal and slag.", [9, 10, 11, 23, 24]),
    "fey": ("Fey", "feywild", "Woods in colours no other land has, wet and full of light; the great isle and the broken isles south of it.", [20, 22, 37, 50]),
    "barbarians": ("Barbarians", "savanna", "Dry grass, thorn and red earth round Daros.", [35, 36, 48, 65]),
    "burning-lands": ("Barbarians", "desert", "Desert behind the western mountains.", [8, 66]),
    "dark-elves": ("Dark Elves", "dusk", "Dim violet moor and black woods round a deep green heart; the sun hardly comes through.", [21, 38, 39, 40]),
    "wood-elves": ("Wood Elves", "greenwood", "Old deep forest and clear rivers.", [32, 33, 42]),
    "humans": ("Humans", "farm", "Mild green fields, the best farmland of Etheria.", [18, 19, 43, 44, 54, 55, 56, 57, 58, 61]),
    "orcs": ("Orcs", "badland", "Dust, bare hills and burnt grass on both sides of The Wall.", [17, 29, 30, 31, 45, 49]),
    "dwarves": ("Dwarves", "moor", "Heather and grey rock over the old halls.", [34, 47, 52, 53, 59, 60, 62, 63]),
    "jungle": (None, "jungle", "Hot wet forest at the mouth of the Maethel.", [64]),
    "plague": ("Undead", "swamp", "Fever swamps of Lord Antharg.", [46]),
    "daemons": ("Daemons", "burnt", "Charred ground, lava and poisoned marsh round the Black Portal.", [51]),
}
# Provinces of WBC2 whose climate is not that of their realm: the green heart of the isle of the Dark Elves.
CLIMATES = {21: "deepwood", 40: "deepwood"}
# New land in the inner sea and on its shores. "into" gives it to a province of WBC2.
LANDS = [
    ("frozen-shore", [[(570,160),(590,100),(645,75),(700,42),(780,36),(850,56),(930,44),(985,72),(975,110),(950,150),(880,145),(800,165),(700,155)]], None),
    ("silver-isles", [[(560,660),(615,645),(632,690),(600,725),(555,710)], [(760,635),(825,650),(845,705),(800,742),(752,700)], [(684,716),(728,704),(745,735),(700,746)], [(652,722),(674,716),(678,738),(655,742)]], None),
    ("dreaming-shore", [[(324,872),(361,887),(401,868),(444,872),(474,908),(480,958),(492,1002),(486,1050),(450,1088),(412,1084),(386,1041),(376,1002),(345,980),(361,942),(332,914)]], None),
    ("dusk-moor", [[(560,960),(620,975),(690,978),(730,985),(735,1030),(695,1064),(640,1056),(590,1082),(540,1060),(515,1015),(492,960),(505,900),(535,890),(555,930)]], None),
    ("southern-savanna", [[(150,1370),(260,1340),(330,1280),(400,1205),(440,1245),(425,1310),(450,1370),(410,1440),(340,1470),(290,1530),(200,1545),(120,1510),(60,1490),(100,1430)]], None),
    ("ashlands", [[(470,1450),(520,1385),(570,1378),(600,1425),(622,1370),(645,1335),(700,1348),(745,1400),(775,1460),(850,1505),(845,1570),(780,1615),(715,1625),(690,1585),(650,1630),(600,1610),(520,1635),(460,1580),(440,1510)]], None),
    ("anvil-coast", [[(870,1400),(940,1385),(1000,1325),(1045,1350),(1075,1330),(1115,1400),(1105,1480),(1030,1540),(950,1530),(890,1480)]], None),
    ("golden-shore", [[(830,970),(795,985),(775,1040),(800,1100),(850,1118),(885,1085),(860,1040),(845,1005)]], None),
    ("fever-coast", [[(1235,1280),(1172,1335),(1155,1400),(1180,1470),(1240,1520),(1330,1530),(1410,1535),(1340,1420),(1300,1360),(1260,1300)]], None),
    ("wisp-isles", [[(548,1226),(590,1216),(616,1246),(580,1270)], [(642,1178),(684,1172),(694,1214),(654,1224)], [(630,1240),(657,1234),(662,1264),(635,1268)]], None),
    ("thunder-head", [[(1285,60),(1330,30),(1400,38),(1450,60),(1450,130),(1400,150),(1330,140),(1290,110)]], 7),
    ("twilight", [[(318,778),(365,772),(388,805),(370,838),(322,828)]], 20),
    ("zhur", [[(870,1130),(890,1095),(940,1100),(965,1140),(945,1180),(895,1175)]], 47),
]
# name, new land or the old province it is taken from, place, realm, climate if not that of the realm, idea
PROVINCES = [
    ("Shiverbay", "frozen-shore", (640,100), "undead", None, "Dead fleets locked in the ice, with loot to dig out."),
    ("Hollow Barrows", "frozen-shore", (780,70), "undead", None, "Tombs wake at intervals until all are closed."),
    ("Throne of Winter", "frozen-shore", (915,75), "undead", None, "Bane's oldest fortress; end of the northern campaign."),
    ("The White Silence", 1, (590,215), "undead", None, "Survive the storm with little gold on the map."),
    ("Bone Fields", 14, (755,370), "undead", None, "Every battle here leaves dead that rise again."),
    ("Mammoth Steppe", 0, (110,260), "frost-tribes", None, "Open tundra against riders."),
    ("Greypine Taiga", 0, (420,215), "frost-tribes", None, "Dense wood, many ambushes, few roads."),
    ("Wolfmark", 0, (200,480), "frost-tribes", None, "Meeting place of the northern clans."),
    ("Glasswater", "silver-isles", (595,685), "high-elves", None, "Narrow channels: one landing to hold."),
    ("Aurora Isle", "silver-isles", (800,690), "high-elves", None, "Magic crystals in the open: a race for the mines."),
    ("Pearl Isles", "silver-isles", (715,724), "high-elves", None, "Treasure stage for the hero."),
    ("Silver Mere", 27, (960,620), "high-elves", None, "Ruined palaces, each with a guard and a gift."),
    ("Giant's Table", 16, (1080,430), "minotaurs", None, "A plateau with an ancient Titan asleep on it."),
    ("Bloodhorn Plain", 16, (1290,340), "minotaurs", None, "Three weak herds or one strong: choose whom to fight."),
    ("Thunder Coast", 7, (1430,120), "minotaurs", None, "Cliffs, storms and two small beaches."),
    ("Titan's Stair", 28, (1170,500), "white-mountains", None, "The highest pass of Etheria, fought step by step."),
    ("Eagle Crags", 11, (470,300), "dark-dwarves", "alpine", "Flying units decide it."),
    ("Coalmarch", 23, (395,680), "dark-dwarves", None, "Mines that never stop: break them before the machines are ready."),
    ("Glimmerwood", "dreaming-shore", (415,910), "fey", None, "The wood changes its paths during the battle."),
    ("Moonwell Shore", "dreaming-shore", (395,985), "fey", None, "Hold three wells at the same time."),
    ("Queen's Bower", "dreaming-shore", (440,1045), "fey", None, "The court of the Fey, hidden in the oldest wood; end of the western campaign."),
    ("Raven Moor", "dusk-moor", (525,950), "dark-elves", None, "Sight is short; scouts win."),
    ("Nightmire", "dusk-moor", (580,1050), "dark-elves", "swamp", "Swamp slows everyone except those who live there."),
    ("Widow's Bay", "dusk-moor", (675,1030), "dark-elves", None, "Spiders by night, traders by day."),
    ("Dry River", 35, (415,1195), "barbarians", None, "The river bed is the road and the trap."),
    ("Lionmane", "southern-savanna", (380,1370), "barbarians", None, "Fast riders and wild herds."),
    ("Oasis of Samar", "southern-savanna", (265,1440), "barbarians", None, "One oasis feeds the whole map: hold it."),
    ("Cape of Spears", "southern-savanna", (150,1490), "barbarians", None, "Last camp before the southern sea."),
    ("Sea of Dunes", 8, (90,560), "burning-lands", None, "Mines far apart; whoever stands still loses."),
    ("Emerald Canopy", 42, (985,725), "wood-elves", None, "Forest that hides whole armies."),
    ("King's Wood", 58, (925,905), "humans", None, "Escort the hunt of the king home."),
    ("Goldgrass", "golden-shore", (815,1045), "humans", None, "Rich farms, no natural defence."),
    ("Temple Valley", 34, (1045,1120), "humans", None, "Small kingdoms at war: win allies first."),
    ("Dragon's Roost", 17, (1350,585), "orcs", None, "A Dragon to beat or to win over."),
    ("Eastmarch", 30, (1340,690), "orcs", None, "Gate of the east, right behind the hills."),
    ("Riders' Road", 31, (1440,770), "orcs", None, "Stop a convoy on the plain."),
    ("Shattered Hills", 49, (1290,1165), "orcs", None, "Goblin tunnels under every hill."),
    ("Broken Columns", 62, (965,1330), "dwarves", None, "Fallen empire; an item for the hero in the ruins."),
    ("Stonewake", "anvil-coast", (945,1465), "dwarves", None, "A lost Dwarven port to take back."),
    ("Anvil Cape", "anvil-coast", (1055,1430), "dwarves", None, "Forges on the cliff: siege machines rule."),
    ("Rotwood", 64, (1065,1200), "jungle", None, "Plague spreads out of Antharg's lands."),
    ("Mirefen", "fever-coast", (1205,1400), "plague", None, "Islands of mud joined by fords."),
    ("Sunken March", "fever-coast", (1280,1480), "plague", None, "The tide opens and shuts the paths."),
    ("Fever Marsh", 46, (1420,1410), "plague", None, "Heal your army or lose it."),
    ("Wisp Isles", "wisp-isles", (585,1243), "fey", None, "Lights lead ships onto the rocks; opens the sea route to the Daemons."),
    ("Cinder Fields", "ashlands", (530,1450), "daemons", None, "Black ground without trees or cover."),
    ("Mount Vhar", "ashlands", (630,1530), "daemons", None, "Battle on the slopes while the mountain burns."),
    ("Black Glass Coast", "ashlands", (790,1540), "daemons", None, "Forges fed by lava."),
    ("Serpent Delta", "ashlands", (495,1570), "daemons", "swamp", "Poisoned marsh; the Daemons do not feel it."),
    ("Daemon's Gate", "ashlands", (720,1600), "daemons", None, "The other side of the Black Portal; the last stage."),
]
CHAINS = [(0.55, 34, [(690,60),(780,45),(870,55),(930,45)]), (0.45, 22, [(545,960),(590,1010),(650,1035),(700,1030)]), (0.7, 36, [(540,1500),(620,1535),(720,1530),(800,1555)]),
          (0.7, 34, [(925,1450),(990,1430),(1060,1470)]), (0.4, 24, [(210,1430),(300,1410),(385,1345)]), (0.35, 18, [(380,925),(415,950)]),
          (0.45, 22, [(1060,340),(1110,390),(1170,380)]), (0.3, 16, [(790,680),(810,705)]), (0.35, 20, [(1230,1420),(1290,1450)]), (0.35, 20, [(1010,1085),(1060,1060),(1110,1080)]),
          (0.4, 22, [(820,205),(850,280),(870,350)]), (0.3, 18, [(300,1205),(350,1190)])]
VOLCANOES = [((640,1535), 105, 4.2), ((770,1500), 55, 2.3), ((520,1475), 40, 1.6)]
LAKES = [[(429,985),(446,980),(451,1002),(434,1007)], [(270,1435),(290,1430),(292,1448),(272,1450)], [(1130,330),(1165,320),(1175,345),(1140,355)], [(560,1040),(585,1030),(592,1055),(568,1062)],
         [(1225,1390),(1250,1385),(1252,1415),(1230,1418)], [(1290,1480),(1315,1478),(1315,1500),(1295,1503)], [(770,90),(800,85),(805,108),(778,110)], [(500,1555),(520,1548),(525,1570),(505,1575)],
         [(930,600),(960,592),(968,615),(940,622)], [(1040,1150),(1062,1146),(1064,1165),(1044,1168)], [(1450,850),(1475,845),(1478,880),(1455,885)], [(150,1000),(165,995),(168,1012),(152,1015)]]
WOODS = [[(595, 898), (647, 887), (689, 909), (684, 964), (632, 980), (590, 958)], [(684, 942), (741, 925), (769, 975), (732, 1013), (689, 997)], [(618, 975), (675, 986), (670, 1030), (614, 1019)], [(524, 573), (581, 557), (609, 595), (562, 617), (524, 606)],
         [(647, 478), (722, 448), (769, 466), (769, 529), (684, 540)], [(817, 484), (873, 478), (887, 535), (826, 546)], [(736, 546), (812, 535), (835, 573), (769, 562)], [(901, 562), (958, 546), (972, 606), (920, 617)],
         [(547, 661), (599, 645), (618, 683), (590, 705), (552, 705)], [(656, 661), (708, 672), (722, 705), (684, 705)], [(741, 672), (798, 661), (812, 749), (779, 727)],
         [(375,898),(439,892),(460,925),(448,964),(391,953)], [(401,1002),(467,980),(477,1024),(444,1074),(410,1057)], [(562,535),(618,518),(647,546),(632,590),(581,601)], [(684,529),(750,524),(760,562),(703,575)],
         [(769,454),(817,466),(821,518),(783,529)], [(864,529),(920,518),(930,584),(887,584)], [(949,562),(1005,573),(996,628),(953,617)], [(741,639),(779,628),(812,683),(802,733),(769,705)], [(661,628),(684,612),(689,661),(665,672)],
         [(916,623),(968,612),(1034,628),(1024,672),(949,678),(916,661)], [(1019,694),(1071,672),(1119,705),(1100,760),(1034,766)], [(939,744),(1015,738),(1024,793),(958,799)], [(1062,623),(1147,628),(1137,678),(1076,667)],
         [(909,694),(944,689),(949,744),(916,749)], [(699,804),(741,793),(722,865),(684,881),(665,859)],
         [(320,785),(355,780),(365,820),(330,822)],
         [(500,910),(530,900),(545,945),(520,1000),(505,960)], [(620,985),(690,990),(715,1010),(660,1010)], [(600,1060),(660,1050),(650,1070),(600,1095)],
         [(940,700),(1000,690),(1030,735),(960,755),(920,740)], [(1000,640),(1060,650),(1050,680),(1005,670)], [(390,190),(420,175),(430,260),(385,300),(370,240)], [(330,390),(390,370),(380,430),(320,440)],
         [(90,330),(150,320),(160,390),(100,400)], [(1180,1360),(1220,1345),(1215,1380),(1175,1390)], [(1250,1470),(1280,1500),(1230,1500)], [(1350,1300),(1400,1290),(1410,1350),(1360,1360)],
         [(790,1010),(825,1000),(820,1025),(792,1035)], [(1020,1130),(1080,1090),(1090,1125),(1050,1140)], [(870,625),(905,600),(920,640),(885,665)], [(665,635),(690,615),(690,640),(670,665)],
         [(960,1480),(1000,1475),(1010,1510),(965,1515)], [(330,1375),(355,1365),(355,1395),(332,1400)], [(690,870),(730,870),(735,905),(690,900)], [(575,655),(605,655),(600,675),(575,680)],
         [(588,1226),(602,1240),(584,1258),(566,1242)], [(655,1184),(680,1180),(685,1210),(660,1216)]]
RIVERS = [[(1120,690),(1040,703),(985,688),(930,668),(885,700),(850,722)], [(250,1300),(300,1370),(330,1420),(395,1435),(440,1425)], [(600,1480),(545,1530),(500,1555),(425,1565)], [(505,1552),(492,1600),(480,1660)],
          [(985,1340),(940,1400),(905,1440),(850,1470)], [(650,1010),(600,1040),(545,1062),(490,1090)], [(1330,700),(1420,735),(1480,720),(1560,728)], [(165,900),(100,935),(50,925),(-20,950)],
          [(1400,1350),(1320,1420),(1250,1440),(1150,1452)], [(930,950),(880,1000),(830,1015),(760,1035)], [(870,1190),(930,1230),(900,1290),(850,1300)]]
# Isles of WBC2 that are moved, in pixels east and south: the Dragon's Maze lies closer to the isle of the Fey.
MOVES = {50: (-8, -22)}
SEA_ROUTES = [("Glasswater", "Rhyllmyr"), ("Glasswater", "Lunarion"), ("Pearl Isles", "Lunarion"), ("Pearl Isles", "Aurora Isle"), ("Aurora Isle", "Silvermyr"), ("Pearl Isles", "Yrm"),
              ("Raven Moor", "Glimmerwood"), ("Twilight Isle", "Firewoods"), ("Widow's Bay", "Goldgrass"), ("Wisp Isles", "Dragon's Maze"), ("Wisp Isles", "Nightmire"), ("Queen's Bower", "Dragon's Maze"),
              ("Wisp Isles", "Sundered Isle"), ("Lionmane", "Cinder Fields"), ("Black Glass Coast", "Stonewake"), ("Anvil Cape", "Mirefen"), ("Zhur", "The Borderlands"),
              # Isles whose shores nearly touch on the picture: a crossing, not a border.
              ("Glasswater", "Pearl Isles"), ("Lunarion", "Aurora Isle"), ("Queen's Bower", "Northern Diraq"),
              # Crossings of WBC2 that are still there.
              ("Twilight Isle", "Yrm"), ("Rhyllmyr", "Lunarion"), ("Solhaven", "Lunarion"), ("Solhaven", "Silvermyr"), ("Silvermyr", "Bay of Storms"), ("Guardia", "Selentia"),
              ("Diraqine Empire", "Dragon's Maze"), ("Dragon's Maze", "Malbec"), ("Sundered Isle", "Malbec"), ("Sundered Isle", "Doomwood"), ("Zhur", "Malbec")]


def main():
    plan = {
        "format": "etheria-expansion", "version": 2, "status": "proposal",
        "about": "Written by plan.py. WBC2's map grows inside its own mountains. Points are pixels of the flat WBC2 map; stretch.py puts them on the world.",
        "realms": [{"id": key, "race": race, "climate": climate, "about": about, "provinces": old} for key, (race, climate, about, old) in REALMS.items()],
        "climates": [{"province": number, "climate": climate} for number, climate in CLIMATES.items()],
        "lands": [{"id": key, "coast": coast, **({} if into is None else {"into": into})} for key, coast, into in LANDS],
        "provinces": [{"name": name, **({"from": where} if isinstance(where, int) else {"land": where}), "at": at, "realm": realm,
                       **({"climate": climate} if climate else {}), "idea": idea} for name, where, at, realm, climate, idea in PROVINCES],
        "chains": [{"height": height, "width": width, "line": line} for height, width, line in CHAINS],
        "volcanoes": [{"at": at, "radius": radius, "height": height} for at, radius, height in VOLCANOES],
        "lakes": LAKES, "rivers": RIVERS, "moves": [{"province": number, "by": by} for number, by in MOVES.items()], "woods": WOODS, "sea_routes": SEA_ROUTES,
    }
    given = sorted(number for realm in plan["realms"] for number in realm["provinces"])
    assert given == list(range(67)), "every old province belongs to one realm"
    lines = ["{"]
    for key, value in plan.items():
        end = "" if key == "sea_routes" else ","
        if isinstance(value, list):
            lines += [f'  "{key}": [', ",\n".join("    " + json.dumps(item) for item in value), "  ]" + end]
        else:
            lines.append(f'  "{key}": {json.dumps(value)}{end}')
    Path(__file__).with_name("world.json").write_text("\n".join(lines + ["}"]) + "\n")
    print(67 + len(PROVINCES), "provinces")


if __name__ == "__main__":
    main()
