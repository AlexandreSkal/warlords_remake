#!/usr/bin/env python3
"""Start the reference board of every race with what this machine has of WBC2 and AoE2 (T602).

    python3 art/pipeline/tools/seed_race_references.py [<race> ...]

Writes content/art/<race>/reference.json, shown at /races/<race>/reference. A board that exists keeps its texts, links,
proofs, approval and every picture: only missing pictures of the games are added at the end. The faces of WBC2 were
sorted by eye, the game does not tie them to a race.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
FACES = {  # race: files of xcr/HeroFaces
    "dwarves": ["Dwarf", 0, 14, 27, 30, 31, 32, 33], "dark-dwarves": ["DarkDwarf", 31], "humans": ["Human", 8, 15, 21, 22, 24],
    "barbarians": ["Barbarian", "Barbarianr", 2, 3, 25, 29], "high-elves": ["HighElf", 5, 12, 20], "wood-elves": ["WoodElf", 9, 13, 38],
    "dark-elves": ["DarkElf", 6, 11, 16, 19], "fey": ["Faery", 26, 36], "orcs": ["Orc", 7, 17, 42], "minotaurs": ["Minotaur", 10, 41],
    "undead": ["Undead", 4, 18, 37, 39, 40], "daemons": ["Daemon", 28, 34, 35],
}
UNITS = {  # race: people and beings that show its look; no machines, no animals
    "dwarves": "dwarf-infantry dwarf-berserker dwarf-crossbow dwarf-lord dwarf-runner dwarven-smith runelord titan-dwarf",
    "dark-dwarves": "engineer bronze-golem stone-golem titan-d-dwarf", "humans": "peasant pikeman knight knight-lord squire mercenary white-mage red-mage black-mage",
    "barbarians": "barbarian reaver rider thrall titan-barbarian", "high-elves": "longbow moonguard mystic iceguard dragon-knight titan-high-elf",
    "wood-elves": "forestguard gladewarden woodrider druid dryad titan-wood-elf", "dark-elves": "dark-infantry dark-archer dark-rider assassin blackguard sorceror titan-dark-elf",
    "fey": "sylph pixie spriggan banshee oakman titan-fey", "orcs": "orc goblin goblin-shaman gobshooter kobold ogre troll wolfrider titan-orc",
    "minotaurs": "minotaur-king titan-minotaur", "undead": "skeleton zombie wight vampire liche doom-knight slayer-knight titan-undead",
    "daemons": "daemon-queen quasit summoner nightmare titan-daemon",
}
AOE2 = {"barbarians": [(38, "Berserk"), (47, "Woad Raider"), (475, "Elite Woad Raider"), (46, "Throwing Axeman"), (50, "Huskarl"), (105, "Tarkan"), (433, "Xianbei Raider")]}


def pictures(race):
    for face in FACES[race]:
        name = f"HeroPic{face}" if isinstance(face, int) else face
        yield {"id": "wbc2-face-" + name.lower(), "group": "WBC2, portraits", "name": f"Hero portrait {face}" if isinstance(face, int) else f"{face.removesuffix('r')} picture",
               "file": f"extracted/xcr/HeroFaces/{name}.bmp", "take": ""}
    for unit in UNITS[race].split():
        if race == "fey" and unit == "pixie":
            continue
        yield {"id": "wbc2-" + unit, "group": "WBC2, units", "name": unit.replace("-", " ").capitalize(), "file": f"extracted/reference-sheets/{race}/{unit}-portrait.png", "take": ""}
    for number, name in AOE2.get(race, []):
        yield {"id": f"aoe2-{number}", "group": "Age of Empires II", "name": name, "file": f"extracted/aoe2/icons/units/{number}.png", "take": ""}


for race in sys.argv[1:] or FACES:
    path = ROOT / "content/art" / race / "reference.json"
    board = json.loads(path.read_text()) if path.exists() else {
        "format": "warlords-race-reference", "version": 1, "race": race, "background": "", "prompt": "", "images": [], "links": [], "proofs": []}
    known = {entry["id"] for entry in board["images"]}
    board["images"] += [entry for entry in pictures(race) if entry["id"] not in known]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(board, indent=2, ensure_ascii=False) + "\n")
    print(race, len(board["images"]), "pictures")
