"""One PDF for Gemini with the 25 steps: prompt and guide of each picture on its own page (T247).

    python3 make_pdf.py <out.pdf>

The prompts are read from prompts.md, so change them there. Needs a Chromium (Playwright's is used).
"""
import glob
import html
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1])
P = re.findall(r"```text\n(.*?)```", open(f"{HERE}/prompts.md").read(), re.S)
assert len(P) == 9, len(P)
CONCEPT, VIEW = P[:5], dict(zip(("front", "left", "back", "right"), P[5:]))
VIEW["front"] = VIEW["front"].replace("in the attached finished picture", "in the finished concept picture of this level")
for k in VIEW:
    VIEW[k] = VIEW[k].replace("The attached grey blocks on white are", "The grey blocks on this page are").replace(
        "with the attached guide of this side", "with the guide on this page")
CONCEPT = [c.replace("Two references are attached:", "Two references are in this document:").replace(
    "The attached grey blocks are the new LAYOUT", "The grey blocks on this page are the new LAYOUT").replace(
    "- STYLE (the picture with five panels)", "- STYLE (the picture with five panels, page 2)").replace(
    "- LAYOUT (the grey blocks)", "- LAYOUT (the grey blocks on this page)") for c in CONCEPT]
assert not any("attached" in t.lower() for t in [*CONCEPT, *VIEW.values()])

steps = []
for n in range(1, 6):
    steps.append((f"Level {n}: CONCEPT", "16:9 landscape", CONCEPT[n - 1], f"level-{n}-concept.jpg"))
    for side in ("front", "left", "back", "right"):
        rules = "" if side == "front" else "\n\nRules: " + VIEW["front"].split("BUILDING ONLY", 1)[1].join(("BUILDING ONLY", ""))
        steps.append((f"Level {n}: {side.upper()} view", "1:1 square, white background", VIEW[side].strip() + rules,
                      f"level-{n}-{side}.jpg"))

body = f"""<section><h1>Citadel of the Dwarves: 25 pictures, one by one</h1>
<p><b>You are the image generator of this project.</b> This document has 25 steps, one per page. Each step makes exactly ONE picture
with your image generation tool, from the prompt and the grey guide on its page.</p>
<ol><li>Start now with STEP 1. Generate its picture; do not describe it and do not ask questions.</li>
<li>After the picture write only the name of the step, for example "STEP 1, Level 1: CONCEPT".</li>
<li>Then go on with the next step in order. If you can make only one picture per answer, stop and wait: when the user writes
<b>next</b>, make the picture of the next step.</li>
<li>If the user writes <b>redo</b>, make the same step again and follow its guide more closely.
If the user writes <b>step 7</b>, make that step.</li>
<li>Never join steps in one picture, never make a collage or a sheet, never put text in a picture.</li>
<li>The grey guide of the page rules the shape, the camera, the size and the place of every part.
Page 2 rules only the materials, detail and light.</li>
<li>It is always the SAME building: the views of a level copy the concept picture of that level, and each level grows from the one before.</li>
<li>Always the highest resolution you have.</li></ol>
<table>{"".join(f"<tr><td>STEP {i}</td><td>{t}</td><td>{s}</td></tr>" for i, (t, s, _, _) in enumerate(steps, 1))}</table></section>
<section><h1>STYLE reference</h1><p>Only for materials, detail, ground and light. Not for shapes: in this picture levels 3 and 4 are wrong.
Do not copy its panels, labels, rocks or crop.</p><img src="style.jpg"></section>"""
for i, (title, size, text, image) in enumerate(steps, 1):
    body += (f'<section><h1>STEP {i} of 25. {title}</h1><p class="s">One picture, {size}. File: {image[:-4]}.png</p>'
             f'<pre>{html.escape(text.strip())}</pre><h2>GUIDE of step {i}: {title}</h2>'
             f'<img class="{"wide" if "concept" in image else "square"}" src="{image}"></section>')
page = f"""<!DOCTYPE html><meta charset="utf-8"><title>Citadel of the Dwarves, 25 steps</title><style>
@page{{size:A4;margin:12mm}}body{{font:10.5pt/1.4 "DejaVu Sans","Liberation Sans",sans-serif;margin:0}}
section{{break-after:page}}section:last-child{{break-after:auto}}h1{{font-size:16pt;margin:0 0 6pt}}h2{{font-size:11pt;margin:8pt 0 4pt}}
.s{{margin:0 0 6pt;font-weight:bold}}pre{{white-space:pre-wrap;font:9pt/1.35 "DejaVu Sans",sans-serif;margin:0}}
img{{display:block;width:100%}}img.square{{width:145mm;margin:auto;border:1px solid #ccc}}
table{{font-size:8.5pt;border-collapse:collapse}}td{{padding:1pt 14pt 1pt 0}}</style>{body}"""

chrome = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium*/chrome-linux*/*")))
chrome = [c for c in chrome if os.path.basename(c) in ("chrome", "headless_shell", "chrome-headless-shell")][-1]
with tempfile.NamedTemporaryFile("w", suffix=".html", dir=HERE) as f:  # Beside the pictures, for the relative paths.
    f.write(page)
    f.flush()
    subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={OUT}",
                    f"file://{f.name}"], check=True, capture_output=True, timeout=90)
print(OUT)
