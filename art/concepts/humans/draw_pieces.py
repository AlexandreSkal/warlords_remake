#!/usr/bin/env python3
"""Concept, body, horse and gear of the riders, the Pegasus and the Hero of the Humans, with Codex (T607).

    python3 draw_pieces.py <folder of draw_option.sh> <work folder> [unit ...]

A picture that is there is kept, so a run can go on. Exit 75: image limit. The words come from <unit>/parts.txt."""
import re
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OPTIONS, WORK, *ONLY = sys.argv[1:]
OPTIONS, WORK = Path(OPTIONS).resolve(), Path(WORK).resolve()
PEASANT = HERE.parents[2] / "content/art/humans/peasant"
LIMIT = threading.Event()
HEAD = ("Use your image generation tool. Make exactly one SQUARE image, at the largest size the tool allows, and save the full size original in the current folder as out.png. "
        "Look at it; if the direction or a part is wrong, make it once more. Do nothing else.\n")
TAIL = ("\nOrthographic look, camera at chest height, the whole subject with margin, one subject only. Plain pure white background, no floor, no shadow, no text, soft neutral even light. "
        "Photographed realism, worn materials, calm surfaces: no crackle, speckle or mottled pattern. Blue is a worn medium blue #2F5FA8.")


def rider(unit, p, shield):
    man, horse = p["PARTS"].split("HORSE:")
    man = ". ".join(w for w in re.split(r"[.;] ", man.replace("RIDER:", "").strip().rstrip(".")) if "shield" not in w.lower() and "sword" not in w.lower()) + "."
    man += " NO SHIELD and NO WEAPON anywhere, not on the arm, not on the back, although the pictures may show one: both forearms and hands are bare of gear."
    v = [f"@{unit}/view-{i}.png" for i in range(3)]
    side = "He looks to the LEFT edge of the picture in exact profile"
    out = {
        "front": ([v[0], v[1]], f"SUBJECT: the master concept of a mounted unit of a dark, realistic strategy game: {p['SUBJECT']} Image 1 is the approved design from the front, image 2 the same from the game camera. Redraw EXACTLY this rider on this horse, sharper, "
                  f"with real detail, strict front at eye level, the horse standing square on four legs, the rider upright in the saddle. Nothing in his hands: they rest half open on his thighs; no sword, no shield, no lance. PARTS: {p['PARTS']}"),
        "rider-front": ([v[0], v[1], str(PEASANT / "concept/body/v001/body-tpose-front.png")], f"Body for a 3D game model: ONLY the RIDER of image 1, on foot, WITHOUT the horse, saddle, stirrups, sword and shield. Image 3 gives ONLY pose and framing. PARTS: {man} "
                        "T-POSE: standing, arms straight out to both sides at shoulder height, hands empty, open, flat, palms down, fingers together but outlined, thumb apart; legs apart with white between them, both feet whole. "
                        "What he wears on the shoulders hangs down straight behind him and does not hide arms or legs. Plume and helmet stay on. STRICT FRONT, symmetrical, about 7.5 heads tall, arm span 88 percent of the width."),
        "rider-left": (["rider-front", str(PEASANT / "views/body/v001/left.png")], f"Turnaround view for a 3D model of the exact person of image 1, same T-pose and size: head, belt, knees, soles at the same heights. Image 2 shows ONLY the camera direction. PARTS: {man} View from HIS LEFT side. {side}. "
                       "The near arm points straight at the camera and is seen end on. Legs together in profile."),
        "rider-back": (["rider-front", str(PEASANT / "views/body/v001/back.png"), v[2]], f"Turnaround view for a 3D model of the exact person of image 1, same T-pose and size. Image 2 shows ONLY the camera direction, image 3 the design from behind (leave out horse, sword and shield). PARTS: {man} View from exactly BEHIND, same outline as image 1, no face."),
        "horse-left": ([v[0], v[1], f"@{unit}/game.png"], f"Body for a 3D game model: ONLY the HORSE of image 1, WITHOUT rider, sword and shield, with its saddle, cloth and armour. Image 3 shows the same horse in the game from the side. PARTS: {horse.strip()} "
                       "It stands still and square on four straight legs, a clear gap of white between the legs, head up and level, mouth closed, tail hanging. Exact SIDE VIEW from its left: the head at the LEFT edge of the picture. The two front legs a little apart and the two hind legs a little apart, so that all four are seen."),
        "horse-front": (["horse-left", v[0]], f"Turnaround view for a 3D model of the exact horse of image 1, same pose and size, seen STRICTLY FROM THE FRONT: head towards the camera, symmetrical, white between the front legs. Image 2 shows the design from the front; leave out the rider and his gear. PARTS: {horse.strip()}"),
        "horse-back": (["horse-left", v[2]], f"Turnaround view for a 3D model of the exact horse of image 1, same pose and size, seen STRICTLY FROM BEHIND: rump and tail towards the camera, symmetrical, white between the hind legs. Image 2 shows the design from behind; leave out the rider and his gear. PARTS: {horse.strip()}"),
        "sword": ([v[0]], f"One piece of gear for a 3D game model: ONLY the sword of image 1, nobody holds it. {p['GEAR']} Exact flat side view, upright, point up, straight, whole, 88 percent of the height. Blade and grip a little thicker than in reality."),
    }
    if shield:
        out["shield"] = ([v[0]], "One piece of gear for a 3D game model: ONLY the shield of image 1, nobody holds it, its face flat to the camera, upright, whole, 85 percent of the height. A tall shield, face plain worn BLUE, no emblem, " + ("wide DULL WORN GOLD rim." if unit == "knight-lord" else "dark iron rim."))
        out["shield-back"] = (["shield"], "The exact shield of image 1 seen from BEHIND, same size and outline mirrored: bare old boards, the same rim, one leather strap for the forearm and one grip, iron rivets. No blue.")
    return out


def pegasus(unit, p, _):
    v = [f"@{unit}/view-{i}.png" for i in range(3)]
    pose = "He stands in the air as for a 3D model: body level, all four legs hanging straight down with white between them, head level, both wings spread wide, flat and level straight out to the sides, feathers closed. "
    return {
        "front": ([v[0], v[1], f"@{unit}/game.png"], f"The master concept of a flying beast of a dark, realistic strategy game: {p['SUBJECT']} Images 1 to 3 are the approved design. Redraw EXACTLY this animal, sharper. PARTS: {p['PARTS']} {pose}STRICT FRONT, symmetrical, both wing tips inside the frame."),
        "body-left": (["front", f"@{unit}/game.png"], f"Turnaround view for a 3D model of the exact animal of image 1, same pose and size. Image 2 shows its side in the game. PARTS: {p['PARTS']} {pose}Exact SIDE VIEW from his left: the head at the LEFT edge of the picture. The near wing points straight at the camera and is seen end on, thin."),
        "body-back": (["front", v[2]], f"Turnaround view for a 3D model of the exact animal of image 1, same pose and size, image 2 the design from behind. PARTS: {p['PARTS']} {pose}STRICTLY FROM BEHIND, symmetrical, both wing tips inside the frame."),
        "body-top": (["front", v[1]], f"The exact animal of image 1 seen STRAIGHT FROM ABOVE, head at the top of the picture. PARTS: {p['PARTS']} {pose}The two blue bands across the upper side of each wing are seen, both wing tips inside the frame."),
    }


def hero(unit, p, _):
    v = f"@{unit}/view-0.png"
    return {
        "sword": ([v], "One piece of gear for a 3D game model: ONLY the sword of image 1, nobody holds it: straight long sword, 1.1 m, plain blade, simple iron cross guard, leather grip, round iron pommel. Exact flat side view, upright, point up, whole, 88 percent of the height."),
        "standard": ([v], "One piece of gear for a 3D game model: ONLY the standard of image 1, nobody holds it: a brown wooden pole 2.9 m high with a carved wooden half ring open at the top like two horns, a cross bar below it, and hanging from the bar a tall narrow BLUE BANNER with a ragged hem and one large plain pale off-white LION standing on its hind legs. "
                     "Strict front, upright, the banner hangs flat and still in front of the pole, whole, 92 percent of the height. Pole a little thicker than in reality."),
        "standard-back": (["standard"], "The exact standard of image 1 seen from BEHIND, same size: the pole in front of the plain blue back of the banner, no lion."),
    }


UNITS = {"mercenary": (rider, False), "knight": (rider, True), "knight-lord": (rider, True), "pegasus": (pegasus, False), "human-hero": (hero, False)}


def run(unit, name, refs, text, folder, done):
    if (folder / f"{name}.png").exists() or LIMIT.is_set():
        return done[name].set()
    paths = []
    for r in refs:
        if r in done:
            done[r].wait()
            r = folder / f"{r}.png"
        elif r.startswith("@"):
            r = WORK / r[1:]
        if not Path(r).exists():
            print("MISSING", unit, name, r, flush=True)
            return done[name].set()
        paths.append(r)
    with SLOTS:
        if not LIMIT.is_set():
            d = folder / name
            d.mkdir(exist_ok=True)
            args = []
            for i, r in enumerate(paths, 1):
                shutil.copy(r, d / f"image-{i}.png")
                args += ["-i", f"image-{i}.png"]
            (d / "prompt.txt").write_text(HEAD + text + TAIL)
            with open(d / "prompt.txt") as f, open(d / "log.txt", "w") as log:
                try:
                    subprocess.run(["codex", "exec", "--skip-git-repo-check", "-s", "workspace-write", "-C", str(d), *args, "-"], stdin=f, stdout=log, stderr=log, timeout=900)
                except subprocess.TimeoutExpired:
                    pass
            if (d / "out.png").exists():
                shutil.copy(d / "out.png", folder / f"{name}.png")
                print("DRAWN", unit, name, flush=True)
            else:
                if any(w in (d / "log.txt").read_text() for w in ("usage_limit_reached", "hit your usage limit")):
                    LIMIT.set()
                print("FAILED", unit, name, flush=True)
    done[name].set()


SLOTS = threading.Semaphore(6)
jobs = []
for unit, (what, shield) in UNITS.items():
    if ONLY and unit not in ONLY:
        continue
    folder = WORK / unit
    folder.mkdir(parents=True, exist_ok=True)
    sheet = Image.open(OPTIONS / f"{unit}-a/sheet.png").convert("RGB")
    for i in range(3):
        part = sheet.crop((sheet.width * i // 3, 0, sheet.width * (i + 1) // 3, sheet.height))
        part.resize((part.width * 2, part.height * 2), Image.LANCZOS).save(folder / f"view-{i}.png")
    shutil.copy(OPTIONS / f"{unit}-a/in-game.png", folder / "game.png")
    p = dict(line.split(": ", 1) for line in (HERE / unit / "parts.txt").read_text().splitlines() if ": " in line)
    todo = what(unit, p, shield)
    done = {n: threading.Event() for n in todo}
    jobs += [(unit, n, refs, text, folder, done) for n, (refs, text) in todo.items()]
with ThreadPoolExecutor(len(jobs)) as pool:
    list(pool.map(lambda j: run(*j), jobs))
sys.exit(75 if LIMIT.is_set() else 0)
