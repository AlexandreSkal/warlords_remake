#!/usr/bin/env python3
"""Put the proofs of draw.sh on the reference page of a race (T602): add.py <race> <work folder>

They replace the proofs that are there. Each one keeps the hash of the prompt, so the page says when the text changed.
The pictures go to ~/Projects/warlords-media/references/<race>/, outside git.
"""
import hashlib
import json
import pathlib
import subprocess
import sys

race, work = sys.argv[1], pathlib.Path(sys.argv[2])
here = pathlib.Path(__file__).resolve().parent
path = here.parents[3] / "content/art" / race / "reference.json"
media = pathlib.Path.home() / "Projects/warlords-media/references" / race
media.mkdir(parents=True, exist_ok=True)
board = json.loads(path.read_text())
prompt = hashlib.sha256(board["prompt"].encode()).hexdigest()
proofs = []
for line in (here / "proofs.tsv").read_text().splitlines():
    kind, name, _ = line.split("\t")
    source = work / kind / "out.png"
    if not source.exists():
        sys.exit(f"missing {source}")
    if board["prompt"] not in (work / kind / "prompt.txt").read_text():
        sys.exit(f"{source} was drawn with another prompt")
    name_on_disk = f"proof-{kind}-{prompt[:8]}"
    subprocess.run(["magick", source, "-quality", "88", media / f"{name_on_disk}.webp"], check=True)
    proofs.append({"id": f"proof-{kind}", "name": name, "file": f"media/references/{race}/{name_on_disk}.webp", "prompt": prompt})
board["proofs"] = proofs
path.write_text(json.dumps(board, indent=2, ensure_ascii=False) + "\n")
print(race, len(proofs), "proofs")
