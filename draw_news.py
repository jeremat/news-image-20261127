"""Draw the 27 November 2026 front page, v1 (1024x1024) with PIL.

v1: morning build, cut-off ~09:30 GMT. 32 stories, all happened or first
reported on Friday 27 November 2026 (research in research-v1.md), 13 with
drawn illustrations, following the winning anatomy of the 24 Nov bounty
(winner @sage-finch-75, 75.9%: 40 stories, 10 regions, 13 illustrated,
UTC timeline, map, date check, OFFICIAL/REPORTED/CLAIM tags): masthead
with counts, UTC timeline strip, region tabs, 3 big leads, 10 medium
stories, an ALSO ON briefs list, a WHERE IT HAPPENED map, a numbers band
and a DATE CHECK footer listing the big stories that are NOT from today.

All artwork is drawn in code with PIL primitives — no photographs, no
copied logos, no external assets. Deterministic: fixed text, fixed
geometry, no time, no randomness, no network. Run it here to produce
entry.png; main.py only copies that file.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (248, 243, 230)
INK = (20, 20, 20)
MUTED = (58, 58, 58)
WHITE = (255, 255, 255)
RED = (180, 35, 24)
BLUE = (29, 78, 216)
GREEN = (21, 128, 61)
OCEAN = (191, 227, 240)
LAND = (232, 222, 196)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, fnt, max_w, draw):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def trunc(text, fnt, max_w, draw):
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1]
    return text + "…"


def starburst(draw, cx, cy, r_out, r_in, points, fill):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def shield(draw, x, y, w, h, fill, outline):
    pts = [(x, y), (x + w, y), (x + w, y + h * 0.55),
           (x + w / 2, y + h), (x, y + h * 0.55)]
    draw.polygon(pts, fill=fill, outline=outline, width=3)


# --- pictograms: flat original drawings, in fractions of their box -------

def picto_chart(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(234, 240, 251))
    d.line([x0 + 10, y0 + v - 12, x1 - 8, y0 + v - 12], fill=INK, width=2)
    d.line([x0 + 10, y0 + 8, x0 + 10, y0 + v - 12], fill=INK, width=2)
    for i, (bh, col) in enumerate([(0.28, BLUE), (0.42, BLUE), (0.55, BLUE),
                                   (0.72, GREEN), (0.88, GREEN)]):
        bx = x0 + 22 + i * (u - 44) / 5
        bw = (u - 44) / 5 * 0.6
        d.rectangle([bx, y0 + v - 12 - v * bh, bx + bw, y0 + v - 12],
                    fill=col)
    d.line([x0 + 20, y0 + v * 0.45, x0 + u * 0.55, y0 + v * 0.30,
            x0 + u * 0.9, y0 + v * 0.10], fill=RED, width=4)
    d.polygon([(x0 + u * 0.9, y0 + v * 0.10), (x0 + u * 0.78, y0 + v * 0.08),
               (x0 + u * 0.88, y0 + v * 0.22)], fill=RED)


def picto_globe_heat(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(251, 241, 220))
    cx, cy, r = x0 + u * 0.36, y0 + v * 0.52, min(u, v) * 0.38
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 127, 194))
    d.ellipse([cx - r * 0.55, cy - r * 0.45, cx + r * 0.05, cy + r * 0.10],
              fill=(64, 160, 90))
    d.ellipse([cx + r * 0.20, cy + r * 0.15, cx + r * 0.70, cy + r * 0.65],
              fill=(64, 160, 90))
    # thermometer
    tx = x0 + u * 0.74
    d.rectangle([tx, y0 + v * 0.12, tx + 14, y0 + v * 0.78], fill=WHITE,
                outline=INK, width=2)
    d.rectangle([tx + 3, y0 + v * 0.30, tx + 11, y0 + v * 0.78], fill=RED)
    d.ellipse([tx - 6, y0 + v * 0.72, tx + 20, y0 + v * 0.94], fill=RED,
              outline=INK, width=2)
    d.text((tx + 26, y0 + v * 0.14), "2°C", font=font(SANS_B, 18),
           fill=RED)


def picto_flags_no(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(240, 238, 232))
    for i, col in enumerate([BLUE, (255, 214, 64), RED]):
        px = x0 + u * (0.20 + i * 0.28)
        d.line([px, y0 + v * 0.15, px, y0 + v * 0.88], fill=INK, width=3)
        d.polygon([(px, y0 + v * 0.15), (px + u * 0.22, y0 + v * 0.25),
                   (px, y0 + v * 0.35)], fill=col)
    d.line([x0 + u * 0.62, y0 + v * 0.55, x0 + u * 0.95, y0 + v * 0.88],
           fill=RED, width=8)
    d.line([x0 + u * 0.95, y0 + v * 0.55, x0 + u * 0.62, y0 + v * 0.88],
           fill=RED, width=8)


def picto_tanker(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(251, 239, 234))
    sea_y = y0 + v * 0.62
    d.rectangle([x0, sea_y, x1, y1], fill=(31, 95, 139))
    d.rectangle([x0 + u * 0.14, sea_y - v * 0.16, x0 + u * 0.86,
                 sea_y + v * 0.14], fill=(30, 30, 34))
    for i, col in enumerate([(200, 60, 40), (230, 180, 40),
                             (40, 120, 90)]):
        d.rectangle([x0 + u * (0.20 + i * 0.16), sea_y - v * 0.38,
                     x0 + u * (0.32 + i * 0.16), sea_y - v * 0.16],
                    fill=col)
    starburst(d, x0 + u * 0.82, y0 + v * 0.22, 20, 9, 8, (255, 122, 26))
    starburst(d, x0 + u * 0.82, y0 + v * 0.22, 11, 5, 8, (255, 214, 64))
    for wx in range(0, int(u) - 20, 30):
        d.arc([x0 + wx, sea_y + 6, x0 + wx + 26, sea_y + 22], 180, 360,
              fill=WHITE, width=2)


def picto_cyber(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(230, 244, 242))
    shield(d, x0 + u * 0.24, y0 + v * 0.10, u * 0.24, v * 0.68, BLUE, INK)
    shield(d, x0 + u * 0.55, y0 + v * 0.10, u * 0.24, v * 0.68,
           (15, 118, 110), INK)
    f = font(SANS_B, max(20, int(v * 0.32)))
    d.text((x0 + u * 0.485, y0 + v * 0.22), "+", font=f, fill=INK)
    f2 = font(SANS_B, max(18, int(v * 0.28)))
    d.text((x0 + u * 0.315, y0 + v * 0.28), "✓", font=f2, fill=WHITE)
    d.text((x0 + u * 0.625, y0 + v * 0.28), "✓", font=f2, fill=WHITE)
    for cx, cy in [(0.10, 0.22), (0.90, 0.22), (0.10, 0.60), (0.90, 0.60)]:
        d.ellipse([x0 + u * cx - 4, y0 + v * cy - 4, x0 + u * cx + 4,
                   y0 + v * cy + 4], fill=(15, 118, 110))


def picto_ballot(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(234, 240, 251))
    d.rectangle([x0 + u * 0.22, y0 + v * 0.42, x0 + u * 0.78, y0 + v * 0.88],
                fill=(120, 110, 95), outline=INK, width=2)
    d.rectangle([x0 + u * 0.18, y0 + v * 0.32, x0 + u * 0.82, y0 + v * 0.44],
                fill=(150, 142, 128), outline=INK, width=2)
    d.rectangle([x0 + u * 0.44, y0 + v * 0.36, x0 + u * 0.56, y0 + v * 0.42],
                fill=INK)
    d.rectangle([x0 + u * 0.30, y0 + v * 0.08, x0 + u * 0.48, y0 + v * 0.30],
                fill=WHITE, outline=INK, width=2)
    d.line([x0 + u * 0.33, y0 + v * 0.20, x0 + u * 0.37, y0 + v * 0.26,
            x0 + u * 0.45, y0 + v * 0.12], fill=GREEN, width=3)


def picto_bag(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(251, 239, 234))
    d.polygon([(x0 + u * 0.28, y0 + v * 0.30), (x0 + u * 0.72, y0 + v * 0.30),
               (x0 + u * 0.80, y0 + v * 0.88), (x0 + u * 0.20, y0 + v * 0.88)],
              fill=RED, outline=INK, width=2)
    d.arc([x0 + u * 0.36, y0 + v * 0.08, x0 + u * 0.64, y0 + v * 0.42],
          180, 360, fill=INK, width=3)
    d.text((x0 + u * 0.50, y0 + v * 0.48), "$",
           font=font(SANS_B, max(22, int(v * 0.34))), fill=WHITE,
           anchor="mm")


def picto_coin(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(251, 243, 220))
    cx, cy, r = x0 + u * 0.5, y0 + v * 0.52, min(u, v) * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 193, 7),
              outline=(146, 100, 0), width=3)
    d.text((cx, cy - 2), "₿", font=font(SANS_B, max(26, int(v * 0.42))),
           fill=(120, 80, 0), anchor="mm")
    d.text((x0 + u * 0.08, y0 + v * 0.06), "$61k",
           font=font(SANS_B, max(15, int(v * 0.20))), fill=GREEN)


def picto_jets(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(234, 240, 251))
    for jx, jy, s in [(0.30, 0.42, 1.0), (0.68, 0.60, 0.8)]:
        cx, cy = x0 + u * jx, y0 + v * jy
        w = u * 0.22 * s
        d.polygon([(cx + w, cy - v * 0.10), (cx + w * 0.5, cy + v * 0.06),
                   (cx - w * 0.6, cy + v * 0.02), (cx - w * 0.3, cy - v * 0.06)],
                  fill=(27, 42, 74))
        d.polygon([(cx, cy - v * 0.10), (cx + w * 0.35, cy + v * 0.10),
                   (cx - w * 0.1, cy + v * 0.06)], fill=(60, 80, 120))
    for sx, sy in [(0.12, 0.18), (0.88, 0.15), (0.5, 0.12)]:
        d.ellipse([x0 + u * sx - 2, y0 + v * sy - 2, x0 + u * sx + 2,
                   y0 + v * sy + 2], fill=WHITE)


def picto_blast(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(251, 239, 234))
    starburst(d, x0 + u * 0.5, y0 + v * 0.42, v * 0.42, v * 0.20, 8,
              (255, 122, 26))
    starburst(d, x0 + u * 0.5, y0 + v * 0.42, v * 0.24, v * 0.11, 8,
              (255, 214, 64))
    d.text((x0 + u * 0.5, y0 + v * 0.86), "13 KILLED",
           font=font(SANS_B, max(13, int(v * 0.18))), fill=RED,
           anchor="mm")


def picto_flags(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(234, 245, 236))
    for i, col in enumerate([GREEN, WHITE, RED]):
        px = x0 + u * (0.20 + i * 0.28)
        d.line([px, y0 + v * 0.15, px, y0 + v * 0.88], fill=INK, width=3)
        d.polygon([(px, y0 + v * 0.15), (px + u * 0.22, y0 + v * 0.25),
                   (px, y0 + v * 0.35)], fill=col, outline=INK)
    d.line([x0 + u * 0.12, y0 + v * 0.90, x0 + u * 0.88, y0 + v * 0.90],
           fill=INK, width=2)


def picto_court(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(240, 238, 232))
    d.polygon([(x0 + u * 0.10, y0 + v * 0.30), (x0 + u * 0.90, y0 + v * 0.30),
               (x0 + u * 0.50, y0 + v * 0.08)], fill=(120, 110, 95))
    d.rectangle([x0 + u * 0.12, y0 + v * 0.30, x0 + u * 0.88, y0 + v * 0.38],
                fill=(120, 110, 95))
    for i in range(4):
        cx = x0 + u * (0.20 + i * 0.20)
        d.rectangle([cx - 4, y0 + v * 0.38, cx + 4, y0 + v * 0.82],
                    fill=(150, 142, 128))
    d.rectangle([x0 + u * 0.10, y0 + v * 0.82, x0 + u * 0.90, y0 + v * 0.90],
                fill=(120, 110, 95))


def picto_ball(d, x0, y0, x1, y1):
    u, v = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(234, 245, 236))
    cx, cy = x0 + u * 0.5, y0 + v * 0.52
    d.ellipse([cx - u * 0.36, cy - v * 0.22, cx + u * 0.36, cy + v * 0.22],
              fill=(101, 67, 33), outline=INK, width=2)
    d.line([cx - u * 0.12, cy, cx + u * 0.12, cy], fill=WHITE, width=3)
    for k in range(-2, 3):
        d.line([cx + k * u * 0.045, cy - 5, cx + k * u * 0.045, cy + 5],
               fill=WHITE, width=2)
    d.text((x0 + u * 0.5, y0 + v * 0.88), "13–10",
           font=font(SANS_B, max(14, int(v * 0.20))), fill=INK,
           anchor="mm")


PICTOS = {"chart": picto_chart, "globe": picto_globe_heat,
          "flags_no": picto_flags_no, "tanker": picto_tanker,
          "cyber": picto_cyber, "ballot": picto_ballot, "bag": picto_bag,
          "coin": picto_coin, "jets": picto_jets, "blast": picto_blast,
          "flags": picto_flags, "court": picto_court, "ball": picto_ball}


# --- world map (rough lon/lat polygons, equirectangular) ------------------

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 47), (-70, 42), (-80, 32), (-90, 20), (-105, 20),
     (-115, 30), (-125, 40), (-145, 60), (-168, 66)],
    [(-55, 60), (-45, 60), (-40, 70), (-55, 76), (-60, 70)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-55, -35),
     (-65, -45), (-70, -55), (-75, -40), (-80, -20), (-80, 10)],
    [(-10, 36), (0, 44), (-5, 48), (5, 58), (10, 58), (18, 56), (25, 60),
     (30, 70), (40, 68), (35, 60), (30, 50), (25, 45), (15, 40), (10, 38),
     (0, 36)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 12), (50, 10), (45, 0), (40, -10), (35, -25), (30, -35),
     (20, -35), (15, -25), (12, -10), (8, 4), (-8, 5), (-17, 15)],
    [(40, 68), (60, 70), (80, 73), (100, 77), (120, 73), (140, 72),
     (160, 70), (170, 66), (160, 60), (140, 50), (130, 42), (120, 40),
     (110, 20), (105, 10), (100, 5), (95, 15), (90, 22), (80, 8),
     (75, 20), (65, 25), (55, 26), (50, 30), (45, 30), (40, 40), (40, 68)],
    [(113, -22), (125, -15), (135, -12), (142, -11), (150, -22), (153, -28),
     (150, -37), (140, -38), (130, -32), (120, -34), (113, -22)],
]


def project(lon, lat, x0, y0, x1, y1):
    fx = (lon + 170) / 360.0
    fy = (75 - lat) / 130.0
    return (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))


def draw_map(d, x0, y0, x1, y1, pins):
    d.rectangle([x0, y0, x1, y1], fill=(203, 226, 238))
    for poly in CONTINENTS:
        pts = [project(lon, lat, x0, y0, x1, y1) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(120, 110, 95))
    for num, lon, lat in pins:
        px, py = project(lon, lat, x0, y0, x1, y1)
        r = 10
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=WHITE, width=2)
        d.text((px, py - 1), str(num), font=font(SANS_B, 12), fill=WHITE,
               anchor="mm")


# --- story data (filled from research-v1.md) -----------------------------

LEADS = [
    dict(num=1, region="East Asia", field="Markets",
         kicker="CHINA  •  MARKETS", color=GREEN,
         headline=["CHINA STOCKS", "SURGE +13.8%"],
         picto="chart",
         caption="Beijing vows support; STAR 50 jumps 13.8% in a day.",
         tag="OFFICIAL", source="Reuters"),
    dict(num=2, region="Europe", field="Politics",
         kicker="EU  •  BRUSSELS", color=RED,
         headline=["EU SUMMIT FAILS", "ON €45BN LOAN"],
         picto="flags_no",
         caption="No deal on Ukraine loan or budget; 3 states block it.",
         tag="REPORTED", source="APA / ANI"),
    dict(num=3, region="Global", field="Climate",
         kicker="CLIMATE  •  COPERNICUS", color=(146, 64, 14),
         headline=["EARTH TOPS 2°C", "FOR 7 DAYS"],
         picto="globe",
         caption="First week-long breach; record peak of 2.25°C.",
         tag="OFFICIAL", source="Copernicus"),
]

MEDIUMS = [
    dict(num=4, region="Middle East", field="Markets",
         kicker="OIL  •  HORMUZ", color=(127, 29, 29),
         headline="OIL NEAR $96 ON HORMUZ", picto="tanker",
         caption="Brent near a month high.",
         tag="REPORTED", source="Reuters"),
    dict(num=5, region="Europe", field="Tech",
         kicker="MEDIA  •  CYBER", color=BLUE,
         headline="AFP HIT BY CYBERATTACK", picto="cyber",
         caption="Forum platform taken offline.",
         tag="CONFIRMED", source="Al Jazeera"),
    dict(num=6, region="Oceania", field="Politics",
         kicker="NEW ZEALAND", color=(21, 128, 61),
         headline="NZ HUNG PARLIAMENT", picto="ballot",
         caption="Coalition 65 of 130, one short.",
         tag="OFFICIAL", source="Reuters"),
    dict(num=7, region="North America", field="Markets",
         kicker="BLACK FRIDAY", color=(146, 64, 14),
         headline="BLACK FRIDAY: $12.9BN", picto="bag",
         caption="182.7m shoppers expected.",
         tag="REPORTED", source="Adobe / NRF"),
    dict(num=8, region="Global", field="Markets",
         kicker="CRYPTO", color=(146, 100, 0),
         headline="BITCOIN BACK ABOVE $61K", picto="coin",
         caption="Rebound after record outflows.",
         tag="CONFIRMED", source="Morningstar"),
    dict(num=9, region="East Asia", field="Politics",
         kicker="TAIWAN", color=RED,
         headline="TAIWAN VOTES SATURDAY", picto="jets",
         caption="Final day; 26 jets tracked.",
         tag="CONFIRMED", source="Reuters"),
    dict(num=10, region="Africa", field="Conflict",
         kicker="NIGER", color=(127, 29, 29),
         headline="NIGER ATTACK KILLS 13", picto="blast",
         caption="Sanam compound attacked.",
         tag="CONFIRMED", source="Al Jazeera"),
    dict(num=11, region="Middle East", field="Diplomacy",
         kicker="MECCA PACT", color=GREEN,
         headline="MECCA PACT SEALED", picto="flags",
         caption="Pact with Riyadh, Islamabad.",
         tag="OFFICIAL", source="Reuters"),
    dict(num=12, region="Southeast Asia", field="Justice",
         kicker="THE HAGUE  •  ICC", color=(27, 42, 74),
         headline="DUTERTE TRIAL MONDAY", picto="court",
         caption="Families travel to The Hague.",
         tag="CONFIRMED", source="Reuters"),
    dict(num=13, region="North America", field="Sport",
         kicker="NFL", color=(21, 128, 61),
         headline="BILLS BEAT CHIEFS 13–10", picto="ball",
         caption="57-yard walk-off FG.",
         tag="CONFIRMED", source="Reuters"),
]

# one line each, numbered 14-32 (19 briefs)
BRIEFS = [
    dict(num=14, region="North America", field="Markets",
         text="US futures jump ahead of the half-day session."),
    dict(num=15, region="Global", field="Markets",
         text="Gold +2.7%, silver +7.8% in a sharp rebound."),
    dict(num=16, region="North America", field="Markets",
         text="Dollar eyes 3rd monthly gain; Fed hike 99% priced."),
    dict(num=17, region="South Asia", field="Markets",
         text="Sensex slips as Indian IT stocks pause their rally."),
    dict(num=18, region="East Asia", field="Business",
         text="Meituan Q3 revenue $17.37bn, back in profit."),
    dict(num=19, region="South Asia", field="Markets",
         text="India defence stocks soar; BEML +15–17%."),
    dict(num=20, region="East Asia", field="Economy",
         text="Tokyo core inflation 2.9%, a 16-month high."),
    dict(num=21, region="Europe", field="Tech",
         text="SAP flags security incident; no data breach seen."),
    dict(num=22, region="Global", field="Humanitarian",
         text="FAO/WFP: famine risk rising in 16 hunger hotspots."),
    dict(num=23, region="South Asia", field="Health",
         text="Hetero near approval for generic HIV drug."),
    dict(num=24, region="East Asia", field="Space",
         text="JAXA to recruit new astronauts from April 2027."),
    dict(num=25, region="East Asia", field="Diplomacy",
         text="Seoul repatriates six North Koreans by sea."),
    dict(num=26, region="East Asia", field="Conflict",
         text="China tests Taiwan landing tactics in drill."),
    dict(num=27, region="Oceania", field="Diplomacy",
         text="Australia sanctions two over IRGC-linked arson."),
    dict(num=28, region="Africa", field="Justice",
         text="Obado jailed 25 years for Sharon Otieno murder."),
    dict(num=29, region="Africa", field="Transport",
         text="Blackout strands passengers at OR Tambo airport."),
    dict(num=30, region="Europe", field="Politics",
         text="Spain votes Sunday: what the parties propose."),
    dict(num=31, region="North America", field="Justice",
         text="Canada top court rules on Quebec Bill 21 today."),
    dict(num=32, region="South Asia", field="Business",
         text="Brands shift $254m orders out of Bangladesh."),
]

# (UTC time, short label)
TIMELINE = [
    ("00:30", "AFP cyberattack begins"),
    ("01:20", "Bills beat Chiefs"),
    ("02:10", "NZ final count: hung"),
    ("04:06", "Niger attack reported"),
    ("04:44", "Seoul repatriates 6"),
    ("06:32", "China stocks surge"),
    ("07:08", "Bitcoin above $61k"),
    ("08:53", "Meituan back in profit"),
]

# (big figure, label)
NUMBERS = [
    ("+13.8%", "STAR 50 one-day gain"),
    ("$96", "Brent, near month high"),
    ("$12.9BN", "Black Friday forecast"),
    ("2.25°C", "Record temperature peak"),
    ("65/130", "NZ seats — one short"),
    ("$61K", "Bitcoin reclaimed"),
]

# (what, real date) — 2 columns x 3 rows
DATECHECK = [
    ("Kuwait drone attack", "Thu 26"),
    ("Thanksgiving storm", "Thu 26"),
    ("Hormuz tanker mines", "Thu 26"),
    ("Bank of Korea hike", "Thu 26"),
    ("UK migration 77,000", "Thu 26"),
    ("Sanofi buys Insmed", "Tue 24"),
]

MAP_PINS = [
    (1, 121.5, 31.2),    # Shanghai
    (2, 4.4, 50.8),      # Brussels
    (4, 56.5, 26.5),     # Strait of Hormuz
    (5, 2.3, 48.9),      # Paris
    (6, 174.8, -41.3),   # Wellington
    (7, -74.0, 40.7),    # New York
    (9, 121.6, 25.0),    # Taipei
    (10, 2.5, 14.5),     # Sanam, Niger
    (11, 32.9, 39.9),    # Ankara
    (12, 4.3, 52.1),     # The Hague
    (13, -78.7, 42.8),   # Orchard Park
]

TAG_COLORS = {"CONFIRMED": (21, 128, 61), "REPORTED": (180, 120, 0),
              "CLAIM": (180, 35, 24), "OFFICIAL": (29, 78, 216)}


def tag_line(d, x, y, tag, source, size, show_source=True):
    col = TAG_COLORS.get(tag, MUTED)
    d.ellipse([x, y + 3, x + 8, y + 11], fill=col)
    d.text((x + 12, y), tag, font=font(SANS_B, size), fill=col)
    if not show_source:
        return
    w = d.textlength(tag, font=font(SANS_B, size))
    d.text((x + 12 + w + 6, y), "— " + source, font=font(SANS, size),
           fill=MUTED)


def draw_lead(img, d, s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=INK, width=2)
    d.rectangle([x, y, x + w, y + 26], fill=s["color"])
    d.text((x + 10, y + 3), f"{s['num']}  {s['kicker']}",
           font=font(SANS_B, 15), fill=WHITE)
    hy = y + 34
    for line in s["headline"][:2]:
        d.text((x + 10, hy), line, font=font(SERIF_B, 28), fill=INK)
        hy += 33
    PICTOS[s["picto"]](d, x + 10, y + 104, x + w - 10, y + 186)
    d.rectangle([x + 10, y + 104, x + w - 10, y + 186], outline=INK)
    cap = wrap(s["caption"], font(SANS, 14), w - 20, d)
    if len(cap) > 2:
        print(f"WARNING: lead caption {len(cap)} lines: {s['kicker']}")
    cy = y + 192
    for line in cap[:2]:
        d.text((x + 10, cy), line, font=font(SANS, 14), fill=MUTED)
        cy += 18
    tag_line(d, x + 10, y + h - 24, s["tag"], s["source"], 12)


def draw_medium(img, d, s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=INK, width=2)
    d.text((x + 8, y + 4), f"{s['num']}  {s['kicker']}",
           font=font(SANS_B, 10), fill=s["color"])
    PICTOS[s["picto"]](d, x + 8, y + 20, x + w - 8, y + 62)
    d.rectangle([x + 8, y + 20, x + w - 8, y + 62], outline=INK)
    lines = wrap(s["headline"], font(SERIF_B, 13), w - 16, d)
    hy = y + 68
    for line in lines[:3]:
        d.text((x + 8, hy), line, font=font(SERIF_B, 13), fill=INK)
        hy += 16
    cap = wrap(s["caption"], font(SANS, 11), w - 16, d)
    room = (y + h - 18) - (hy + 2)
    n_cap = max(0, min(2, room // 13))
    cy = hy + 2
    for line in cap[:n_cap]:
        d.text((x + 8, cy), line, font=font(SANS, 11), fill=MUTED)
        cy += 13
    tag_line(d, x + 8, y + h - 16, s["tag"], s["source"], 10,
             show_source=False)


REGION_COLORS = {
    "East Asia": (29, 78, 216), "Europe": (127, 29, 29),
    "Middle East": (146, 64, 14), "Africa": (21, 128, 61),
    "North America": (15, 118, 110), "Oceania": (180, 120, 0),
    "South Asia": (180, 35, 24), "Southeast Asia": (107, 33, 168),
    "Global": (58, 58, 58),
}


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 8, H - 8], outline=INK, width=3)
    all_stories = LEADS + MEDIUMS + BRIEFS
    regions = sorted({s["region"] for s in all_stories})
    fields = {s["field"] for s in all_stories}
    total = len(all_stories)
    # masthead
    d.text((20, 13), "THE WORLD IN ONE DAY", font=font(SANS_B, 13),
           fill=INK)
    d.text((W - 20, 13),
           f"{total} STORIES  ·  {len(regions)} REGIONS  ·  "
           f"{len(fields)} FIELDS",
           font=font(SANS_B, 13), fill=RED, anchor="ra")
    d.text((W // 2, 32), "Friday 27 November 2026",
           font=font(SERIF_B, 52), fill=INK, anchor="ma")
    d.text((W // 2, 92),
           "China stocks surge  •  EU summit fails on €45bn loan  •  "
           "Earth tops 2°C for 7 days",
           font=font(SERIF_I, 15), fill=RED, anchor="ma")
    d.line([20, 112, W - 20, 112], fill=INK, width=2)
    # numbers band
    nw = (W - 40) // len(NUMBERS)
    for i, (big, label) in enumerate(NUMBERS):
        nx = 20 + i * nw
        if i:
            d.line([nx - 6, 120, nx - 6, 158], fill=(180, 170, 150),
                   width=1)
        d.text((nx + 4, 118), big, font=font(SANS_B, 24), fill=RED)
        for j, line in enumerate(wrap(label, font(SANS, 11), nw - 12, d)[:2]):
            d.text((nx + 4, 146 + j * 13), line, font=font(SANS, 11),
                   fill=MUTED)
    d.line([20, 164, W - 20, 164], fill=INK, width=2)
    # UTC timeline strip
    d.text((20, 170), "FRIDAY IN UTC", font=font(SANS_B, 14), fill=INK)
    col_w = (W - 40 - 150) // len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        tx = 180 + i * col_w
        d.text((tx, 170), t, font=font(SANS_B, 14), fill=RED)
        for j, line in enumerate(wrap(label, font(SANS, 12), col_w - 8,
                                      d)[:2]):
            d.text((tx, 188 + j * 14), line, font=font(SANS, 12),
                   fill=MUTED)
    d.line([20, 214, W - 20, 214], fill=INK, width=2)
    # region tabs
    counts = {}
    for s in all_stories:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    tab_x = 20
    for r in sorted(counts, key=lambda k: -counts[k]):
        label = f"{r.upper()} {counts[r]}"
        w = d.textlength(label, font=font(SANS_B, 11)) + 16
        col = REGION_COLORS.get(r, MUTED)
        d.rectangle([tab_x, 220, tab_x + w, 240], fill=col)
        d.text((tab_x + 8, 224), label, font=font(SANS_B, 11),
               fill=WHITE)
        tab_x += w + 6
    # leads
    lead_w, lead_h = 310, 252
    for i, s in enumerate(LEADS):
        draw_lead(img, d, s, 20 + i * (lead_w + 14), 248, lead_w, lead_h)
    # mediums: two rows of five
    med_w = (W - 40 - 4 * 10) // 5
    med_h = 136
    for i, s in enumerate(MEDIUMS):
        row, col = divmod(i, 5)
        draw_medium(img, d, s, 20 + col * (med_w + 10),
                    508 + row * (med_h + 4), med_w, med_h)
    # briefs (left) + map (right)
    d.text((20, 792), "ALSO ON FRIDAY 27 NOVEMBER",
           font=font(SANS_B, 15), fill=INK)
    d.line([20, 810, 660, 810], fill=INK, width=2)
    half = (len(BRIEFS) + 1) // 2
    for col in range(2):
        cx = 20 + col * 325
        for j, b in enumerate(BRIEFS[col * half:(col + 1) * half]):
            by = 816 + j * 10.5
            d.text((cx, by), f"{b['num']}.", font=font(SANS_B, 11),
                   fill=RED)
            d.text((cx + 26, by),
                   trunc(b["text"], font(SANS, 11), 295, d),
                   font=font(SANS, 11), fill=INK)
    d.text((672, 792), "WHERE IT HAPPENED", font=font(SANS_B, 15),
           fill=INK)
    d.line([672, 810, W - 20, 810], fill=INK, width=2)
    draw_map(d, 672, 816, W - 20, 922, MAP_PINS)
    # how-sure legend + date check
    d.line([20, 928, W - 20, 928], fill=INK, width=2)
    d.text((20, 932), "HOW SURE", font=font(SANS_B, 13), fill=INK)
    d.text((20, 948), "OFFICIAL = on the record  •  REPORTED = wires / "
           "outlets  •  CLAIM = one side's account",
           font=font(SANS, 11), fill=MUTED)
    d.text((580, 932), "DATE CHECK — NOT FROM TODAY",
           font=font(SANS_B, 13), fill=INK)
    for i, (what, when) in enumerate(DATECHECK):
        dx = 580 + (i // 3) * 220
        dy = 946 + (i % 3) * 11
        d.text((dx, dy), f"✗  {what}  ({when})", font=font(SANS, 10),
               fill=MUTED)
    # footer
    d.line([20, 980, W - 20, 980], fill=INK, width=2)
    d.text((W // 2, 986),
           "Every story here happened, or was first reported, on Friday "
           "27 November 2026. Scenes are drawn illustrations, not "
           "photographs.",
           font=font(SANS, 11), fill=MUTED, anchor="ma")
    d.text((W // 2, 1001),
           "Sources: Reuters, AP, AFP, BBC, Al Jazeera, Copernicus, "
           "Morningstar, Barron's, Adobe, NRF. Drawn in code; no photos.",
           font=font(SANS, 11), fill=MUTED, anchor="ma")
    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, optimize=True, compress_level=9)
    return out


if __name__ == "__main__":
    path = build()
    print(f"wrote {path} ({path.stat().st_size} bytes)")
