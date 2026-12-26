"""Give the pieces of a level the places on the picture that its approved model uses (T456). Plain Python, a few seconds.

    python3 align_places.py <places-N.pickle> <dir with the light models> <level>

The Armory's (../armory/align_places.py), which says why: `make_light.py ... places` packs differently at every run.
Run it once on every new pickle.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "armory"))
from align_places import main

path, models, level = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
names = {3: "light", 1: "stage-1", 2: "stage-2"} if level == 1 else {3: f"level-{level}-light"}
main(path, {stage: models / f"eyrie-{name}.glb" for stage, name in names.items()})
