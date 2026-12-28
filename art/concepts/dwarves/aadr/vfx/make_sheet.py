"""Join the pictures of the fire: make_sheet.py <folder with 1.png .. 6.png, mouth.png, mouth-guide.png> <out dir> (T581)."""
import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1:]; font = lambda n: ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf', n)
W, H, GAP = 640, 900, 8
sheet = Image.new('RGB', (6 * W + 5 * GAP, H), '#111')
for i in range(6):
    p = Image.open(f'{src}/{i + 1}.png').convert('RGB').crop((0, 30, 1024, 1470)).resize((W, H), Image.LANCZOS)
    ImageDraw.Draw(p).text((18, 12), str(i + 1), font=font(44), fill='white', stroke_width=3, stroke_fill='black'); sheet.paste(p, (i * (W + GAP), 0))
sheet.save(f'{out}/sheet.png', optimize=True)
# On the render of the real model: from tip to tip of the jaws, and across the jet at the lips.
a, b = (Image.open(f'{src}/{n}.png').convert('RGB') for n in ('mouth', 'mouth-guide')); d = ImageDraw.Draw(b)
def bar(p, q, words, at, colour):
    d.line([p, q], fill='black', width=11); d.line([p, q], fill=colour, width=5)
    for x, y in (p, q): d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=colour, outline='black', width=2)
    d.text(at, words, font=font(44), fill=colour, stroke_width=3, stroke_fill='black')
bar((1020, 443), (961, 597), '20 cm', (1040, 385), 'white'); bar((1126, 478), (1074, 630), '17 cm', (1010, 650), '#d02010')
pair = Image.new('RGB', (1536 * 2 + GAP, 1024), '#111'); pair.paste(a, (0, 0)); pair.paste(b, (1536 + GAP, 0)); pair.save(f'{out}/mouth.png', optimize=True)
