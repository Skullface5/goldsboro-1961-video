#!/usr/bin/env python3
"""1080x1920 (9:16) thumbnails for the Goldsboro 1961 shorts."""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(BASE, "art")
PARTS = {int(k): v for k, v in json.load(open(os.path.join(BASE, "parts.json"))).items()}
W, H = 1080, 1920
CREAM = (239, 230, 210)
RED = (196, 42, 46)
BLACK = (8, 7, 6)
FONT_DIR = "/usr/share/fonts/TTF"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def cover(im, w, h):
    sc = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def fit_width(im, w):
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def build(part):
    p = PARTS[part]
    src = Image.open(os.path.join(ART, p["art"])).convert("RGB")
    ar = src.width / src.height

    k = 0.36 if ar >= 1.0 else 0.58
    bg = cover(src, W, H).filter(ImageFilter.GaussianBlur(26))
    bg = Image.eval(bg, lambda v: int(v * k))
    gray = bg.convert("L")
    bg = Image.blend(Image.merge("RGB", (gray, gray, gray)), bg, 0.35)
    base = bg.copy()

    if ar >= 0.95:
        # landscape print -> archive sheet, centre-cropped to 3:4, upper third
        cw = int(src.height * 0.75)
        cx = max(0, (src.width - cw) // 2)
        sheet = src.crop((cx, 0, cx + cw, src.height))
        fg = fit_width(sheet, 960)
        # a 3:4 crop of a squarish photo becomes a 1280-tall card and collides with the
        # headline block at y=1290 - cap the card height and re-centre it
        if fg.height > 930:
            fg = fg.resize((int(fg.width * 930 / fg.height), 930), Image.LANCZOS)
        fx, fy = (W - fg.width) // 2, 250
        sh = Image.new("RGBA", (fg.width + 160, fg.height + 160), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([80, 80, 80 + fg.width, 80 + fg.height], fill=(0, 0, 0, 165))
        sh = sh.filter(ImageFilter.GaussianBlur(24))
        base.paste(Image.new("RGB", sh.size, BLACK), (fx - 80, fy - 80), sh.split()[3])
        base.paste(fg, (fx, fy))
        ImageDraw.Draw(base).rectangle([fx, fy, fx + fg.width - 1, fy + fg.height - 1],
                                       outline=(186, 174, 150), width=2)
    else:
        base.paste(cover(src, W, H), (0, 0))

    veil = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(veil)
    for y in range(H):
        if y < 230:
            a = int(150 * (1 - y / 230))
        elif y > 980:
            a = int(252 * min(1.0, (y - 980) / 480) ** 1.05)
        else:
            a = 0
        vd.line([(0, y), (W, y)], fill=a)
    base = Image.composite(Image.new("RGB", (W, H), BLACK), base, veil)

    d = ImageDraw.Draw(base)
    brand = font("DejaVuSansMono-BoldOblique.ttf", 40)
    big = font("DejaVuSansMono-Bold.ttf", 82)
    small = font("DejaVuSansMono-Bold.ttf", 31)

    d.text((72, 76), "GOLDSBORO 1961  ·  NORTH CAROLINA", font=brand, fill=RED,
           stroke_width=4, stroke_fill=BLACK)
    for i, line in enumerate(p["lines"]):
        d.text((64, 1290 + i * 100), line, font=big, fill=CREAM, stroke_width=5, stroke_fill=BLACK)
    d.line([(68, 1640), (700, 1640)], fill=RED, width=8)
    d.text((68, 1684), p["sub"], font=small, fill=(214, 204, 182), stroke_width=4, stroke_fill=BLACK)

    out = os.path.join(BASE, "part%d_thumb.jpg" % part)
    base.save(out, quality=92)
    print("wrote", os.path.basename(out), base.size)


if __name__ == "__main__":
    for p in ([int(a) for a in sys.argv[1:]] or sorted(PARTS)):
        build(p)
