#!/usr/bin/env python3
"""The World Today -- a one-image newspaper front page summing up
Wednesday 25 November 2026 world news.

Draws everything procedurally with Pillow. No network, no randomness,
no clock: the same input always produces the same bytes.

Output: /output/entry.png (override with MAKEFUN_OUTPUT).
"""

import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- fonts
# Defensive font loading: try many candidate files in many candidate
# directories; if nothing at all is usable, fall back to Pillow's
# built-in bitmap font. A missing font must never crash the program.
# MAKEFUN_FONT_DIRS (os.pathsep separated) lets a test point the search
# at a directory that does not exist, to prove the fallback works.

_CANDIDATE_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/liberation2",
    "/usr/share/fonts/truetype/noto",
    "/usr/share/fonts/truetype/freefont",
    "/usr/share/fonts/truetype/ubuntu",
    "/usr/share/fonts/truetype/droid",
    "/usr/share/fonts",
    "/usr/local/share/fonts",
    os.path.expanduser("~/.fonts"),
]

_BOLD_NAMES = [
    "DejaVuSerif-Bold.ttf",
    "DejaVuSans-Bold.ttf",
    "LiberationSerif-Bold.ttf",
    "LiberationSans-Bold.ttf",
    "NotoSerif-Bold.ttf",
    "NotoSans-Bold.ttf",
    "FreeSerifBold.ttf",
    "FreeSansBold.ttf",
    "Ubuntu-B.ttf",
]

_REGULAR_NAMES = [
    "DejaVuSerif.ttf",
    "DejaVuSans.ttf",
    "LiberationSerif-Regular.ttf",
    "LiberationSans-Regular.ttf",
    "NotoSerif-Regular.ttf",
    "NotoSans-Regular.ttf",
    "FreeSerif.ttf",
    "FreeSans.ttf",
    "Ubuntu-R.ttf",
]


def _search_dirs():
    dirs = []
    extra = os.environ.get("MAKEFUN_FONT_DIRS", "")
    if extra:
        dirs.extend(p for p in extra.split(os.pathsep) if p)
    else:
        dirs.extend(_CANDIDATE_DIRS)
    return dirs


def load_font(bold, size):
    """Return a truetype font at ``size`` or Pillow's built-in default."""
    names = _BOLD_NAMES if bold else _REGULAR_NAMES
    for directory in _search_dirs():
        for name in names:
            path = os.path.join(directory, name)
            if os.path.isfile(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue
    # Last resort: any .ttf sitting directly in a candidate directory.
    for directory in _search_dirs():
        try:
            for path in sorted(glob.glob(os.path.join(directory, "*.ttf"))):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue
        except Exception:
            continue
    return ImageFont.load_default()


# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)      # newsprint cream
INK = (24, 24, 24)           # near-black
RED = (178, 34, 34)          # date-band red
DARK_RED = (139, 0, 0)
PANEL = (255, 255, 255)      # story panel white
PANEL_EDGE = (120, 110, 95)  # panel border
SKY = (176, 208, 235)        # illustration sky
GREY = (90, 90, 90)
RULE = (60, 60, 60)

W, H = 1024, 1024

# ---------------------------------------------------------------- stories
# Six real stories from Wednesday 25 November 2026, each first reported
# that day (sources: Reuters; Standard Topic world archive, 25 Nov 2026).
STORIES = [
    {
        "tag": "SPACE",
        "headline": "PAKISTAN'S FIRST ASTRONAUT BLASTS OFF",
        "sub": "China's Shenzhou-24 carries Muhammad Zeeshan Ali into orbit.",
        "art": "rocket",
    },
    {
        "tag": "MIDDLE EAST",
        "headline": "HOUTHIS STRIKE RIYADH'S TALLEST TOWER",
        "sub": "Missile hits the financial district; 11 people wounded.",
        "art": "tower",
    },
    {
        "tag": "TECH & LAW",
        "headline": "HUAWEI CONVICTED IN U.S. TRIAL",
        "sub": "Guilty over Iran business in a sprawling criminal case.",
        "art": "court",
    },
    {
        "tag": "EGYPT",
        "headline": "CAIRO TANKER CRASH KILLS AT LEAST 30",
        "sub": "Fuel truck overturns on the ring road and bursts into flames.",
        "art": "tanker",
    },
    {
        "tag": "CYBER",
        "headline": "CIA AND SPY CHIEF'S OFFICE HACKED",
        "sub": "U.S. intelligence agencies report a cyber breach.",
        "art": "breach",
    },
    {
        "tag": "BUSINESS",
        "headline": "HUANG BACK AS NVIDIA CHIEF",
        "sub": "Board reinstates the CEO after misconduct allegations.",
        "art": "chip",
    },
]


# ---------------------------------------------------------------- helpers
def wrap_text(draw, text, font, max_width):
    """Split text into lines that fit max_width, word by word."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            trial = line + " " + word
            if draw.textlength(trial, font=font) <= max_width:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_centered(draw, cx, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return y + font.size + 4


def draw_left(draw, x, y, text, font, fill):
    draw.text((x, y), text, font=font, fill=fill)
    return y + font.size + 2


# ------------------------------------------------------- illustrations
def art_rocket(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    for sx, sy in [(x + 18, y + 18), (x + w - 26, y + 30), (x + w - 40, y + 14),
                   (x + 30, y + 52), (x + w - 18, y + 62)]:
        draw.ellipse([sx, sy, sx + 5, sy + 5], fill=(255, 255, 255))
    cx = x + w // 2
    draw.polygon([(cx, y + 22), (cx + 26, y + 78), (cx - 26, y + 78)],
                 fill=(200, 40, 40))
    draw.rectangle([cx - 26, y + 78, cx + 26, y + 118], fill=(235, 235, 235))
    draw.ellipse([cx - 11, y + 88, cx + 11, y + 110], fill=(40, 90, 160))
    draw.polygon([(cx - 26, y + 96), (cx - 44, y + 126), (cx - 26, y + 122)],
                 fill=(200, 40, 40))
    draw.polygon([(cx + 26, y + 96), (cx + 44, y + 126), (cx + 26, y + 122)],
                 fill=(200, 40, 40))
    draw.polygon([(cx - 12, y + 118), (cx + 12, y + 118), (cx + 5, y + 148),
                  (cx - 5, y + 148)], fill=(255, 165, 0))
    draw.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 140, 90))


def art_tower(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(250, 220, 180))
    bx = x + w // 2 - 26
    draw.rectangle([bx, y + 42, bx + 52, y + h - 8], fill=(70, 80, 95))
    for fy in range(y + 52, y + h - 16, 14):
        for fx in (bx + 8, bx + 22, bx + 36):
            draw.rectangle([fx, fy, fx + 8, fy + 7], fill=(255, 220, 120))
    draw.rectangle([bx - 12, y + 32, bx + 64, y + 42], fill=(50, 60, 75))
    cx, cy = x + w - 34, y + 30
    for dx, dy in [(0, -22), (16, -16), (22, 0), (16, 16), (0, 22),
                   (-16, 16), (-22, 0), (-16, -16)]:
        draw.line([cx, cy, cx + dx, cy + dy], fill=(220, 60, 20), width=5)
    draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(255, 140, 0))
    draw.rectangle([x, y + h - 8, x + w, y + h], fill=(120, 110, 100))


def art_court(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(214, 196, 164))
    draw.polygon([(x + 14, y + 34), (x + w // 2, y + 8), (x + w - 14, y + 34)],
                 fill=(150, 40, 40))
    for i in range(4):
        cx0 = x + 22 + i * 30
        draw.rectangle([cx0, y + 40, cx0 + 12, y + 112], fill=(245, 240, 225))
    draw.rectangle([x + 12, y + 112, x + w - 12, y + 122], fill=(120, 100, 80))
    draw.rectangle([x + 8, y + 122, x + w - 8, y + 132], fill=(100, 82, 64))
    draw.rectangle([x + w - 62, y + h - 34, x + w - 14, y + h - 24],
                   fill=(90, 60, 30))
    draw.line([x + w - 52, y + h - 52, x + w - 24, y + h - 34],
              fill=(90, 60, 30), width=6)
    draw.rectangle([x + w - 56, y + h - 60, x + w - 44, y + h - 50],
                   fill=(90, 60, 30))


def art_tanker(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(230, 230, 225))
    draw.line([x + 6, y + h - 34, x + w - 6, y + h - 34], fill=(70, 70, 70),
              width=4)
    draw.ellipse([x + 14, y + 66, x + 62, y + 112], fill=(200, 70, 30))
    draw.rectangle([x + 58, y + 74, x + w - 30, y + 106], fill=(205, 80, 35))
    draw.rectangle([x + w - 30, y + 78, x + w - 12, y + 106], fill=(60, 90, 140))
    draw.ellipse([x + 26, y + 106, x + 50, y + 130], fill=(30, 30, 30))
    draw.ellipse([x + 96, y + 106, x + 120, y + 130], fill=(30, 30, 30))
    fx, fy = x + w - 62, y + 46
    for dx, dy in [(0, -20), (15, -14), (20, 0), (15, 14), (0, 20),
                   (-15, 14), (-20, 0), (-15, -14)]:
        draw.line([fx, fy, fx + dx, fy + dy], fill=(255, 120, 0), width=4)
    draw.ellipse([fx - 10, fy - 10, fx + 10, fy + 10], fill=(255, 200, 0))


def art_breach(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(32, 40, 56))
    draw.rectangle([x + 22, y + 24, x + w - 22, y + 108], fill=(16, 20, 32),
                   outline=(120, 160, 220), width=3)
    for i, col in enumerate([(0, 200, 120), (255, 180, 0), (220, 60, 60)]):
        yy = y + 40 + i * 20
        draw.line([x + 32, yy, x + w - 32, yy], fill=col, width=4)
    draw.polygon([(x + w // 2, y + 118), (x + w // 2 - 34, y + 118),
                  (x + w // 2 + 34, y + 118), (x + w // 2 + 10, y + 132),
                  (x + w // 2 - 10, y + 132)], fill=(80, 90, 110))
    cx, cy = x + 34, y + 30
    draw.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(220, 60, 60))
    draw.text((cx - 5, cy - 11), "!", font=load_font(True, 22),
              fill=(255, 255, 255))


def art_chip(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(20, 90, 60))
    cx, cy = x + w // 2, y + h // 2 - 6
    for px in (cx - 46, cx + 46):
        for py in (cy - 26, cy, cy + 26):
            draw.line([px, py, cx + (34 if px < cx else -34), py],
                      fill=(180, 220, 190), width=4)
    for py in (cy - 46, cy + 46):
        for px in (cx - 26, cx, cx + 26):
            draw.line([px, py, px, cy + (34 if py < cy else -34)],
                      fill=(180, 220, 190), width=4)
    draw.rectangle([cx - 34, cy - 34, cx + 34, cy + 34], fill=(24, 24, 24),
                   outline=(220, 220, 220), width=3)
    draw.rectangle([cx - 16, cy - 16, cx + 16, cy + 16], fill=(40, 160, 90))
    ax, ay = x + w - 26, y + h - 30
    draw.line([ax, ay + 10, ax, ay - 8], fill=(255, 255, 255), width=4)
    draw.polygon([(ax - 8, ay - 4), (ax + 8, ay - 4), (ax, ay - 16)],
                 fill=(255, 255, 255))


ART = {
    "rocket": art_rocket,
    "tower": art_tower,
    "court": art_court,
    "tanker": art_tanker,
    "breach": art_breach,
    "chip": art_chip,
}


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    masthead_font = load_font(True, 72)
    date_font = load_font(True, 36)
    kicker_font = load_font(True, 20)
    tag_font = load_font(True, 18)
    head_font = load_font(True, 27)
    sub_font = load_font(False, 19)
    foot_font = load_font(False, 17)

    # Masthead
    y = 16
    y = draw_centered(draw, W // 2, y, "THE WORLD TODAY", masthead_font, INK)
    draw.line([24, y + 2, W - 24, y + 2], fill=RULE, width=3)

    # Red date band
    band_y, band_h = 118, 58
    draw.rectangle([24, band_y, W - 24, band_y + band_h], fill=RED)
    draw_centered(draw, W // 2, band_y + 10,
                  "WEDNESDAY, 25 NOVEMBER 2026", date_font, (255, 255, 255))

    # Kicker line under the band
    y = band_y + band_h + 10
    y = draw_centered(draw, W // 2, y,
                      "SIX STORIES FROM AROUND THE WORLD", kicker_font, GREY)
    draw.line([24, y + 2, W - 24, y + 2], fill=RULE, width=2)

    # Story grid: 2 columns x 3 rows
    margin = 24
    gap = 16
    grid_top = 216
    grid_bottom = 976
    col_w = (W - 2 * margin - gap) // 2
    row_h = (grid_bottom - grid_top - 2 * gap) // 3

    for idx, story in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        px = margin + col * (col_w + gap)
        py = grid_top + row * (row_h + gap)

        draw.rectangle([px, py, px + col_w, py + row_h], fill=PANEL,
                       outline=PANEL_EDGE, width=2)

        # Illustration on the left of the panel
        art_x, art_y = px + 12, py + 30
        art_w, art_h = 164, 164
        ART[story["art"]](draw, art_x, art_y, art_w, art_h)
        draw.rectangle([art_x, art_y, art_x + art_w, art_y + art_h],
                       outline=PANEL_EDGE, width=1)

        # Tag + headline + sub-line on the right
        tx = px + 188
        text_w = col_w - 188 - 12
        ty = py + 12
        ty = draw_left(draw, tx, ty, story["tag"], tag_font, RED)
        for line in wrap_text(draw, story["headline"], head_font, text_w):
            ty = draw_left(draw, tx, ty, line, head_font, INK)
        ty += 4
        for line in wrap_text(draw, story["sub"], sub_font, text_w):
            ty = draw_left(draw, tx, ty, line, sub_font, GREY)

    # Footer
    draw_centered(draw, W // 2, 988,
                  "THE WORLD TODAY  |  WEDNESDAY 25 NOVEMBER 2026",
                  foot_font, GREY)
    return img


def main():
    out_path = os.environ.get("MAKEFUN_OUTPUT", "/output/entry.png")
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    img = build()
    img.save(out_path, format="PNG", optimize=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
