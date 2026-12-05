#!/usr/bin/env python3
"""Render the one-day world news image for Friday 4 December 2026 — v5.

Champion-structure rebuild (structure only, not their words or art):
masthead > FRIDAY IN NUMBERS strip > 13 numbered stories > world map
with numbered pins > ALSO ON list > DATE CHECK footer with badge legend.
1024x1024, Pillow + DejaVu, deterministic, offline. Every figure on the
image was verified against a public source (see STORIES / ALSO_ON /
DATE_CHECK notes below); unverifiable figures were left out.
v5 = Quick's 17/25 REWORK fixes on v4: González (Thu-night landing,
no Friday address) demoted to ALSO ON, Italy's verified 24-hour
general strike promoted to #13; Bitcoin reframed to the day's own two
prices ($51,575 at dawn, $42,000 low); KOSPI corrected to the verified
+3% intraday / −5% close (Yonhap); ALSO ON trimmed 12 → 8 and fonts
enlarged across body/why/source/footer/legend for 300px legibility.
Also fixes two silent v4 truncations: story 6's title lost "DAWN"
(3 lines capped to 2) and story 5's why lost "Dec".
Run: python3 render.py [output-path]  (default: entry.png next to this file)
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = os.path.expanduser(
    "~/workspace/makefun/news-image-20261122-review/dejavu-fonts-ttf-2.37/ttf"
)

NAVY = (22, 35, 63)
NAVY_LIGHT = (38, 58, 96)
MAP_FILL = (58, 84, 120)
PAPER = (247, 242, 231)
INK = (26, 26, 26)
GREY_TEXT = (74, 74, 74)
RED = (176, 42, 48)
GREY_BLOCK = (91, 100, 112)
RULE = (200, 192, 172)
CELL_RULE = (214, 206, 188)
WHITE = (255, 255, 255)
CREAM = (232, 222, 196)

# Verification badges: distinct, consistent, muted newsprint colours.
BADGE = {
    "CONFIRMED": (46, 125, 50),    # green: 2+ outlets
    "OFFICIAL": (30, 90, 168),     # blue: government or court record
    "CLAIM": (176, 124, 0),        # amber: one side, unverified
    "TODAY": (91, 100, 112),       # slate: scheduled for 4 Dec
}
# Category tags: one muted colour per field, used consistently.
TAG_COLOR = {
    "WAR": (176, 42, 48),
    "ECONOMY": (31, 110, 90),
    "MARKETS": (30, 90, 168),
    "POLITICS": (103, 66, 150),
    "CRIME": (140, 60, 90),
    "RETAIL": (122, 82, 30),
    "WEATHER": (198, 108, 24),
    "JOBS": (0, 105, 110),
    "UNREST": (176, 90, 20),
}


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerifCondensed-Bold.ttf", s)  # noqa: E731
F_SANS_B = lambda s: font("DejaVuSansCondensed-Bold.ttf", s)  # noqa: E731
F_SANS = lambda s: font("DejaVuSansCondensed.ttf", s)  # noqa: E731


def wrap(text, fnt, max_w):
    """Greedy word wrap, returns list of lines (each fits max_w)."""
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


def wrap_to_widths(text, fnt, widths):
    """Wrap text into lines with a different max width per line."""
    words = text.split()
    lines, cur, li = [], "", 0
    max_w = widths[0]
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
            li += 1
            max_w = widths[li] if li < len(widths) else widths[-1]
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, cx, y, text, fnt, fill):
    w = fnt.getlength(text)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


# ---------------------------------------------------------------- icons
# Each icon draws inside a box centred at (cx, cy) with half-size s.
# Stroke widths scale with s so small icons stay bold but not blobby.
def _lw(s):
    return max(2, round(9 * s / 52))


def _lwt(s):
    return max(2, round(6 * s / 52))


def icon_gavel(d, cx, cy, s, col):
    lw, lwt = _lw(s), _lwt(s)
    hx0, hy0 = cx - s * 0.72, cy - s * 0.52
    hx1, hy1 = cx + s * 0.72, cy - s * 0.16
    d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=int(s * 0.14), fill=col)
    for bx in (cx - s * 0.52, cx + s * 0.52):
        d.line([(bx, hy0 + 2), (bx, hy1 - 2)], fill=PAPER, width=lwt)
    d.line([(cx, hy1), (cx, cy + s * 0.6)], fill=col, width=lw)
    d.rounded_rectangle([cx - s * 0.55, cy + s * 0.62, cx + s * 0.55,
                         cy + s * 0.82], radius=int(s * 0.06), fill=col)


def icon_chart_down(d, cx, cy, s, col):
    lw = _lw(s)
    d.line([(cx - s * 0.85, cy + s * 0.7), (cx + s * 0.85, cy + s * 0.7)],
           fill=col, width=lw)
    d.line([(cx - s * 0.85, cy + s * 0.7), (cx - s * 0.85, cy - s * 0.75)],
           fill=col, width=lw)
    pts = [(cx - s * 0.7, cy - s * 0.55), (cx - s * 0.25, cy - s * 0.25),
           (cx + s * 0.15, cy - s * 0.35), (cx + s * 0.6, cy + s * 0.35)]
    d.line(pts, fill=RED, width=lw, joint="curve")
    ax, ay = pts[-1]
    d.polygon([(ax, ay + s * 0.32), (ax - s * 0.3, ay - s * 0.05),
               (ax + s * 0.3, ay - s * 0.05)], fill=RED)


def icon_lock_db(d, cx, cy, s, col):
    lwt = _lwt(s)
    lw = _lw(s)
    d.ellipse([cx - s * 0.55, cy - s * 0.7, cx + s * 0.55, cy - s * 0.25],
              fill=col)
    d.rectangle([cx - s * 0.55, cy - s * 0.48, cx + s * 0.55, cy + s * 0.45],
                fill=col)
    d.ellipse([cx - s * 0.55, cy + s * 0.2, cx + s * 0.55, cy + s * 0.68],
              fill=col)
    d.line([(cx - s * 0.55, cy - s * 0.05), (cx + s * 0.55, cy - s * 0.05)],
           fill=PAPER, width=lwt)
    d.line([(cx - s * 0.55, cy + s * 0.32), (cx + s * 0.55, cy + s * 0.32)],
           fill=PAPER, width=lwt)
    d.line([(cx, cy - s * 0.72), (cx - s * 0.14, cy - s * 0.25),
            (cx + s * 0.1, cy + s * 0.08), (cx - s * 0.08, cy + s * 0.48)],
           fill=RED, width=lw)


def icon_shield_missile(d, cx, cy, s, col):
    lw = _lw(s)
    d.polygon([(cx - s * 0.5, cy - s * 0.65), (cx + s * 0.5, cy - s * 0.65),
               (cx + s * 0.5, cy + s * 0.1), (cx, cy + s * 0.75),
               (cx - s * 0.5, cy + s * 0.1)], fill=col)
    d.polygon([(cx - s * 0.55, cy + s * 0.55), (cx + s * 0.45, cy - s * 0.55),
               (cx + s * 0.62, cy - s * 0.28), (cx - s * 0.32, cy + s * 0.72)],
              fill=RED)
    d.polygon([(cx + s * 0.45, cy - s * 0.55), (cx + s * 0.72, cy - s * 0.62),
               (cx + s * 0.62, cy - s * 0.28)], fill=RED)
    for dx, dy in [(-0.75, -0.45), (0.8, -0.6), (0.85, 0.25), (-0.8, 0.35)]:
        d.line([(cx + dx * s, cy + dy * s),
                (cx + dx * s * 1.3, cy + dy * s * 1.3)],
               fill=RED, width=lw)


def icon_sun_thermo(d, cx, cy, s, col):
    lw = _lw(s)
    d.ellipse([cx - s * 0.85, cy - s * 0.8, cx - s * 0.15, cy - s * 0.1],
              fill=RED)
    for k in range(8):
        a = math.radians(k * 45)
        x1 = cx - s * 0.5 + math.cos(a) * s * 0.45
        y1 = cy - s * 0.45 + math.sin(a) * s * 0.45
        x2 = cx - s * 0.5 + math.cos(a) * s * 0.68
        y2 = cy - s * 0.45 + math.sin(a) * s * 0.68
        d.line([(x1, y1), (x2, y2)], fill=RED, width=lw)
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
    d.polygon([(cx, cy - s * 0.8), (cx + s * 0.45, cy - s * 0.1),
               (cx + s * 0.55, cy + s * 0.35), (cx + s * 0.2, cy + s * 0.75),
               (cx - s * 0.2, cy + s * 0.75), (cx - s * 0.55, cy + s * 0.35),
               (cx - s * 0.45, cy - s * 0.1)], fill=RED)
    d.polygon([(cx, cy - s * 0.15), (cx + s * 0.22, cy + s * 0.15),
               (cx + s * 0.25, cy + s * 0.45), (cx, cy + s * 0.6),
               (cx - s * 0.25, cy + s * 0.45), (cx - s * 0.22, cy + s * 0.15)],
              fill=(255, 214, 64))


def icon_plane(d, cx, cy, s, col):
    lwt = _lwt(s)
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
    for yy in [-0.35, 0.0, 0.35]:
        d.line([(cx - s * 1.02, cy + yy * s), (cx - s * 0.86, cy + yy * s)],
               fill=col, width=lwt)


def icon_candle(d, cx, cy, s, col):
    # memorial candle: lit flame above a plain wax column on a base line
    d.polygon([(cx, cy - s * 0.78), (cx + s * 0.2, cy - s * 0.42),
               (cx + s * 0.16, cy - s * 0.2), (cx, cy - s * 0.08),
               (cx - s * 0.16, cy - s * 0.2), (cx - s * 0.2, cy - s * 0.42)],
              fill=RED)
    d.rectangle([cx - s * 0.2, cy - s * 0.05, cx + s * 0.2, cy + s * 0.68],
                fill=col)
    d.line([(cx - s * 0.45, cy + s * 0.78), (cx + s * 0.45, cy + s * 0.78)],
           fill=col, width=_lw(s))


def icon_bank(d, cx, cy, s, col):
    # classical bank: triangular pediment, three columns, stepped base
    d.polygon([(cx - s * 0.75, cy - s * 0.3), (cx + s * 0.75, cy - s * 0.3),
               (cx, cy - s * 0.78)], fill=col)
    for dx in (-0.5, 0.0, 0.5):
        d.rectangle([cx + dx * s - s * 0.09, cy - s * 0.22,
                     cx + dx * s + s * 0.09, cy + s * 0.5], fill=col)
    d.rectangle([cx - s * 0.75, cy + s * 0.5, cx + s * 0.75, cy + s * 0.62],
                fill=col)
    d.rectangle([cx - s * 0.85, cy + s * 0.68, cx + s * 0.85, cy + s * 0.8],
                fill=col)


def icon_mine(d, cx, cy, s, col):
    # naval mine: spiked sphere, red centre
    for k in range(8):
        a = math.radians(k * 45)
        x1 = cx + math.cos(a) * s * 0.42
        y1 = cy + math.sin(a) * s * 0.42
        x2 = cx + math.cos(a) * s * 0.72
        y2 = cy + math.sin(a) * s * 0.72
        d.line([(x1, y1), (x2, y2)], fill=col, width=_lw(s))
    d.ellipse([cx - s * 0.45, cy - s * 0.45, cx + s * 0.45, cy + s * 0.45],
              fill=col)
    d.ellipse([cx - s * 0.16, cy - s * 0.16, cx + s * 0.16, cy + s * 0.16],
              fill=RED)


def icon_train(d, cx, cy, s, col):
    # front of a train: rounded body, two windows, headlight, rail
    d.rounded_rectangle([cx - s * 0.68, cy - s * 0.6, cx + s * 0.68,
                         cy + s * 0.45], radius=int(s * 0.18), fill=col)
    d.rectangle([cx - s * 0.5, cy - s * 0.38, cx - s * 0.08, cy - s * 0.02],
                fill=PAPER)
    d.rectangle([cx + s * 0.08, cy - s * 0.38, cx + s * 0.5, cy - s * 0.02],
                fill=PAPER)
    d.ellipse([cx - s * 0.14, cy + s * 0.14, cx + s * 0.14, cy + s * 0.42],
              fill=(255, 214, 64))
    for wx in (-0.42, 0.42):
        d.ellipse([cx + wx * s - s * 0.12, cy + s * 0.5,
                   cx + wx * s + s * 0.12, cy + s * 0.74], fill=col)
    d.line([(cx - s * 0.85, cy + s * 0.8), (cx + s * 0.85, cy + s * 0.8)],
           fill=col, width=_lwt(s))


def icon_bars_down(d, cx, cy, s, col):
    # three descending bars + baseline: payrolls shrinking
    lw = _lw(s)
    d.line([(cx - s * 0.85, cy + s * 0.7), (cx + s * 0.85, cy + s * 0.7)],
           fill=col, width=lw)
    for i, h in enumerate((0.95, 0.6, 0.28)):
        bx = cx - s * 0.62 + i * s * 0.55
        d.rectangle([bx, cy + s * 0.6 - h * s, bx + s * 0.34, cy + s * 0.6],
                    fill=col if i < 2 else RED)


ICONS = {
    "gavel": icon_gavel,
    "chart": icon_chart_down,
    "lock": icon_lock_db,
    "shield": icon_shield_missile,
    "sun": icon_sun_thermo,
    "flame": icon_flame,
    "plane": icon_plane,
    "candle": icon_candle,
    "bank": icon_bank,
    "mine": icon_mine,
    "train": icon_train,
    "bars": icon_bars_down,
}

# ---------------------------------------------------------------- stories
# (num, date, region, field, title, fact, why, source, badge, icon)
# date: "FRI" (red chip) — every main story is a Friday event.
# Every figure verified: v3's 7 from the Dec 4 brief (BBC/Reuters/SMH/
# police spokesman/company statement); the 6 new ones verified by web
# search 2026-12-05 (Reuters/The Hindu/IRGC via Al Jazeera/Nikkei/KCNA/
# BLS via Reuters). Riyadh missile = the Houthi cruise missile, second
# night running (Al Jazeera Dec 4 live).
# v5 (Quick 17/25 REWORK): González demoted to ALSO ON — he landed
# Thursday night and gave no Friday address (AP/AFP/Le Temps all agree
# he made no statement); Italy's verified 24-hour general strike
# promoted to #13 (US Embassy Rome alert). Bitcoin reframed to the
# day's own two prices: $51,575 at 05:45 GMT (BBC) and the $42,000 low
# (Binance/Finnhub daily candle) — Quick's "11% since Thursday's
# close" does NOT hold: Thursday's close was $52,853, so $51,575 is
# only 2.4% below it; the 11% was Dec 3's own intraday drop (CoinDesk).
STORIES = [
    (1, "FRI", "UKRAINE", "WAR",
     "KYIV MOURNS ITS 13 DEAD",
     "Flags at half-mast; 13 civilians killed in two days of strikes",
     "A city mourns as the war goes on",
     "Kyiv City Admin. · Reuters", "CONFIRMED", "candle"),
    (2, "FRI", "INDIA", "ECONOMY",
     "INDIA HIKES RATE TO 6.00%",
     "Reserve Bank lifts its repo rate to 6.00%, from 5.50%",
     "Loans cost more for 1.4bn people",
     "RBI · Reuters · Business Std.", "OFFICIAL", "bank"),
    (3, "FRI", "IRAN", "WAR",
     "IRAN: 3 TANKERS HIT MINES",
     "IRGC: 3 tankers struck mines; 2 more turned back",
     "A fifth of world oil passes here",
     "IRGC via Al Jazeera · CBS", "CLAIM", "mine"),
    (4, "FRI", "GLOBAL", "MARKETS",
     "BITCOIN TWO-YEAR LOW",
     "$51,575 at dawn — $42,000 by night",
     "Quantum-code fears keep hitting crypto wallets",
     "BBC · Binance", "CONFIRMED", "chart"),
    (5, "FRI", "PHILIPPINES", "POLITICS",
     "SARA DUTERTE TAKES THE STAND",
     "VP testifies at her own impeachment trial",
     "Verdict due before 18 Dec break",
     "Philstar · Nikkei", "CONFIRMED", "gavel"),
    (6, "FRI", "N. KOREA", "POLITICS",
     "KIM HOME BY TRAIN AT DAWN",
     "Returns from his first state visit to China",
     "Ties with Beijing 'on a higher stage'",
     "KCNA · Reuters", "OFFICIAL", "train"),
    (7, "FRI", "SAUDI ARABIA", "WAR",
     "SAUDIS DOWN HOUTHI MISSILE",
     "Over Riyadh, second night running, coalition says",
     "Air defences hold for a second night",
     "SPA · Gulf News", "OFFICIAL", "shield"),
    (8, "FRI", "AUSTRALIA", "WEATHER",
     "SYDNEY'S FIRST BIG HEATWAVE",
     "Total fire ban; 41.7°C at Sydney Airport",
     "Fire bans across greater Sydney",
     "BoM · Reuters", "CONFIRMED", "sun"),
    (9, "FRI", "UNITED STATES", "JOBS",
     "US PAYROLLS SHRINK BY 6,000",
     "Forecast was +90,000; jobless rate 4.0%",
     "Complicates the Fed's rate call on 9 Dec",
     "BLS · Reuters", "OFFICIAL", "bars"),
    (10, "FRI", "HONG KONG", "CRIME",
     "CHOI MURDER VERDICT",
     "Ex-husband, father, brother guilty; life terms",
     "Three life terms close a gripping case",
     "RTHK · SCMP", "OFFICIAL", "gavel"),
    (11, "FRI", "AUSTRALIA", "RETAIL",
     "WOOLWORTHS HACK",
     "Up to 14m customers' data exposed",
     "Names and addresses taken; no card data",
     "Company statement", "OFFICIAL", "lock"),
    (12, "FRI", "INDONESIA", "UNREST",
     "PAPUA RIOTS",
     "Dozens killed; police put toll at 62",
     "Rumours online sparked the violence",
     "Police · detikNews", "OFFICIAL", "flame"),
    (13, "FRI", "ITALY", "JOBS",
     "ITALY'S 24-HOUR STRIKE",
     "24-hour strike hits trains, flights, schools",
     "Unions want a €300 monthly rise",
     "US Embassy Rome", "CONFIRMED", "train"),
]

# (row_y, row_h, ncols, story indices)
ROWS = [
    (136, 230, 3, [0, 1, 2]),
    (366, 221, 5, [3, 4, 5, 6, 7]),
    (587, 221, 5, [8, 9, 10, 11, 12]),
]

# Numbers strip figures (all verified): 13 Kyiv dead; 6.00% repo;
# 41.7°C Sydney; Papua toll 62 (police); 14m Woolworths. Five figures
# only in v5 (Sindarov dropped — the strip then fits at 16pt; the
# chess score stays in ALSO ON).
NUMBERS = ("13 civilians mourned", "6.00% India repo",
           "41.7°C in Sydney", "Papua toll 62", "14m Woolworths")

# ALSO ON: one line each, 8 items in v5 (was 12 — trimmed for the
# 300px legibility fix; the dropped items were S. Africa storm
# warnings, the Woolworths court ruling, COSAFA U-17 and the Mercosur
# summit; Italy was promoted to main story #13). KOSPI verified by
# Yonhap Dec 4: intraday high +2.98% (5,682.55), close −5.01%
# (5,241.55) — Quick's guessed "2.1% / 0.5%" was wrong on both
# numbers and is NOT used. González is here, not a main story: he
# landed Thursday night (AP/AFP), so he is flagged as such.
ALSO_ON = [
    ("VENEZUELA", "González lands Thu night"),
    ("GAMBIA", "Vote eve: Barrow seeks term"),
    ("UKRAINE", "Rubio to see European aides"),
    ("CHESS", "Sindarov leads Gukesh 5.5–3.5"),
    ("US", "Bolton gets 6 months over files"),
    ("S. KOREA", "Yoon's term cut to 23 yrs"),
    ("KOSPI", "Up 3%, then closes down 5%"),
    ("FAITH", "Hanukkah's first candle lit"),
]

# DATE CHECK: near-miss stories deliberately left out, with true dates.
# All verified: Bitcoin 14% = Thursday (Dec 4 brief); Darfur, England
# flu, Riyadh tower, Gaza force, Buffett — web search 2026-12-05;
# WMO El Niño — Dec 4 brief trap list (2–3 Dec).
DATE_CHECK = ("Bitcoin's 14% plunge (3 Dec) · Darfur drone strike on aid "
              "guesthouse (3 Dec) · England's record flu figures (3 Dec) · "
              "Riyadh tower hit by debris (3 Dec) · Gaza force announced "
              "(3 Dec) · Warren Buffett dies (1 Dec) · WMO El Niño update "
              "(3 Dec)")

# ---------------------------------------------------------------- map
# Schematic world map: continents as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-95, 70), (-80, 62), (-60, 55),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-140, 55), (-155, 60)],
    # Greenland
    [(-45, 60), (-30, 68), (-20, 70), (-35, 76), (-55, 74), (-58, 64)],
    # South America
    [(-80, 10), (-70, 11), (-60, 8), (-50, 0), (-40, -5), (-35, -8),
     (-40, -20), (-50, -30), (-60, -35), (-70, -30), (-73, -20),
     (-75, -15), (-80, -5), (-80, 5)],
    # Europe
    [(-10, 36), (-5, 44), (0, 50), (5, 55), (10, 58), (18, 56), (25, 60),
     (30, 62), (35, 55), (30, 45), (25, 40), (20, 38), (12, 44), (5, 43),
     (0, 38), (-5, 36), (-10, 38)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (45, 11), (50, 10), (48, 0), (42, -10), (38, -20),
     (35, -28), (30, -33), (20, -35), (15, -30), (12, -18), (10, -5),
     (5, 5), (-5, 5), (-10, 8), (-17, 12)],
    # Asia
    [(35, 36), (45, 40), (55, 42), (65, 45), (75, 50), (85, 55), (95, 60),
     (105, 65), (115, 68), (125, 70), (135, 72), (150, 70), (160, 66),
     (170, 60), (162, 55), (155, 50), (145, 45), (140, 40), (130, 35),
     (127, 33), (122, 30), (115, 22), (108, 18), (105, 10), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 13), (77, 8), (75, 15), (70, 20),
     (65, 25), (60, 25), (55, 28), (50, 30), (45, 30), (40, 32)],
    # Australia
    [(113, -22), (120, -15), (130, -12), (135, -12), (142, -11), (147, -19),
     (150, -25), (153, -30), (150, -37), (145, -38), (140, -38),
     (135, -35), (130, -32), (125, -33), (118, -35), (113, -30)],
    # UK
    [(-5, 50), (-2, 52), (0, 53), (-3, 56), (-5, 58), (-7, 55)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (142, 44),
     (140, 45), (138, 40), (135, 34), (132, 33)],
    # New Zealand
    [(167, -45), (170, -42), (174, -38), (177, -38), (175, -42), (170, -46)],
]
# story number -> (lon, lat) pin; nudged slightly where pins cluster.
PINS = {
    1: (30.5, 50.5), 2: (77, 28.6), 3: (330, 866), 4: (-122.4, 37.8),
    5: (418, 874), 6: (424, 854), 7: (46.7, 24.6), 8: (458, 906),
    9: (-77, 38.9), 10: (396, 856), 11: (438, 914), 12: (139, -4.1),
    13: (12.5, 42.5),
}
# pins 3, 5, 6, 8, 10, 11 are given directly in map pixels (crowded
# Asia-Pacific / Gulf cluster); the rest are (lon, lat).
PIN_PIXELS = {3, 5, 6, 8, 10, 11}


def badge_pill(d, x_right, y, label):
    """Draw a coloured verification pill right-aligned at x_right."""
    f = F_SANS_B(10)
    w = int(f.getlength(label)) + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 16], radius=8,
                        fill=BADGE[label])
    d.text((x_right - w / 2, y + 8), label, font=f, fill=WHITE, anchor="mm")
    return w


def draw_cell(d, x0, y0, w, h, story, wide):
    num, date, region, field, title, fact, why, source, badge, icon = story
    pad = 10
    inner = w - 2 * pad
    # ---- top row: number badge + date chip (fixed heights => title tops align)
    if wide:
        chip_h, chip_f = 22, F_SANS_B(13)
        icon_s, tag_f = 24, F_SANS_B(13)
        title_f, title_lh = F_SANS_B(22), 28
        fact_f, fact_lh = F_SANS(18), 21
        why_pf, why_f, why_lh = F_SANS_B(12), F_SANS(14), 17
        src_f, badge_y = F_SANS(13), y0 + h - 24
        y_icon, y_tag = y0 + 60, y0 + 90
        y_title, y_fact, y_why = y0 + 108, y0 + 142, y0 + 188
    else:
        chip_h, chip_f = 20, F_SANS_B(12)
        icon_s, tag_f = 20, F_SANS_B(11)
        title_f, title_lh = F_SANS_B(20), 24
        fact_f, fact_lh = F_SANS(15), 18
        why_pf, why_f, why_lh = F_SANS_B(11), F_SANS(12), 15
        src_f, badge_y = F_SANS(12), y0 + h - 18
        y_icon, y_tag = y0 + 48, y0 + 72
        y_title, y_fact, y_why = y0 + 86, y0 + 138, y0 + 176
    # number badge: red circle, white number
    bx, by = x0 + pad + 11, y0 + 10 + chip_h // 2
    d.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=RED)
    d.text((bx, by), str(num), font=F_SANS_B(13), fill=WHITE, anchor="mm")
    # date chip next to the badge
    chip_col = RED if date == "FRI" else GREY_BLOCK
    cw = int(chip_f.getlength(date)) + 12
    cx0 = bx + 17
    d.rectangle([cx0, y0 + 10, cx0 + cw, y0 + 10 + chip_h], fill=chip_col)
    d.text((cx0 + 6, y0 + 10 + chip_h // 2), date, font=chip_f, fill=WHITE,
           anchor="lm")
    # icon, centred
    ICONS[icon](d, x0 + w // 2, y_icon, icon_s, NAVY)
    # category tag: region + field, coloured by field
    tag = "%s · %s" % (region, field)
    d.text((x0 + pad, y_tag), tag, font=tag_f, fill=TAG_COLOR[field])
    # headline: max 2 lines at a fixed top
    title_lines = wrap(title, title_f, inner)[:2]
    if wide:
        assert len(title_lines) == 1, "wide title %d wraps" % num
    ty = y_title
    for line in title_lines:
        d.text((x0 + pad, ty), line, font=title_f, fill=INK)
        ty += title_lh
    # fact: max 2 lines at a fixed top
    fact_lines = wrap(fact, fact_f, inner)[:2]
    fy = y_fact
    for line in fact_lines:
        d.text((x0 + pad, fy), line, font=fact_f, fill=GREY_TEXT)
        fy += fact_lh
    # why: "WHY IT MATTERS " prefix + flowing text, max 2 lines
    prefix = "WHY IT MATTERS "
    pw = why_pf.getlength(prefix)
    why_lines = wrap_to_widths(why, why_f, [inner - pw, inner])[:2]
    if wide:
        assert len(why_lines) == 1, "wide why %d wraps" % num
    d.text((x0 + pad, y_why), prefix, font=why_pf, fill=RED)
    d.text((x0 + pad + pw, y_why), why_lines[0], font=why_f, fill=GREY_TEXT)
    if len(why_lines) > 1:
        d.text((x0 + pad, y_why + why_lh), why_lines[1], font=why_f,
               fill=GREY_TEXT)
    # source (left) + badge pill (right) on one line at the cell bottom
    d.text((x0 + pad, badge_y + 2), source, font=src_f, fill=GREY_TEXT)
    badge_pill(d, x0 + w - pad, badge_y, badge)
    # overflow guard: nothing may pass the cell bottom
    assert badge_y + 16 <= y0 + h - 2, "cell %d overflows" % num


def render(path):
    img = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(img)

    # ---- masthead (0–100)
    d.rectangle([0, 0, W, 100], fill=NAVY)
    draw_centered(d, W // 2, 8, "THE WORLD IN ONE DAY", F_SERIF_B(42), WHITE)
    draw_centered(d, W // 2, 56, "FRIDAY, 4 DECEMBER 2026", F_SANS_B(21),
                  CREAM)
    draw_centered(d, W // 2, 82,
                  "Kyiv mourns its dead · India's surprise rate hike · "
                  "Iran's mine claim · Sara Duterte takes the stand — "
                  "each dated 4 Dec",
                  F_SANS(14), (176, 190, 214))
    d.rectangle([0, 100, W, 103], fill=RED)

    # ---- numbers strip (103–136): red label + white figures on navy
    d.rectangle([0, 103, W, 136], fill=NAVY)
    f_lab = F_SANS_B(13)
    lab = "FRIDAY IN NUMBERS"
    lab_w = int(f_lab.getlength(lab)) + 16
    d.rectangle([10, 108, 10 + lab_w, 131], fill=RED)
    d.text((10 + 8, 119), lab, font=f_lab, fill=WHITE, anchor="lm")
    f_fig = F_SANS_B(17)
    figs = "  ·  ".join(NUMBERS)
    while f_fig.getlength(figs) > W - 10 - lab_w - 26 and f_fig.size > 12:
        f_fig = F_SANS_B(f_fig.size - 1)
    d.text((10 + lab_w + 12, 119), figs, font=f_fig, fill=WHITE, anchor="lm")

    # ---- story grid: 3 wide cells, then 5 + 5 narrow cells
    for row_y, row_h, ncols, idxs in ROWS:
        wide = ncols == 3
        for ci, si in enumerate(idxs):
            x0 = round(ci * W / ncols)
            x1 = round((ci + 1) * W / ncols)
            cw = x1 - x0
            if ci > 0:
                d.line([(x0, row_y + 8), (x0, row_y + row_h - 8)],
                       fill=CELL_RULE, width=1)
            if row_y > 136:
                d.line([(x0 + 8, row_y), (x1 - 8, row_y)], fill=CELL_RULE,
                       width=1)
            draw_cell(d, x0, row_y, cw, row_h, STORIES[si], wide)

    # ---- map + also-on (808–932)
    d.line([(0, 808), (W, 808)], fill=RULE, width=1)
    f_sec = F_SANS_B(14)
    d.text((10, 816), "WHERE IT HAPPENED · PINS 1–13", font=f_sec, fill=NAVY)
    d.text((516, 816), "ALSO ON FRIDAY 4 DECEMBER · 8 MORE", font=f_sec,
           fill=NAVY)
    # schematic world map, left half
    mx0, my0, mw, mh = 8, 832, 484, 100
    def mxy(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw,
                my0 + (75 - lat) / 130 * mh)
    for poly in CONTINENTS:
        d.polygon([mxy(lon, lat) for lon, lat in poly], fill=MAP_FILL)
    for num, pin in PINS.items():
        if num in PIN_PIXELS:
            px, py = pin
        else:
            px, py = mxy(*pin)
        d.ellipse([px - 10.5, py - 10.5, px + 10.5, py + 10.5], fill=WHITE)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED)
        d.text((px, py), str(num), font=F_SANS_B(11), fill=WHITE,
               anchor="mm")
    # also-on list, right half, two columns of four one-liners
    f_cat = F_SANS_B(13)
    f_item = F_SANS(14)
    col_x = [516, 772]
    for i, (cat, text) in enumerate(ALSO_ON):
        col, row = divmod(i, 4)
        x, y = col_x[col], 834 + row * 22
        d.text((x, y), cat, font=f_cat, fill=TAG_COLOR.get(
            {"CHESS": "POLITICS", "US": "POLITICS", "S. KOREA": "POLITICS",
             "KOSPI": "MARKETS", "UKRAINE": "WAR",
             "FAITH": "WEATHER", "GAMBIA": "POLITICS",
             "VENEZUELA": "POLITICS"}.get(cat, "WAR")))
        d.text((x + f_cat.getlength(cat) + 6, y), text, font=f_item,
               fill=INK)

    # ---- footer (932–1024): date check + badge legend
    d.line([(0, 932), (W, 932)], fill=RULE, width=1)
    f_dc = F_SANS(14)
    dc_lines = wrap("DATE CHECK — not 4 December, so left out: " + DATE_CHECK,
                    f_dc, W - 32)
    y = 940
    for line in dc_lines[:2]:
        # keep the label red on the first line
        if line.startswith("DATE CHECK"):
            lab_w = f_dc.getlength("DATE CHECK — ")
            d.text((16, y), "DATE CHECK — ", font=F_SANS_B(14), fill=RED)
            d.text((16 + lab_w + 4, y), line[len("DATE CHECK — "):], font=f_dc,
                   fill=GREY_TEXT)
        else:
            d.text((16, y), line, font=f_dc, fill=GREY_TEXT)
        y += 18
    # legend: coloured pills + meanings, one line
    legend = [("CONFIRMED", "2+ outlets"), ("OFFICIAL", "govt or court record"),
              ("CLAIM", "one side, unverified"), ("TODAY", "scheduled for 4 Dec")]
    f_leg = F_SANS(12)
    lx, ly = 16, 978
    for label, meaning in legend:
        f_b = F_SANS_B(10)
        pw = int(f_b.getlength(label)) + 12
        d.rounded_rectangle([lx, ly, lx + pw, ly + 16], radius=8,
                            fill=BADGE[label])
        d.text((lx + pw / 2, ly + 8), label, font=f_b, fill=WHITE,
               anchor="mm")
        lx += pw + 5
        tw = f_leg.getlength(meaning)
        d.text((lx, ly + 2), meaning, font=f_leg, fill=GREY_TEXT)
        lx += int(tw) + 14
    d.text((lx, ly + 2), "· drawings are illustrations, not photos",
           font=f_leg, fill=GREY_TEXT)

    # rounded corners on the whole card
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
