"""Prompt of the final concept (T570): the second round with the owner's choice, corrected, and the picture of the fields."""
from pathlib import Path

here = Path(__file__).parent
text = (here / "manned-prompt.txt").read_text().replace("@PARTS@", (here / "manned-e.txt").read_text().strip())
start, end = text.index("Use your image"), text.index("SUBJECT:")
text = """Use your image generation tool. Make exactly three separate landscape 16:9 images and save them in the current folder as in-game.png, slots.png and sheet.png (copy the full size originals from where the tool stores them, never shrink them). Make in-game.png first; make the other two with in-game.png as a further reference, so that all show the same walls. Look at each result and check it against the PARTS list and the LAYOUT; if a part is missing or wrong, regenerate that image once. Do nothing else.

""" + text[end:]
a, b = text.index("Image 3 (own.png)"), text.index("LAYOUT (count it)")
text = text[:a] + """Image 3 (chosen.png): the CHOSEN design of both walls. Keep it exactly: stone, iron, shields, doors, braziers, log wall, blockhouses with shingle roofs, gates, colours and light. Only one thing is missing in it: the STEPS of part 6.
Image 4 (steps.png): an earlier drawing that has these steps, at both ends of each stone walkway. Take only the steps from it.
Image 5 (guide-slots.png): plain blocks: camera, framing, LAYOUT and SCALE of slots.png.

""" + text[b:]
text = text.rstrip() + """
slots.png: the same stone wall while the player has it SELECTED, camera, framing and layout of image 5: one long line, post, eight sections, post at the corner, four sections away from the camera, post; no gate, no wooden wall. The same grass and light as in-game.png. On the walkway lie six flat glowing rectangular fields, a clean marking of the game's interface painted on the paving between the merlons, each exactly two sections (4 m) long, with a thin bright border and a small gap to the next one: along the front from left to right RED, GREEN, RED, GREEN; on the part away from the camera RED, then GREEN. In the middle of every RED field stands one crossbowman, taking aim over the merlons; every GREEN field is empty. A thin white selection line runs along the foot of the wall. Two more crossbowmen walk to the door of the left post. No other markings, no text, no icons.
"""
for old, new in (("nearer to image 6: ", ""), (" as in image 5, uneven", ", uneven"), ("no text, no interface,", "no text, no interface (but for the fields of slots.png),")):
    assert old in text, old
    text = text.replace(old, new)
print(text)
