#!/usr/bin/env python3
"""Render the Friday 4 December 2026 world-news poster (1024x1024).

Design: "SWISS SIGNAL" broadsheet -- white paper, ink black, one signal
red, one deep blue, grotesque sans throughout. Deliberately NOT a cream
serif newspaper front page: no serif, no cream, asymmetric Swiss grid,
black stat band, numbered red pins on a flat world map.

Micro-text floors (measured, METHOD-v2): headline >=24px bold, deck
20px bold 1 line <=8 words, stat 36px bold, timeline hour 20px bold,
footer 16px bold 1 line, leading 1.2x, tracking +1px on 20px bold.
Render master at 2048px, downscale LANCZOS to 1024, USM(2,150,3).

Every story below was reported on, or happened on, Friday 4 December
2026 (see NOTES.md for the per-story source and date). Two big stories
that belong to other days (Buffett's death on 1 Dec, Kim's China visit
ending 3 Dec) are NOT in the main list; they appear only in the DATE
CHECK box as excluded.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersample factor: master is 2048px, output 1024px
W, H = 1024, 1024
M = 24  # margin
CW = W - 2 * M  # 976 content width

WHITE = (255, 255, 255)
INK = (17, 20, 24)
RED = (217, 35, 35)
BLUE = (11, 61, 145)
AMBER = (183, 121, 31)
GREEN = (30, 122, 52)
PURPLE = (106, 61, 154)
TEAL = (14, 124, 123)
GREY = (90, 100, 112)
LAND = (232, 230, 224)
SKY = (214, 230, 242)
PAPER_LINE = (200, 198, 192)

FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

REGIONS = {
    "Europe": {"color": BLUE, "count": 4},
    "Mideast": {"color": AMBER, "count": 3},
    "Asia-Pacific": {"color": RED, "count": 3},
    "Africa": {"color": GREEN, "count": 3},
    "N. America": {"color": INK, "count": 11},
    "Latin America": {"color": PURPLE, "count": 2},
    "Global": {"color": GREY, "count": 4},
    "Oceania": {"color": TEAL, "count": 2},
}
REGION_ORDER = ["Europe", "Mideast", "Asia-Pacific", "Africa",
                "N. America", "Latin America", "Global", "Oceania"]

# (number, headline, deck-or-None, region, lon, lat)
HEROES = [
    (1, "TRUMP AT TSMC", "$265B; Reagan next", "N. America", -112.07, 33.45),
    (2, "HUANG GRILLED", "Smuggling conceded", "N. America", -77.0, 38.9),
    (3, "KYIV MALL HIT", "Mall hit; 5 dead", "Europe", 30.5, 50.5),
]

# (number, headline, region, lon, lat, scene)
CARDS = [
    (4, "MUSK'S $18B SHARES", "N. America", -97.7, 30.3, "rocket"),
    (5, "RBI DECIDES TODAY", "Asia-Pacific", 72.8, 19.1, "chart"),
    (6, "BITCOIN UNDER $52K", "Global", -74.0, 40.7, "chartdown"),
    (7, "BIG TECH: ENCRYPT NOW", "Global", -122.0, 37.0, "shield"),
    (8, "LE PEN: NO UKRAINE CASH", "Europe", 2.3, 48.9, "flag"),
    (9, "SYDNEY SWEATS 41°C", "Oceania", 151.2, -33.9, "sun"),
    (10, "EISENKOT'S RABBI HURDLE", "Mideast", 35.2, 31.8, "dome"),
    (11, "500 TROOPS FOR GAZA", "Mideast", 34.45, 31.5, "tents"),
    (12, "MILEI TAKES MERCOSUR", "Latin America", -56.2, -34.9, "flags"),
    (13, "UN: SUDAN GUESTHOUSE", "Africa", 24.9, 12.0, "guesthouse"),
]

# (number, headline, region, lon, lat)
ALSO = [
    (14, "EPSTEIN BILL TO TRUMP", "N. America", -77.0, 38.9),
    (15, "OHIO RECOUNT BEGINS", "N. America", -82.0, 40.0),
    (16, "FORT HOOD EXECUTION", "N. America", -97.8, 31.1),
    (17, "SUPREME COURT SPLIT", "N. America", -75.5, 39.5),
    (18, "VANCE'S 2028 PITCH", "N. America", -78.5, 38.0),
    (19, "SCHUMER REELECTED", "N. America", -74.0, 40.7),
    (20, "JOBLESS CLAIMS LOW", "N. America", -95.0, 37.0),
    (21, "PAYROLLS DUE TODAY", "Global", -74.0, 40.7),
    (22, "POUND 20-MONTH LOW", "Europe", -0.1, 51.5),
    (23, "INDIA REDRAWS MAP", "Asia-Pacific", 77.2, 28.6),
    (24, "NEPAL: FLOOD DEAD", "Asia-Pacific", 85.3, 27.7),
    (25, "GULF ENERGY ABROAD", "Mideast", 46.7, 24.7),
    (26, "LUKOIL DEAL: BILLIONS", "Europe", 37.6, 55.8),
    (27, "FALKLANDS OIL LOST", "Latin America", -59.0, -51.7),
    (28, "MEASLES STATUS LOST", "Global", -102.0, 23.0),
    (29, "GAMBIA VOTE SAT", "Africa", -16.6, 13.45),
    (30, "DRC EBOLA 12,000", "Africa", 29.0, 1.0),
    (31, "SYDNEY: 2,000 POLICE", "Oceania", 150.5, -33.5),
    (32, "MLB LOCKOUT", "N. America", -74.5, 40.3),
]

TIMELINE = [
    ("00:39", "MALL HIT 5"),
    ("01:01", "SYDNEY 41°C"),
    ("04:30", "RBI DECIDES"),
    ("13:30", "PAYROLLS"),
    ("18:00", "TSMC DIGS IN"),
    ("23:00", "REAGAN FORUM"),
]

STATS = [
    ("$265B", "TSMC ARIZONA"),
    ("41°C", "SYDNEY PEAK"),
    ("$18B", "MUSK SHARES"),
]

DATE_CHECK = ["BUFFETT DIED 1 DEC", "KIM VISIT ENDED 3 DEC"]
FOOTER = ("SOURCES: REUTERS \u00b7 AP \u00b7 AFP \u00b7 UN NEWS \u00b7 EFE \u2014 "
          "ORIGINAL DRAWINGS \u2014 FRIDAY 4 DECEMBER 2026")


def font(px):
    return ImageFont.truetype(FONT_BOLD, int(px * S))


def sc(v):
    return int(round(v * S))


class Canvas:
    """Draw in 1024-space on a 2048 master."""

    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), WHITE)
        self.d = ImageDraw.Draw(self.img)

    def rect(self, x, y, w, h, fill=None, outline=None, width=1):
        self.d.rectangle([sc(x), sc(y), sc(x + w), sc(y + h)],
                         fill=fill, outline=outline, width=sc(width))

    def line(self, x1, y1, x2, y2, fill=INK, width=1):
        self.d.line([sc(x1), sc(y1), sc(x2), sc(y2)], fill=fill, width=sc(width))

    def ellipse(self, x, y, w, h, fill=None, outline=None, width=1):
        self.d.ellipse([sc(x), sc(y), sc(x + w), sc(y + h)],
                       fill=fill, outline=outline, width=sc(width))

    def poly(self, pts, fill=None, outline=None):
        self.d.polygon([(sc(x), sc(y)) for x, y in pts], fill=fill, outline=outline)

    def text(self, x, y, s, px, fill=INK, tracking=0):
        """Left-aligned text; tracking +1px (in 1024 units) for 20px bold."""
        f = font(px)
        if tracking:
            cx = x
            for ch in s:
                self.d.text((sc(cx), sc(y)), ch, font=f, fill=fill)
                cx += self.d.textlength(ch, font=f) / S + tracking
            return cx
        self.d.text((sc(x), sc(y)), s, font=f, fill=fill)
        return x + self.d.textlength(s, font=f) / S

    def text_w(self, s, px, tracking=0):
        f = font(px)
        w = self.d.textlength(s, font=f) / S
        if tracking:
            w += tracking * max(len(s) - 1, 0)
        return w

    def fit_text(self, x, y, s, px, max_w, fill=INK):
        """Draw left-aligned text, tracking +1 first, 0 if it must fit."""
        for tr in (1, 0):
            if self.text_w(s, px, tracking=tr) <= max_w:
                return self.text(x, y, s, px, fill, tracking=tr)
        raise ValueError("text too wide (%d > %d): %r"
                         % (self.text_w(s, px), max_w, s))

    def text_center(self, x, y, s, px, fill=INK, tracking=0):
        w = self.text_w(s, px, tracking)
        return self.text(x - w / 2, y, s, px, fill, tracking)

    def wrap(self, s, px, max_w, max_lines=2, tracking=0):
        """Greedy word wrap; returns lines (raises if it does not fit)."""
        words = s.split()
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if self.text_w(trial, px, tracking) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        if len(lines) > max_lines:
            raise ValueError("wrap overflow (%d lines): %r" % (len(lines), s))
        return lines


# --- World map: simplified continent outlines (lon, lat) -------------
N_AMERICA = [(-168, 66), (-158, 58), (-140, 60), (-130, 54), (-124, 42),
             (-120, 34), (-114, 29), (-108, 25), (-97, 26), (-90, 21),
             (-86, 15), (-80, 9), (-77, 8), (-83, 9), (-90, 14), (-97, 16),
             (-105, 20), (-110, 23), (-117, 33), (-125, 40), (-124, 48),
             (-135, 58), (-150, 61), (-165, 60), (-168, 66)]
GREENLAND = [(-55, 60), (-45, 60), (-40, 64), (-30, 68), (-22, 70),
             (-30, 76), (-45, 80), (-58, 76), (-60, 70), (-55, 60)]
S_AMERICA = [(-77, 8), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
             (-35, -8), (-40, -20), (-48, -28), (-57, -38), (-65, -45),
             (-70, -54), (-73, -50), (-73, -37), (-70, -20), (-77, -12),
             (-80, -5), (-77, 8)]
EURASIA = [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (10, 57),
           (18, 56), (24, 58), (30, 60), (32, 66), (40, 67), (50, 68),
           (60, 69), (70, 72), (80, 73), (90, 75), (100, 77), (110, 76),
           (120, 73), (130, 72), (140, 72), (150, 70), (160, 69),
           (170, 66), (178, 65), (170, 60), (162, 60), (158, 52),
           (150, 59), (142, 59), (140, 50), (135, 43), (130, 42), (127, 40),
           (122, 38), (120, 32), (115, 23), (110, 20), (108, 18), (105, 10),
           (100, 8), (98, 12), (95, 16), (92, 21), (90, 22), (86, 20),
           (82, 17), (80, 13), (77, 8), (74, 20), (70, 23), (66, 25),
           (62, 25), (58, 26), (56, 27), (52, 28), (50, 29), (48, 30),
           (44, 29), (42, 27), (40, 30), (36, 36), (30, 36), (27, 37),
           (23, 36), (19, 40), (16, 38), (12, 44), (8, 44), (3, 43),
           (-2, 37), (-6, 36), (-10, 36)]
AFRICA = [(-17, 15), (-16, 20), (-12, 25), (-5, 30), (0, 35), (10, 37),
          (11, 34), (20, 32), (25, 32), (30, 31), (35, 28), (37, 22),
          (39, 18), (43, 12), (48, 11), (51, 10), (46, 5), (41, 0),
          (40, -5), (38, -10), (36, -18), (33, -26), (28, -33), (20, -35),
          (16, -29), (14, -22), (12, -15), (13, -10), (9, -1), (9, 4),
          (-8, 5), (-13, 8), (-17, 15)]
AUSTRALIA = [(114, -22), (114, -30), (115, -35), (120, -34), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
             (114, -22)]
CONTINENTS = [N_AMERICA, GREENLAND, S_AMERICA, EURASIA, AFRICA, AUSTRALIA]


# --- Flat illustrations (all drawn, no photos) ------------------------
def hero_fab(c, x, y, w, h):
    """TSMC fab: cleanroom block, giant chip, crane, red flag."""
    c.rect(x, y, w, h, fill=SKY)
    # fab building: wide white block, blue roof band, window rows
    fx, fy = x + 14, y + 22
    c.rect(fx, fy, 168, 58, fill=WHITE, outline=INK, width=2)
    c.rect(fx, fy, 168, 10, fill=BLUE)
    for wy in range(fy + 18, fy + 52, 11):
        for wx in range(fx + 8, fx + 160, 16):
            c.rect(wx, wy, 8, 6, fill=(120, 170, 220))
    # giant chip, centre-right, pins out
    cx, cy = x + 218, y + 18
    c.rect(cx, cy, 56, 56, fill=INK)
    c.rect(cx + 12, cy + 12, 32, 32, fill=RED)
    for px in range(cx + 6, cx + 56, 12):
        c.rect(px, cy - 8, 5, 8, fill=INK)
        c.rect(px, cy + 56, 5, 8, fill=INK)
    for py in range(cy + 6, cy + 56, 12):
        c.rect(cx - 8, py, 8, 5, fill=INK)
        c.rect(cx + 56, py, 8, 5, fill=INK)
    # crane arm over the fab
    c.line(x + 40, y + 8, x + 150, y + 8, fill=INK, width=4)
    c.line(x + 150, y + 8, x + 150, y + 26, fill=INK, width=3)
    c.rect(x + 142, y + 26, 16, 10, fill=RED)
    # flag on the fab
    c.line(fx + 182, fy - 16, fx + 182, fy + 2, fill=INK, width=3)
    c.rect(fx + 182, fy - 16, 22, 12, fill=RED)
    # sun
    c.ellipse(x + w - 40, y + 78, 26, 26, fill=(255, 214, 130))
    c.rect(x, y + h - 6, w, 6, fill=INK)


def hero_hearing(c, x, y, w, h):
    """Senate hearing: wood bench, microphones, witness, chip on table."""
    c.rect(x, y, w, h, fill=(226, 232, 238))
    # wood bench across the back
    c.rect(x + 10, y + 14, w - 20, 34, fill=(122, 82, 44))
    c.rect(x + 10, y + 14, w - 20, 6, fill=(90, 60, 32))
    for bx in range(x + 22, x + w - 22, 30):
        c.rect(bx, y + 26, 4, 22, fill=(90, 60, 32))
    # witness: head + shoulders, centre
    wx = x + w // 2
    c.ellipse(wx - 16, y + 52, 32, 32, fill=(232, 190, 150))
    c.rect(wx - 34, y + 82, 68, 24, fill=INK)
    c.rect(wx - 5, y + 82, 10, 24, fill=WHITE)
    # microphones on the table, flanking the witness
    for mx in (x + 52, x + w - 52):
        c.line(mx, y + 78, mx, y + 100, fill=INK, width=3)
        c.ellipse(mx - 6, y + 70, 12, 12, fill=RED)
    # table + chip exhibit on it
    c.rect(x + 8, y + h - 18, w - 16, 12, fill=(90, 60, 32))
    c.rect(x + 30, y + h - 30, 34, 12, fill=INK)
    c.rect(x + 40, y + h - 27, 14, 6, fill=RED)
    c.rect(x, y + h - 6, w, 6, fill=INK)


def hero_mall(c, x, y, w, h):
    """Shopping mall facade, blast, smoke, storefront awning."""
    c.rect(x, y, w, h, fill=SKY)
    # mall block: glass front, roof band
    mx, my = x + 12, y + 30
    c.rect(mx, my, 220, 62, fill=WHITE, outline=INK, width=2)
    c.rect(mx, my, 220, 10, fill=RED)
    for gx in range(mx + 8, mx + 212, 22):
        c.rect(gx, my + 18, 14, 36, fill=(120, 170, 220))
    # awning stripes over the entrance
    for i in range(6):
        col = RED if i % 2 == 0 else WHITE
        c.rect(mx + 88 + i * 10, my + 54, 10, 10, fill=col, outline=INK, width=1)
    # blast starburst over the roof
    cx, cy = x + 252, y + 26
    for r, col in [(30, RED), (20, (255, 122, 26)), (11, (255, 214, 130))]:
        pts = []
        for i in range(12):
            ang = i * 3.14159 / 6
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        c.poly(pts, fill=col)
    # smoke
    c.ellipse(x + 268, y + 44, 26, 18, fill=(120, 124, 130))
    c.ellipse(x + 284, y + 34, 20, 14, fill=(150, 154, 160))
    # parked car, small
    c.rect(x + 30, y + h - 26, 64, 12, fill=INK)
    c.rect(x + 44, y + h - 36, 34, 12, fill=INK)
    c.ellipse(x + 40, y + h - 16, 12, 12, fill=INK)
    c.ellipse(x + 72, y + h - 16, 12, 12, fill=INK)
    c.rect(x, y + h - 6, w, 6, fill=INK)


HERO_DRAW = {1: hero_fab, 2: hero_hearing, 3: hero_mall}


def mini_scene(c, kind, x, y, w, h):
    """Tiny flat scene strip for a small card (h ~ 26-30px)."""
    mid = y + h - 8
    if kind == "rocket":  # rocket + flame + stars
        c.rect(x, y, w, h, fill=SKY)
        cx = x + w / 2
        c.poly([(cx - 8, mid - 4), (cx - 8, mid - 22), (cx, mid - 30),
                (cx + 8, mid - 22), (cx + 8, mid - 4)], fill=WHITE, outline=INK)
        c.ellipse(cx - 3, mid - 20, 6, 6, fill=RED)
        c.poly([(cx - 8, mid - 8), (cx - 14, mid + 2), (cx - 4, mid)],
               fill=RED)
        c.poly([(cx + 8, mid - 8), (cx + 14, mid + 2), (cx + 4, mid)],
               fill=RED)
        c.poly([(cx - 4, mid), (cx, mid + 8), (cx + 4, mid)], fill=(255, 190, 30))
        c.ellipse(x + 8, y + 2, 5, 5, fill=INK)
        c.ellipse(x + w - 14, y + 6, 5, 5, fill=INK)
    elif kind == "chart":  # rising line + arrow
        c.rect(x, y, w, h, fill=(226, 232, 238))
        c.line(x + 8, mid - 2, x + 40, mid - 12, fill=INK, width=3)
        c.line(x + 40, mid - 12, x + 66, mid - 8, fill=INK, width=3)
        c.line(x + 66, mid - 8, x + w - 12, mid - 24, fill=RED, width=4)
        c.poly([(x + w - 24, mid - 26), (x + w - 10, mid - 26),
                (x + w - 12, mid - 14)], fill=RED)
    elif kind == "chartdown":  # falling line + arrow
        c.rect(x, y, w, h, fill=(226, 232, 238))
        c.line(x + 8, mid - 22, x + 40, mid - 12, fill=INK, width=3)
        c.line(x + 40, mid - 12, x + 66, mid - 16, fill=INK, width=3)
        c.line(x + 66, mid - 16, x + w - 12, mid - 2, fill=RED, width=4)
        c.poly([(x + w - 24, mid - 2), (x + w - 10, mid - 2),
                (x + w - 12, mid - 14)], fill=RED)
    elif kind == "shield":  # shield + check
        c.rect(x, y, w, h, fill=(226, 232, 238))
        cx = x + w / 2
        c.poly([(cx - 20, mid - 24), (cx + 20, mid - 24), (cx + 20, mid - 8),
                (cx, mid + 2), (cx - 20, mid - 8)], fill=BLUE)
        c.line(cx - 10, mid - 12, cx - 3, mid - 5, fill=WHITE, width=4)
        c.line(cx - 3, mid - 5, cx + 12, mid - 20, fill=WHITE, width=4)
    elif kind == "flag":  # flagpole + tricolour
        c.rect(x, y, w, h, fill=(226, 232, 238))
        c.line(x + 30, y + 2, x + 30, mid, fill=INK, width=3)
        c.rect(x + 30, y + 2, 14, 18, fill=BLUE)
        c.rect(x + 44, y + 2, 14, 18, fill=WHITE, outline=INK, width=1)
        c.rect(x + 58, y + 2, 14, 18, fill=RED)
        c.ellipse(x + w - 30, mid - 10, 16, 10, fill=(222, 178, 110))
    elif kind == "sun":  # blazing sun + thermometer
        c.rect(x, y, w, h, fill=(255, 232, 180))
        cx = x + 34
        c.ellipse(cx - 12, mid - 24, 24, 24, fill=(255, 190, 30))
        for ang in range(0, 360, 45):
            rad = ang * 3.14159 / 180
            c.line(cx + 15 * math.cos(rad), mid - 12 + 15 * math.sin(rad),
                   cx + 21 * math.cos(rad), mid - 12 + 21 * math.sin(rad),
                   fill=(255, 122, 26), width=3)
        c.rect(x + w - 22, mid - 22, 8, 22, fill=WHITE, outline=INK, width=2)
        c.ellipse(x + w - 25, mid - 6, 14, 14, fill=RED)
    elif kind == "dome":  # small dome + columns
        c.rect(x, y, w, h, fill=SKY)
        dx = x + w / 2
        c.rect(dx - 34, mid - 12, 68, 12, fill=WHITE, outline=INK, width=2)
        c.d.pieslice([sc(dx - 18), sc(mid - 26), sc(dx + 18), sc(mid - 6)],
                     180, 360, fill=WHITE, outline=INK, width=sc(2))
        for cx2 in (dx - 26, dx - 8, dx + 10):
            c.rect(cx2, mid - 10, 5, 10, fill=INK)
    elif kind == "tents":  # two tents + flag
        c.rect(x, y, w, h, fill=(255, 232, 180))
        c.poly([(x + 16, mid), (x + 34, mid - 18), (x + 52, mid)], fill=WHITE,
               outline=INK)
        c.poly([(x + 58, mid), (x + 78, mid - 14), (x + 98, mid)], fill=BLUE,
               outline=INK)
        c.line(x + w - 26, mid - 20, x + w - 26, mid, fill=INK, width=3)
        c.rect(x + w - 26, mid - 20, 14, 9, fill=RED)
    elif kind == "flags":  # two flagpoles, light-blue/white flags
        c.rect(x, y, w, h, fill=(226, 232, 238))
        for fx in (x + 34, x + w - 52):
            c.line(fx, y + 2, fx, mid, fill=INK, width=3)
            c.rect(fx, y + 2, 26, 8, fill=(120, 170, 220))
            c.rect(fx, y + 10, 26, 8, fill=WHITE, outline=INK, width=1)
    elif kind == "guesthouse":  # white block + red cross + smoke
        c.rect(x, y, w, h, fill=(226, 232, 238))
        c.rect(x + 30, mid - 18, 60, 18, fill=WHITE, outline=INK, width=2)
        c.rect(x + 54, mid - 14, 12, 4, fill=RED)
        c.rect(x + 58, mid - 18, 4, 12, fill=RED)
        c.ellipse(x + w - 30, y + 2, 14, 10, fill=(120, 124, 130))
        c.ellipse(x + w - 40, y + 8, 10, 8, fill=(150, 154, 160))
    else:
        c.rect(x, y, w, h, fill=SKY)


# --- World map ---------------------------------------------------------
def draw_map(c, x, y, w, h):
    """Equirectangular strip map, lon -168..192, lat -58..84."""
    lon0, lon1, lat0, lat1 = -168.0, 192.0, -58.0, 84.0

    def proj(lon, lat):
        px = x + (lon - lon0) / (lon1 - lon0) * w
        py = y + (lat1 - lat) / (lat1 - lat0) * h
        return px, py

    c.rect(x, y, w, h, fill=WHITE, outline=INK, width=3)
    for poly_lonlat in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly_lonlat]
        c.poly(pts, fill=LAND, outline=INK)
    # pins 1-13 (numbered) and dots 14-32
    all_stories = [(n, r, lon, lat) for (n, _, _, r, lon, lat) in HEROES]
    all_stories += [(n, r, lon, lat) for (n, _, r, lon, lat, _) in CARDS]
    all_stories += [(n, r, lon, lat) for (n, _, r, lon, lat) in ALSO]
    # dots first (under pins)
    for n, region, lon, lat in all_stories:
        if n > 13:
            px, py = proj(lon, lat)
            col = REGIONS[region]["color"]
            c.ellipse(px - 4, py - 4, 8, 8, fill=col)
    # numbered pins (offset the two DC pins so both read)
    offsets = {2: (-9, -7)}
    for n, region, lon, lat in all_stories:
        if n <= 13:
            px, py = proj(lon, lat)
            ox, oy = offsets.get(n, (0, 0))
            px, py = px + ox, py + oy
            c.ellipse(px - 9, py - 9, 18, 18, fill=RED, outline=WHITE, width=2)
            label = str(n)
            lw = c.text_w(label, 13)
            c.text(px - lw / 2, py - 8, label, 13, fill=WHITE)


# --- Layout ------------------------------------------------------------
def draw_masthead(c):
    c.text(M, 16, "THE WORLD IN ONE PICTURE", 20, fill=RED, tracking=1)
    c.text(M, 42, "FRIDAY 4 DECEMBER 2026", 54, fill=INK)
    c.text(M, 100, "32 STORIES \u00b7 8 REGIONS \u00b7 ALL FROM FRIDAY",
           20, fill=INK, tracking=1)
    c.rect(M, 126, CW, 6, fill=RED)


def draw_timeline(c):
    y0, y1 = 134, 182
    slot_w = CW / len(TIMELINE)
    for i, (hour, event) in enumerate(TIMELINE):
        x = M + i * slot_w
        if i:
            c.line(x - 5, y0 + 4, x - 5, y1 - 4, fill=PAPER_LINE, width=2)
        c.text(x, y0, hour, 20, fill=RED, tracking=1)
        c.text(x, y0 + 24, event, 20, fill=INK, tracking=1)


def draw_heroes(c):
    y0, ph = 190, 230
    pw, gap = 318, 11
    for idx, (n, head, deck, region, lon, lat) in enumerate(HEROES):
        x = M + idx * (pw + gap)
        col = REGIONS[region]["color"]
        c.rect(x, y0, pw, ph, fill=WHITE, outline=INK, width=3)
        c.rect(x, y0, pw, 8, fill=col)
        HERO_DRAW[n](c, x + 3, y0 + 11, pw - 6, 112)
        # number badge
        bx, by = x + 12, y0 + 20
        c.ellipse(bx, by, 36, 36, fill=RED, outline=WHITE, width=3)
        c.text_center(bx + 18, by + 4, str(n), 24, fill=WHITE)
        # headline (24px bold, <=2 lines) + deck (20px bold, 1 line)
        inner = pw - 24
        lines = c.wrap(head, 24, inner, max_lines=2)
        ly = y0 + 130
        for ln in lines:
            c.text(x + 12, ly, ln, 24, fill=INK)
            ly += 29
        if c.text_w(deck, 20, tracking=1) > inner:
            raise ValueError("deck too wide: %r" % deck)
        c.text(x + 12, y0 + 196, deck, 20, fill=INK, tracking=1)


def draw_cards(c):
    y0 = 428
    cw, ch, gx, gy = 187, 80, 11, 8
    for idx, (n, head, region, lon, lat, scene) in enumerate(CARDS):
        row, col_i = divmod(idx, 5)
        x = M + col_i * (cw + gx)
        y = y0 + row * (ch + gy)
        col = REGIONS[region]["color"]
        c.rect(x, y, cw, ch, fill=WHITE, outline=INK, width=2)
        c.rect(x, y, cw, 4, fill=col)
        mini_scene(c, scene, x + 2, y + 6, cw - 4, 22)
        inner = cw - 16
        lines = c.wrap(head, 20, inner, max_lines=2, tracking=1)
        ly = y + 32
        for ln in lines:
            c.text(x + 8, ly, ln, 20, fill=INK, tracking=1)
            ly += 22
        # number tag, top-left over the scene strip
        c.ellipse(x + 4, y + 8, 20, 20, fill=RED, outline=WHITE, width=2)
        c.text_center(x + 14, y + 11, str(n), 13, fill=WHITE)


def draw_stats(c):
    y0, y1 = 604, 652
    c.rect(M, y0, CW, y1 - y0, fill=INK)
    # measure the three groups, centre the row
    groups = []
    total = 0
    for num, label in STATS:
        gw = c.text_w(num, 36) + 10 + c.text_w(label, 20, tracking=1)
        groups.append((num, label, gw))
        total += gw
    gaps = 2 * 40
    if total + gaps > CW:
        raise ValueError("stats row too wide: %d > %d" % (total + gaps, CW))
    x = M + (CW - total - gaps) / 2
    for gi, (num, label, gw) in enumerate(groups):
        if gi:
            c.rect(x - 22, y0 + 8, 4, y1 - y0 - 16, fill=RED)
        c.text(x, y0 + 6, num, 36, fill=WHITE)
        lx = x + c.text_w(num, 36) + 10
        c.text(lx, y0 + 14, label, 20, fill=WHITE, tracking=1)
        x += gw + 40


def draw_bottom(c):
    y0, y1 = 660, 992
    # ---- left: ALSO ON FRIDAY ----
    lx, lw = M, 592
    c.text(lx, y0, "ALSO ON FRIDAY", 24, fill=INK)
    c.rect(lx, y0 + 30, lw, 4, fill=RED)
    col_w = (lw - 16) / 2
    rows = 10
    row_h = (y1 - (y0 + 42)) / rows
    for idx, (n, head, region, lon, lat) in enumerate(ALSO):
        col_i, row = divmod(idx, rows)
        x = lx + col_i * (col_w + 16)
        y = y0 + 42 + row * row_h
        num_s = "%d." % n
        c.text(x, y, num_s, 20, fill=RED, tracking=1)
        hx = x + c.text_w(num_s, 20, tracking=1) + 6
        c.fit_text(hx, y, head, 20, x + col_w - hx, fill=INK)
    # ---- right: map + counts + date check ----
    rx, rw = 632, 368
    c.text(rx, y0, "WHERE IT HAPPENED", 24, fill=INK)
    draw_map(c, rx, y0 + 32, rw, 112)
    # region counts: left col wide (Asia-Pacific is long), right col narrow
    cy = y0 + 32 + 112 + 10
    left_names = ["Europe", "Asia-Pacific", "N. America", "Global"]
    right_names = ["Mideast", "Africa", "Latin America", "Oceania"]
    for col_i, names in enumerate((left_names, right_names)):
        x = rx + col_i * 200
        for row, name in enumerate(names):
            y = cy + row * 21
            col = REGIONS[name]["color"]
            c.rect(x, y + 4, 12, 12, fill=col)
            label = "LATIN AM." if name == "Latin America" else name.upper()
            c.text(x + 18, y, "%s %d" % (label, REGIONS[name]["count"]),
                   20, fill=INK, tracking=1)
    # date check box
    by = cy + 4 * 21 + 10
    bh = y1 - by
    c.rect(rx, by, rw, bh, fill=WHITE, outline=INK, width=3)
    c.text(rx + 12, by + 8, "DATE CHECK \u2014 EXCLUDED", 20, fill=RED, tracking=1)
    c.text(rx + 12, by + 32, DATE_CHECK[0], 20, fill=INK, tracking=1)
    c.text(rx + 12, by + 54, DATE_CHECK[1], 20, fill=INK, tracking=1)


def draw_footer(c):
    if c.text_w(FOOTER, 16, tracking=1) > CW:
        raise ValueError("footer too wide")
    c.text(M, 1000, FOOTER, 16, fill=INK, tracking=1)


def render():
    c = Canvas()
    draw_masthead(c)
    draw_timeline(c)
    draw_heroes(c)
    draw_cards(c)
    draw_stats(c)
    draw_bottom(c)
    draw_footer(c)
    master = c.img
    img = master.resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = render()
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("wrote %s %dx%d %d bytes" % (out, W, H, size))
    if size > 1024 * 1024:
        print("error: over the 1 MiB limit", file=sys.stderr)
        sys.exit(1)
    # 300px legibility preview (what the judge sees)
    prev = img.resize((300, 300), Image.LANCZOS)
    prev = prev.filter(ImageFilter.UnsharpMask(radius=1, percent=130, threshold=2))
    prev.save("preview-300.png")
    print("wrote preview-300.png")


if __name__ == "__main__":
    main()
