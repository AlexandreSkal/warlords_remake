"""Encode a clean film and a synchronized diagnostic view from War.Lab frames."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import math
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

FPS = 15


def classify(contact, goal, distance):
    if contact:
        return "contact"
    if distance is None:
        return "warmup"
    if distance >= 20:
        return "moving"
    return "check" if goal else "idle"


def encode(folder):
    frames = defaultdict(list)
    for line in (folder / "ue.log").open(errors="replace"):
        if " LABFRAME " in line:
            frame, *data = line.split(" LABFRAME ", 1)[1].split()
            frames[int(frame)].append(list(map(float, data)))
    images = sorted(folder.glob("fight-*.png"))
    if not images or len(images) != len(frames):
        raise ValueError(f"{len(images)} screenshots, {len(frames)} samples")
    output = folder.parent / folder.name
    codec = ["-c:v", "libx264", "-threads", "4", "-crf", "16", "-preset", "veryfast",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    ff = ["ffmpeg", "-loglevel", "error", "-y", "-threads", "3"]
    subprocess.run(ff + ["-framerate", str(FPS), "-i", str(folder / "fight-%04d.png"),
                         *codec, str(output) + ".mp4"], check=True)
    with Image.open(images[0]) as im:
        w, h = im.size
    font = ImageFont.truetype("DejaVuSans.ttf", max(16, w // 80))
    history = {}
    with subprocess.Popen(ff + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                               "-r", str(FPS), "-i", "-", *codec, str(output) + "-debug.mp4"],
                          stdin=subprocess.PIPE) as film, output.with_suffix(".csv").open("w") as file:
        report = csv.writer(file)
        report.writerow(["frame", "contact", "moving", "check", "idle", "warmup"])
        for i, path in enumerate(images, 1):
            image = Image.open(path).convert("RGB")
            draw = ImageDraw.Draw(image, "RGBA")
            counts = Counter()
            if not frames[i]:
                raise ValueError(f"Missing sample {i}")
            for uid, side, a, b, x, y, radius, contact, target, tx, ty, route, *points in frames[i]:
                old = history.get((i - FPS, uid))
                history[i, uid] = a, b
                state = classify(contact, target or route, math.dist(old, (a, b)) if old else None)
                counts[state] += 1
                color = "#58cfff" if side == 1 else "#ff7560"
                r = radius
                draw.ellipse((x-r, y-r*.69, x+r, y+r*.69), outline=color, width=2)
                if target:
                    draw.line((x, y, tx, ty), (255, 225, 100, 155), 2)
                if route and points:
                    draw.line([x, y, *points], (100, 255, 195, 140), 2)
                    draw.ellipse((points[-2]-3, points[-1]-3, points[-2]+3, points[-1]+3), fill="#69ffca")
                if state == "check":
                    draw.ellipse((x-5, y-5, x+5, y+5), fill="#ff42d4")
            report.writerow([i, *(counts[k] for k in ("contact", "moving", "check", "idle", "warmup"))])
            draw.rectangle((0, 0, w, 42), fill=(10, 17, 29, 225))
            draw.text((18, 8), f"{folder.name.upper()}    {(i-1)/FPS:04.1f}s     Em alcance {counts['contact']}     Em movimento {counts['moving']}     Revisar {counts['check']}     Sem tarefa {counts['idle']}     Amostrando {counts['warmup']}", font=font)
            draw.rectangle((0, h-40, w, h), fill=(10, 17, 29, 225))
            for offset, label, color in [(18, "Anéis: equipes", "white"), (w*.22, "Alvo", "#ffe164"), (w*.35, "Rota", "#69ffca"), (w*.49, "Revisar: menos de 20 cm em 1 s com alvo ou rota", "#ff78dd")]:
                draw.text((offset, h-34), label, fill=color, font=font)
            film.stdin.write(image.tobytes())
        film.stdin.close()
        if film.wait():
            raise RuntimeError("Video encoding failed")


if __name__ == "__main__":
    encode(Path(sys.argv[1]).resolve())
