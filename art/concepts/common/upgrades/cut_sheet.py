#!/usr/bin/env python3
"""Cut a drawing of four cards, two by two, into squares (T626): cut_sheet.py <sheet.png> <folder> <name> <name> <name> <name>

Names: upper left, upper right, low left, low right. The seam is not always in the middle, so it is looked for."""
import sys
import numpy as np
from PIL import Image


def seam(pixels, middle):
    change = np.median(np.abs(np.diff(pixels.astype(float), axis=0)).sum(2), axis=1)
    far, near = middle * 42 // 512, 4
    best = middle - far + int(np.argmax(change[middle - far:middle + far]))
    close = middle - near + int(np.argmax(change[middle - near:middle + near]))
    return (close if change[close] > 0.5 * change[best] else best) + 1


def cards(sheet, margin=4):
    sheet = sheet.convert('RGB')
    pixels, (width, height) = np.asarray(sheet), sheet.size
    y = seam(pixels, height // 2)
    for top, bottom, row in ((0, y - margin, pixels[:y]), (y + margin, height, pixels[y:])):
        x = seam(row.transpose(1, 0, 2), width // 2)
        for left, right in ((0, x - margin), (x + margin, width)):
            size = min(right - left, bottom - top)
            a, b = (left + right - size) // 2, (top + bottom - size) // 2
            yield sheet.crop((a, b, a + size, b + size))


if __name__ == '__main__':
    for name, card in zip(sys.argv[3:7], cards(Image.open(sys.argv[1]))):
        card.save(f'{sys.argv[2]}/{name}.png')
