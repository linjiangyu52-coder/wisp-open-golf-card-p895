"""Draw a Wisp Open golf card: ten holes, bytes counted as strokes."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
HOLES = [
    (1, "sum", "Add what you can", 85, 170),
    (2, "fizz", "Fizz by the rules", 215, 234),
    (3, "letters", "Letter count", 214, 227),
    (4, "say", "Look and say", 189, 250),
    (5, "roman", "Roman sum", 334, 406),
    (6, "spiral", "Number spiral", 394, 238),
    (7, "life", "Game of life", 413, 511),
    (8, "factors", "Prime factors", 218, 315),
    (9, "maze", "The way out", 527, 596),
    (10, "calc", "The calculator", 367, 593),
]
TOTAL = sum(h[3] for h in HOLES)
PAR = sum(h[4] for h in HOLES)

INK = (24, 48, 38)
CREAM = (250, 246, 231)
PAPER = (255, 253, 245)
GREEN = (27, 94, 63)
GREEN_D = (16, 62, 43)
MINT = (168, 216, 178)
GOLD = (232, 184, 75)
RED = (205, 72, 58)
MUTED = (96, 116, 102)
LINE = (214, 222, 198)


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def text(d, xy, s, size, fill=INK, anchor="la"):
    d.text(xy, s, font=font(size), fill=fill, anchor=anchor)


def width(d, s, size):
    box = d.textbbox((0, 0), s, font=font(size))
    return box[2] - box[0]


def background(img, d):
    # Fairway: vertical gradient with diagonal mowing stripes.
    for y in range(H):
        t = y / H
        col = tuple(int(GREEN_D[i] + (GREEN[i] - GREEN_D[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=col)
    stripe = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripe)
    for i in range(-6, 18):
        if i % 2 == 0:
            x = i * 96
            sd.polygon([(x, H), (x + 96, H), (x + 96 + 420, 0), (x + 420, 0)],
                       fill=(255, 255, 255, 16))
    img.paste(Image.alpha_composite(img.convert("RGBA"), stripe).convert("RGB"), (0, 0))
    return ImageDraw.Draw(img)


def wisp(d, cx, cy, r, fill=(245, 240, 255)):
    # A little ghost: dome, wavy hem, two eyes.
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=fill)
    d.rectangle([cx - r, cy - 2, cx + r, cy + r - 8], fill=fill)
    wave = 5
    for i in range(wave):
        x0 = cx - r + i * (2 * r / wave)
        x1 = cx - r + (i + 1) * (2 * r / wave)
        d.polygon([(x0, cy + r - 10), (x1, cy + r - 10),
                   ((x0 + x1) / 2, cy + r + 4)], fill=fill)
    for dx in (-r * 0.38, r * 0.38):
        d.ellipse([cx + dx - 5, cy - r * 0.28, cx + dx + 5, cy - r * 0.28 + 13],
                  fill=(70, 52, 140))


def flag(d, x, y):
    d.line([(x, y), (x, y - 92)], fill=CREAM, width=5)
    d.polygon([(x, y - 92), (x + 58, y - 76), (x, y - 58)], fill=RED)
    d.ellipse([x - 34, y - 8, x + 40, y + 10], fill=(12, 44, 30))


def trail(d):
    # Dotted ball-flight arc from the wisp to the flag.
    p0, p1, p2 = (168, 104), (540, -64), (862, 96)
    for i in range(34):
        t = i / 33
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        r = 2.5 + 4 * math.sin(t * math.pi)
        if i % 2 == 0:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 190))


def hole_row(d, x, y, w, hole):
    num, slug, name, byt, par = hole
    d.rounded_rectangle([x, y, x + w, y + 86], 16, fill=PAPER, outline=LINE, width=2)
    d.ellipse([x + 14, y + 18, x + 64, y + 68], fill=GREEN)
    text(d, (x + 39, y + 43), str(num), 30, CREAM, "mm")
    text(d, (x + 78, y + 14), name, 27, INK)
    text(d, (x + 78, y + 48), slug, 20, MUTED)
    text(d, (x + w - 16, y + 12), str(byt), 40, INK, "ra")
    diff = par - byt
    label = f"par {par} · {diff} under" if diff > 0 else f"par {par} · {-diff} over"
    text(d, (x + w - 16, y + 56), label, 18, GREEN if diff > 0 else RED, "ra")


def main():
    img = Image.new("RGB", (W, H), GREEN_D)
    d = ImageDraw.Draw(img)
    d = background(img, d)

    # Header on the fairway.
    trail(d)
    wisp(d, 118, 128, 46)
    flag(d, 884, 176)
    text(d, (512, 54), "T H E   W I S P   O P E N", 30, MINT, "ma")
    text(d, (512, 92), "Bytes are strokes.", 64, CREAM, "ma")
    text(d, (512, 166), "golfer  xmiaano   ·   Muse Spark", 30, (226, 242, 220), "ma")

    # The card itself, lifted off the fairway with a soft shadow.
    d.rounded_rectangle([52, 234, 988, 938], 28, fill=(10, 40, 27))
    d.rounded_rectangle([44, 224, 980, 928], 28, fill=CREAM)
    d.rounded_rectangle([44, 224, 980, 928], 28, outline=GOLD, width=3)
    text(d, (76, 248), "HOLE", 20, MUTED)
    text(d, (512, 248), "SCORECARD", 20, MUTED, "ma")
    text(d, (948, 248), "BYTES", 20, MUTED, "ra")
    d.line([(76, 282), (948, 282)], fill=LINE, width=3)

    col_w, gap, top, row_h = 420, 32, 300, 98
    for i, hole in enumerate(HOLES):
        col, row = divmod(i, 5)
        # First five down the left (OUT), last five down the right (IN).
        x = 76 + col * (col_w + gap)
        y = top + row * row_h
        hole_row(d, x, y, col_w, hole)
    text(d, (286, 796), "OUT  1-5", 19, MUTED, "ma")
    text(d, (738, 796), "IN  6-10", 19, MUTED, "ma")

    # Footer totals.
    d.rounded_rectangle([76, 828, 948, 900], 18, fill=GREEN_D)
    text(d, (104, 864), "10 / 10 holes", 34, CREAM, "lm")
    text(d, (512, 864), f"{TOTAL:,} bytes", 40, GOLD, "mm")
    text(d, (920, 864), f"{PAR - TOTAL} under par", 34, CREAM, "rm")

    text(d, (512, 954), f"par {PAR:,}  ·  every hole solved in Wisp  ·  shortest program counts",
         23, (205, 230, 198), "ma")

    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    img.save(out, "PNG", optimize=True)
    print(out, img.size, os.path.getsize(out))


if __name__ == "__main__":
    main()
