#!/usr/bin/env python3
"""Render the one-day world news image for Friday 4 December 2026.

1024x1024 newspaper-style infographic, drawn with Pillow and DejaVu fonts.
Deterministic: no randomness, no network, no timestamps in the image.
Every fact on the image comes from the verified stories in the build brief.
Run: python3 render.py [output-path]  (default: entry.png next to this file)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = os.path.expanduser(
    "~/workspace/makefun/news-image-20261122-review/dejavu-fonts-ttf-2.37/ttf"
)

NAVY = (22, 35, 63)
NAVY_LIGHT = (38, 58, 96)
PAPER = (247, 242, 231)
INK = (26, 26, 26)
GREY_TEXT = (74, 74, 74)
RED = (176, 42, 48)
GREY_BLOCK = (91, 100, 112)
RULE = (200, 192, 172)
CELL_RULE = (214, 206, 188)
WHITE = (255, 255, 255)
CREAM = (232, 222, 196)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerifCondensed-Bold.ttf", s)  # noqa: E731
F_SANS_B = lambda s: font("DejaVuSansCondensed-Bold.ttf", s)  # noqa: E731
F_SANS = lambda s: font("DejaVuSansCondensed.ttf", s)  # noqa: E731


def wrap(text, fnt, max_w):
    """Greedy word wrap, returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, cx, y, text, fnt, fill):
    w = fnt.getlength(text)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


# ---------------------------------------------------------------- icons
# Each icon draws inside a box centred at (cx, cy) with half-size s.
# All shapes are simple bold primitives so they read at 300px wide.

def icon_gavel(d, cx, cy, s, col):
    # head: compact bar tilted -20 deg; handle: thick line from head centre
    # down-right; sound base: small bar below-left
    import math
    ang = math.radians(-20)
    hx, hy = cx - s * 0.1, cy - s * 0.32
    hw, hh = s * 0.62, s * 0.2
    corners = []
    for dx, dy in [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]:
        rx = dx * math.cos(ang) - dy * math.sin(ang)
        ry = dx * math.sin(ang) + dy * math.cos(ang)
        corners.append((hx + rx, hy + ry))
    d.polygon(corners, fill=col)
    # handle starts under the head centre and runs down-right
    d.line([(hx + s * 0.08, hy + s * 0.14), (cx + s * 0.5, cy + s * 0.62)],
           fill=col, width=max(8, int(s * 0.2)))
    # sound base
    d.rounded_rectangle([cx - s * 0.78, cy + s * 0.6, cx - s * 0.08,
                         cy + s * 0.8], radius=int(s * 0.06), fill=col)


def icon_chart_down(d, cx, cy, s, col):
    # axes + descending line + down arrowhead
    d.line([(cx - s * 0.85, cy + s * 0.7), (cx + s * 0.85, cy + s * 0.7)],
           fill=col, width=max(5, int(s * 0.1)))
    d.line([(cx - s * 0.85, cy + s * 0.7), (cx - s * 0.85, cy - s * 0.75)],
           fill=col, width=max(5, int(s * 0.1)))
    pts = [(cx - s * 0.7, cy - s * 0.55), (cx - s * 0.25, cy - s * 0.25),
           (cx + s * 0.15, cy - s * 0.35), (cx + s * 0.6, cy + s * 0.35)]
    d.line(pts, fill=RED, width=max(7, int(s * 0.16)), joint="curve")
    ax, ay = pts[-1]
    d.polygon([(ax, ay + s * 0.32), (ax - s * 0.3, ay - s * 0.05),
               (ax + s * 0.3, ay - s * 0.05)], fill=RED)


def icon_lock_db(d, cx, cy, s, col):
    # database cylinder with a crack + small open padlock
    d.ellipse([cx - s * 0.55, cy - s * 0.7, cx + s * 0.55, cy - s * 0.25],
              fill=col)
    d.rectangle([cx - s * 0.55, cy - s * 0.48, cx + s * 0.55, cy + s * 0.45],
                fill=col)
    d.ellipse([cx - s * 0.55, cy + s * 0.2, cx + s * 0.55, cy + s * 0.68],
              fill=col)
    d.line([(cx - s * 0.55, cy - s * 0.05), (cx + s * 0.55, cy - s * 0.05)],
           fill=PAPER, width=max(4, int(s * 0.08)))
    d.line([(cx - s * 0.55, cy + s * 0.32), (cx + s * 0.55, cy + s * 0.32)],
           fill=PAPER, width=max(4, int(s * 0.08)))
    # single clean crack zigzag down the centre of the cylinder
    d.line([(cx, cy - s * 0.72), (cx - s * 0.14, cy - s * 0.25),
            (cx + s * 0.1, cy + s * 0.08), (cx - s * 0.08, cy + s * 0.48)],
           fill=RED, width=max(6, int(s * 0.12)))


def icon_shield_missile(d, cx, cy, s, col):
    # shield
    d.polygon([(cx - s * 0.5, cy - s * 0.65), (cx + s * 0.5, cy - s * 0.65),
               (cx + s * 0.5, cy + s * 0.1), (cx, cy + s * 0.75),
               (cx - s * 0.5, cy + s * 0.1)], fill=col)
    # missile crossing the shield, nose up-right
    d.polygon([(cx - s * 0.55, cy + s * 0.55), (cx + s * 0.45, cy - s * 0.55),
               (cx + s * 0.62, cy - s * 0.28), (cx - s * 0.32, cy + s * 0.72)],
              fill=RED)
    d.polygon([(cx + s * 0.45, cy - s * 0.55), (cx + s * 0.72, cy - s * 0.62),
               (cx + s * 0.62, cy - s * 0.28)], fill=RED)
    # interception burst
    for dx, dy in [(-0.75, -0.45), (0.8, -0.6), (0.85, 0.25), (-0.8, 0.35)]:
        d.line([(cx + dx * s, cy + dy * s),
                (cx + dx * s * 1.3, cy + dy * s * 1.3)],
               fill=RED, width=max(5, int(s * 0.1)))


def icon_sun_thermo(d, cx, cy, s, col):
    # sun
    d.ellipse([cx - s * 0.85, cy - s * 0.8, cx - s * 0.15, cy - s * 0.1],
              fill=RED)
    for k in range(8):
        import math
        a = math.radians(k * 45)
        x1 = cx - s * 0.5 + math.cos(a) * s * 0.45
        y1 = cy - s * 0.45 + math.sin(a) * s * 0.45
        x2 = cx - s * 0.5 + math.cos(a) * s * 0.68
        y2 = cy - s * 0.45 + math.sin(a) * s * 0.68
        d.line([(x1, y1), (x2, y2)], fill=RED, width=max(5, int(s * 0.1)))
    # thermometer
    tx = cx + s * 0.42
    d.rounded_rectangle([tx - s * 0.16, cy - s * 0.55, tx + s * 0.16,
                         cy + s * 0.45], radius=int(s * 0.16), fill=col)
    d.ellipse([tx - s * 0.3, cy + s * 0.28, tx + s * 0.3, cy + s * 0.8],
              fill=col)
    d.ellipse([tx - s * 0.16, cy + s * 0.4, tx + s * 0.16, cy + s * 0.68],
              fill=RED)
    d.rectangle([tx - s * 0.06, cy - s * 0.3, tx + s * 0.06, cy + s * 0.5],
                fill=RED)


def icon_flame(d, cx, cy, s, col):
    # outer flame teardrop + inner flame
    d.polygon([(cx, cy - s * 0.8), (cx + s * 0.45, cy - s * 0.1),
               (cx + s * 0.55, cy + s * 0.35), (cx + s * 0.2, cy + s * 0.75),
               (cx - s * 0.2, cy + s * 0.75), (cx - s * 0.55, cy + s * 0.35),
               (cx - s * 0.45, cy - s * 0.1)], fill=RED)
    d.polygon([(cx, cy - s * 0.15), (cx + s * 0.22, cy + s * 0.15),
               (cx + s * 0.25, cy + s * 0.45), (cx, cy + s * 0.6),
               (cx - s * 0.25, cy + s * 0.45), (cx - s * 0.22, cy + s * 0.15)],
              fill=(255, 214, 64))


def icon_plane(d, cx, cy, s, col):
    # simple side-view plane, nose right
    d.polygon([(cx - s * 0.85, cy + s * 0.1), (cx - s * 0.5, cy - s * 0.15),
               (cx + s * 0.35, cy - s * 0.15), (cx + s * 0.85, cy + s * 0.05),
               (cx + s * 0.35, cy + s * 0.25), (cx - s * 0.4, cy + s * 0.25)],
              fill=col)
    d.polygon([(cx - s * 0.15, cy - s * 0.12), (cx + s * 0.1, cy - s * 0.55),
               (cx + s * 0.3, cy - s * 0.55), (cx + s * 0.2, cy - s * 0.12)],
              fill=col)
    d.polygon([(cx - s * 0.55, cy + s * 0.22), (cx - s * 0.35, cy + s * 0.62),
               (cx - s * 0.12, cy + s * 0.62), (cx - s * 0.2, cy + s * 0.22)],
              fill=col)
    # motion lines behind the tail, same colour as the plane
    for yy in [-0.35, 0.0, 0.35]:
        d.line([(cx - s * 1.02, cy + yy * s), (cx - s * 0.86, cy + yy * s)],
               fill=col, width=max(4, int(s * 0.08)))


def icon_tv(d, cx, cy, s, col):
    # TV screen + antenna + warning triangle with "!"
    d.line([(cx - s * 0.3, cy - s * 0.55), (cx - s * 0.55, cy - s * 0.85)],
           fill=col, width=max(5, int(s * 0.1)))
    d.line([(cx + s * 0.1, cy - s * 0.55), (cx + s * 0.4, cy - s * 0.85)],
           fill=col, width=max(5, int(s * 0.1)))
    d.rounded_rectangle([cx - s * 0.8, cy - s * 0.55, cx + s * 0.8,
                         cy + s * 0.55], radius=int(s * 0.12), fill=col)
    d.rectangle([cx - s * 0.62, cy - s * 0.38, cx + s * 0.62, cy + s * 0.38],
                fill=PAPER)
    d.polygon([(cx, cy - s * 0.3), (cx + s * 0.28, cy + s * 0.22),
               (cx - s * 0.28, cy + s * 0.22)], fill=RED)
    d.text((cx - 2, cy - s * 0.08), "!", font=F_SANS_B(int(s * 0.34)),
           fill=WHITE, anchor="mt")
    d.rectangle([cx - s * 0.25, cy + s * 0.62, cx + s * 0.25, cy + s * 0.78],
                fill=col)


ICONS = {
    "gavel": icon_gavel,
    "chart": icon_chart_down,
    "lock": icon_lock_db,
    "shield": icon_shield_missile,
    "sun": icon_sun_thermo,
    "flame": icon_flame,
    "plane": icon_plane,
    "tv": icon_tv,
}

# ---------------------------------------------------------------- stories
# (date_label, date_colour, region, title, fact, icon)
STORIES = [
    ("FRI · HONG KONG", RED, "CHOI MURDER VERDICT",
     "Ex-husband, father, brother guilty; life terms", "gavel"),
    ("FRI · MARKETS", RED, "BITCOIN TWO-YEAR LOW",
     "$51,575 — down over 10% in 24h", "chart"),
    ("FRI · AUSTRALIA", RED, "WOOLWORTHS HACK",
     "Up to 14m customers' data exposed", "lock"),
    ("FRI · SAUDI ARABIA", RED, "MISSILE OVER RIYADH",
     "Saudi defences intercept cruise missile", "shield"),
    ("FRI · AUSTRALIA", RED, "SYDNEY 41.7°C",
     "Total fire ban across greater Sydney", "sun"),
    ("FRI · INDONESIA", RED, "PAPUA RIOTS",
     "Dozens killed; police put toll at 62", "flame"),
    ("THU NIGHT · VENEZUELA", GREY_BLOCK, "GONZÁLEZ RETURNS",
     "Exiled opposition leader landed in Caracas", "plane"),
    ("FRI · UK / US", RED, "US WARNS UK ON BBC LEVY",
     "State Dept 'concerned' at plan to tax streaming to fund BBC", "tv"),
]


def render(path):
    img = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(img)

    # ---- header band
    d.rectangle([0, 0, W, 168], fill=NAVY)
    draw_centered(d, W // 2, 16, "THE WORLD IN ONE DAY",
                  F_SERIF_B(62), WHITE)
    draw_centered(d, W // 2, 92, "FRIDAY, 4 DECEMBER 2026",
                  F_SANS_B(30), CREAM)
    draw_centered(d, W // 2, 132, "Overnight Thursday → Friday · each story dated",
                  F_SANS(21), (176, 190, 214))
    d.rectangle([0, 168, W, 172], fill=RED)

    # ---- grid 2 rows x 4 cols
    gx, gy = 0, 172
    cw, ch = W // 4, 360
    pad = 12
    for idx, (datelabel, dcol, title, fact, icon) in enumerate(STORIES):
        row, col = divmod(idx, 4)
        x0, y0 = gx + col * cw, gy + row * ch
        # cell dividers
        if col > 0:
            d.line([(x0, y0 + 8), (x0, y0 + ch - 8)], fill=CELL_RULE, width=1)
        if row > 0:
            d.line([(x0 + 8, y0), (x0 + cw - 8, y0)], fill=CELL_RULE, width=1)
        # date block, top-left; shrink the font until the block fits
        # inside its own cell (the Venezuela label overflows at 19px)
        f_date = F_SANS_B(19)
        while (f_date.getlength(datelabel) + 18 > cw - 2 * pad
               and f_date.size > 14):
            f_date = F_SANS_B(f_date.size - 1)
        tw = f_date.getlength(datelabel)
        bw = int(tw) + 18
        d.rectangle([x0 + pad, y0 + 12, x0 + pad + bw, y0 + 12 + 32],
                    fill=dcol)
        d.text((x0 + pad + 9, y0 + 12 + 16), datelabel, font=f_date,
               fill=WHITE, anchor="lm")
        # icon
        icx, icy = x0 + cw // 2, y0 + 52 + 58
        ICONS[icon](d, icx, icy, 52, NAVY)
        # title (up to 2 lines) + fact (up to 3 lines), bottom-anchored
        # so every cell's text block ends on the same line
        f_title = F_SANS_B(29)
        f_fact = F_SANS(23)
        title_lines = wrap(title, f_title, cw - 2 * pad)
        fact_lines = wrap(fact, f_fact, cw - 2 * pad)
        block_h = len(title_lines) * 34 + 6 + len(fact_lines) * 28
        ty = y0 + 348 - block_h
        for line in title_lines:
            d.text((x0 + pad, ty), line, font=f_title, fill=INK)
            ty += 34
        fy = ty + 6
        for line in fact_lines:
            d.text((x0 + pad, fy), line, font=f_fact, fill=GREY_TEXT)
            fy += 28

    # ---- footer
    d.line([(0, 892), (W, 892)], fill=RULE, width=1)
    # numbers bar (full-bleed navy); the old ticker line is folded in
    # here, so its BTC/Brent figures are not repeated anywhere else
    d.rectangle([0, 904, W, 972], fill=NAVY)
    f_lab = F_SANS_B(14)
    lab = "THE DAY IN NUMBERS"
    lab_w = f_lab.getlength(lab)
    d.text((16, 938), lab, font=f_lab, fill=CREAM, anchor="lm")
    figures = ("BTC $51,575  ·  Brent $92.10  ·  Sydney 41.7°C  ·  "
               "Papua toll 62  ·  Woolworths 14m customers")
    f_fig = F_SANS_B(20)
    while (16 + lab_w + 18 + f_fig.getlength(figures) > W - 16
           and f_fig.size > 15):
        f_fig = F_SANS_B(f_fig.size - 1)
    d.text((16 + lab_w + 18, 938), figures, font=f_fig, fill=WHITE,
           anchor="lm")
    # sources line, well inside the frame
    d.text((16, 984),
           "Sources: BBC · Reuters · RTHK · SCMP · Guardian · ABC · "
           "Al Jazeera · SMH · detikNews",
           font=F_SANS(17), fill=GREY_TEXT)

    # rounded corners on the whole card, so no display can clip them
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, W, H], radius=28, fill=255)
    img.putalpha(mask)

    img.save(path, "PNG", optimize=True)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    render(out)
    print("wrote", out, os.path.getsize(out), "bytes")
