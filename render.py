#!/usr/bin/env python3
"""World Dispatch — Sunday 29 November 2026 (reference-newspaper layout).

A one-page newspaper front page, 1024x1024, drawn entirely with PIL.
35 stories from Mana's 29 Nov 2026 summary (7 regions, outside Indonesia).
Layout follows the reference newspaper Mana sent on 29 Nov ~19:42 WIB
("Friday 27 November 2026", 40 STORIES · 11 REGIONS · 19 FIELDS):
small top line, big serif date, red italic ticker, coloured region tabs,
dark "SUNDAY IN UTC" strip (no invented times), heroes 1-3 + THE DAY IN
NUMBERS sidebar, cards 4-13 (2 rows x 5), briefs 14-35 + WHERE IT
HAPPENED map with numbered pins 1-13, DATE CHECK box, HOW SURE legend,
sources line, navy footer.

Deterministic: no randomness, no timestamps, no network. Rebuilds
byte-identical. This is the build script; main.py only copies the
rendered entry.png to /output/entry.png (stdlib only).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 12  # outer margin
CW = W - 2 * M  # 1000

PAPER = (246, 241, 229)
NAVY = (16, 28, 51)
GOLD = (201, 162, 39)
RED = (168, 30, 38)
INK = (20, 20, 20)
GREY = (90, 90, 90)
GREEN = (30, 125, 79)
YELLOW = (242, 194, 0)
CREAM = (238, 226, 196)
MAPBG = (18, 34, 64)

FB = "/usr/share/fonts/truetype/liberation/"
SERIF_B = FB + "LiberationSerif-Bold.ttf"
SANS_B = FB + "LiberationSans-Bold.ttf"
SANS = FB + "LiberationSans-Regular.ttf"
SANS_I = FB + "LiberationSans-Italic.ttf"

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, int(round(size)))
    return _font_cache[key]


def wrap(d, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, f, fill, maxw, lh, max_lines=None):
    lines = wrap(d, text, f, maxw)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=f, fill=fill)
    return y + len(lines) * lh


def pill(d, x, y, label, bg, fg, size=10):
    """Small rounded badge; returns width."""
    f = font(SANS_B, size)
    w = int(d.textlength(label, font=f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=bg)
    d.text((x + 6, y + 2), label, font=f, fill=fg)
    return w


def num_badge(d, cx, cy, n, r=9):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    f = font(SANS_B, 10)
    t = str(n)
    d.text((cx - d.textlength(t, font=f) / 2, cy - 7), t, font=f,
           fill=(255, 255, 255))


def fact_badge(d, x_right, y, label):
    """Red pill at the top-right of a scene; returns width."""
    f = font(SANS_B, 9)
    w = int(d.textlength(label, font=f)) + 10
    x = x_right - w
    d.rounded_rectangle([x, y, x_right, y + 14], radius=3, fill=RED)
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def header_row(d, x, y, w, city, tag):
    f1, f2 = font(SANS_B, 12), font(SANS_B, 10)
    d.text((x, y), city, font=f1, fill=INK)
    tw = d.textlength(tag, font=f2)
    d.text((x + w - tw, y + 1), tag, font=f2, fill=RED)


def official_pill(d, x_right, y):
    """Small green OFFICIAL pill (right end of the source line)."""
    f = font(SANS_B, 9)
    t = "OFFICIAL"
    w = int(d.textlength(t, font=f)) + 10
    d.rounded_rectangle([x_right - w, y, x_right, y + 14], radius=6,
                        fill=GREEN)
    d.text((x_right - w / 2, y + 2), t, font=f, fill=(255, 255, 255),
           anchor="ma")
    return w


def card_box(d, x0, y0, x1, y1):
    """Thick black box around one whole card (Mana's marker-box style).

    Lines are centred on the card boundary (width 3), drawn AFTER the
    card content so the box sits on the card edge, not over its text.
    Adjacent cards share an edge by passing the same coordinate.
    """
    BLACK = (0, 0, 0)
    d.line([(x0, y0), (x1, y0)], fill=BLACK, width=3)
    d.line([(x0, y1), (x1, y1)], fill=BLACK, width=3)
    d.line([(x0, y0), (x0, y1)], fill=BLACK, width=3)
    d.line([(x1, y0), (x1, y1)], fill=BLACK, width=3)


def sidebar_box(d, x0, y0, x1, y1):
    """Thick 3px box around the whole THE DAY IN NUMBERS sidebar, in
    PAPER cream (Mana correction 29 Nov ~21:47 WIB: "bukan lu ilangin
    garis nya dodol" — the box STAYS, only its colour changes from
    black to the page background, PAPER = (246, 241, 229), the
    definition of the page/card background in this file; CREAM
    (238, 226, 196) is only the map-land fill, not the page
    background). Same geometry as the ref4 black box (x 810-1012,
    y 138-374). Lines are centred on the sidebar boundary (width 3),
    drawn AFTER the sidebar content. Its left edge shares hero 3's
    box right edge, so that shared edge turns cream too; every other
    card 1-13 box stays black. Sidebar content already keeps >=2px
    clear of every side (measured with PIL textbbox).
    """
    d.line([(x0, y0), (x1, y0)], fill=PAPER, width=3)
    d.line([(x0, y1), (x1, y1)], fill=PAPER, width=3)
    d.line([(x0, y0), (x0, y1)], fill=PAPER, width=3)
    d.line([(x1, y0), (x1, y1)], fill=PAPER, width=3)


def card_body(d, x, y, w, headline, summary, why=None,
              hf_size=15, sf_size=11):
    y = text_block(d, x, y, headline, font(SERIF_B, hf_size), INK, w,
                   hf_size + 3, max_lines=2)
    y += 2
    y = text_block(d, x, y, summary, font(SANS, sf_size), (60, 60, 60), w,
                   sf_size + 3, max_lines=3)
    y += 4
    if why:
        # red left bar + "WHY IT MATTERS" + factual one-liner
        y0 = y
        f1 = font(SANS_B, 9)
        f2 = font(SANS, 10)
        lines = wrap(d, "WHY IT MATTERS " + why, f2, w - 8)
        # draw the label in bold red, rest in regular, line by line
        yy = y
        first = True
        for ln in lines[:2]:
            if first:
                lab = "WHY IT MATTERS "
                d.text((x + 8, yy), lab, font=f1, fill=RED)
                lw = d.textlength(lab, font=f1)
                d.text((x + 8 + lw, yy), ln[len(lab):], font=f2, fill=INK)
                first = False
            else:
                d.text((x + 8, yy), ln, font=f2, fill=INK)
            yy += 13
        d.rectangle([x, y0, x + 3, yy - 2], fill=RED)
        y = yy + 2
    f = font(SANS, 10)
    d.text((x, y + 1), "Mana's summary", font=f, fill=GREY)
    official_pill(d, x + w, y)
    return y + 18


class S:
    """Scene painter: draws inside one card's picture box in 0..1 coords."""

    def __init__(self, d, x0, y0, x1, y1):
        self.d = d
        self.x0, self.y0 = x0, y0
        self.w, self.h = x1 - x0, y1 - y0

    def X(self, fx):
        return self.x0 + fx * self.w

    def Y(self, fy):
        return self.y0 + fy * self.h

    def R(self, fx0, fy0, fx1, fy1, fill, outline=None, width=1):
        self.d.rectangle([self.X(fx0), self.Y(fy0), self.X(fx1), self.Y(fy1)],
                         fill=fill, outline=outline, width=width)

    def E(self, fx0, fy0, fx1, fy1, fill, outline=None, width=1):
        self.d.ellipse([self.X(fx0), self.Y(fy0), self.X(fx1), self.Y(fy1)],
                       fill=fill, outline=outline, width=width)

    def EC(self, fx, fy, rx, ry, fill, outline=None, width=1):
        self.d.ellipse([self.X(fx) - rx * self.w, self.Y(fy) - ry * self.h,
                        self.X(fx) + rx * self.w, self.Y(fy) + ry * self.h],
                       fill=fill, outline=outline, width=width)

    def P(self, pts, fill=None, outline=None):
        self.d.polygon([(self.X(a), self.Y(b)) for a, b in pts],
                       fill=fill, outline=outline)

    def LN(self, fx0, fy0, fx1, fy1, fill, width=1):
        self.d.line([self.X(fx0), self.Y(fy0), self.X(fx1), self.Y(fy1)],
                    fill=fill, width=width)

    def cloud(self, fx, fy, s, fill=(255, 255, 255)):
        for dx, dy, rx in [(-0.055, 0.01, 0.045), (0, -0.015, 0.06),
                           (0.055, 0.01, 0.045), (0, 0.02, 0.055)]:
            self.EC(fx + dx * s, fy + dy * s, rx * s, rx * s * 0.55, fill)

    def sun(self, fx, fy, r, fill=(255, 214, 90)):
        self.EC(fx, fy, r, r * self.w / self.h, fill)

    def star5(self, fx, fy, r, fill=(255, 255, 255)):
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((fx + rr * math.cos(ang),
                        fy + rr * math.sin(ang) * self.w / self.h))
        self.P(pts, fill=fill)

    def burst(self, fx, fy, r, fill=(255, 160, 40)):
        pts = []
        for i in range(24):
            ang = i * math.pi / 12
            rr = r if i % 2 == 0 else r * 0.55
            pts.append((fx + rr * math.cos(ang),
                        fy + rr * math.sin(ang) * self.w / self.h))
        self.P(pts, fill=fill)

    def person(self, fx, fy_feet, shirt, skin=(232, 180, 140), s=1.0):
        self.EC(fx, fy_feet - 0.155 * s, 0.028 * s,
                0.028 * s * self.w / self.h, skin)
        self.R(fx - 0.022 * s, fy_feet - 0.125 * s, fx + 0.022 * s,
               fy_feet - 0.045 * s, shirt)
        self.LN(fx - 0.012 * s, fy_feet - 0.045 * s, fx - 0.012 * s, fy_feet,
                (40, 40, 40), width=2)
        self.LN(fx + 0.012 * s, fy_feet - 0.045 * s, fx + 0.012 * s, fy_feet,
                (40, 40, 40), width=2)

    def flagpole(self, fx, fy_top, fy_base):
        self.LN(fx, fy_top, fx, fy_base, (70, 70, 70), width=2)
        self.EC(fx, fy_top, 0.008, 0.008 * self.w / self.h, (212, 175, 55))

    def waves(self, fy, fill=(255, 255, 255), n=4):
        for i in range(n):
            fx = 0.06 + i * 0.24
            self.d.arc([self.X(fx), self.Y(fy) - 4, self.X(fx + 0.14),
                        self.Y(fy) + 6], 200, 340, fill=fill, width=2)

    def drone(self, fx, fy, s=1.0):
        """Small quadcopter drone with four rotors."""
        self.R(fx - 0.03 * s, fy - 0.012 * s, fx + 0.03 * s, fy + 0.012 * s,
               (50, 50, 55))
        self.EC(fx, fy, 0.010 * s, 0.010 * s * self.w / self.h, (220, 40, 40))
        for dx, dy in [(-0.045, -0.02), (0.045, -0.02), (-0.045, 0.02),
                       (0.045, 0.02)]:
            self.LN(fx, fy, fx + dx * s, fy + dy * s, (70, 70, 75), width=2)
            self.LN(fx + dx * s - 0.02 * s, fy + dy * s,
                    fx + dx * s + 0.02 * s, fy + dy * s, (180, 180, 180),
                    width=2)

# ---------------------------------------------------------------- scenes 1-3
def scene1(s):
    """Riyadh night: missile intercepted over a detailed skyline."""
    s.R(0, 0, 1, 1, (24, 34, 66))
    for fx, fy in [(0.06, 0.10), (0.16, 0.06), (0.28, 0.13), (0.38, 0.07),
                   (0.52, 0.12), (0.66, 0.06), (0.74, 0.13), (0.94, 0.09)]:
        s.star5(fx, fy, 0.011, (255, 255, 255))
    s.EC(0.85, 0.15, 0.05, 0.05 * s.w / s.h, (240, 230, 180))
    s.EC(0.875, 0.14, 0.045, 0.045 * s.w / s.h, (24, 34, 66))
    # searchlight beams sweeping up from the rooftops
    s.d.line([s.X(0.18), s.Y(0.62), s.X(0.10), s.Y(0.20)],
             fill=(190, 200, 225), width=3)
    s.d.line([s.X(0.82), s.Y(0.62), s.X(0.90), s.Y(0.18)],
             fill=(190, 200, 225), width=3)
    # skyline: Kingdom Centre tower + blocks + mosque dome/minaret
    s.R(0, 0.62, 1, 1, (12, 18, 38))
    s.R(0.03, 0.74, 0.11, 0.98, (52, 66, 96))
    s.R(0.13, 0.68, 0.23, 0.98, (44, 58, 88))
    s.P([(0.40, 0.98), (0.40, 0.42), (0.48, 0.28), (0.56, 0.42), (0.56, 0.98)],
        fill=(62, 78, 112))
    s.P([(0.44, 0.37), (0.48, 0.29), (0.52, 0.37)], fill=(24, 34, 66))
    s.R(0.60, 0.72, 0.70, 0.98, (48, 62, 92))
    s.R(0.72, 0.66, 0.82, 0.98, (52, 66, 96))
    s.R(0.84, 0.76, 0.92, 0.98, (44, 58, 88))
    s.R(0.94, 0.70, 0.99, 0.98, (52, 66, 96))
    # mosque dome + minaret
    s.E(0.315, 0.68, 0.375, 0.76, (72, 88, 122))
    s.R(0.30, 0.76, 0.39, 0.98, (56, 70, 100))
    s.LN(0.345, 0.68, 0.345, 0.60, (72, 88, 122), width=2)
    s.LN(0.945, 0.70, 0.945, 0.50, (72, 88, 122), width=3)
    s.EC(0.945, 0.49, 0.012, 0.012 * s.w / s.h, (255, 214, 120))
    # lit windows
    for fx in (0.05, 0.085, 0.15, 0.19, 0.43, 0.47, 0.51, 0.53, 0.63, 0.67,
               0.75, 0.79, 0.86, 0.90, 0.96, 0.33, 0.36):
        for fy in (0.76, 0.82, 0.88, 0.94):
            if (int(fx * 100) + int(fy * 100)) % 3:
                s.R(fx, fy, fx + 0.012, fy + 0.02, (255, 214, 120))
    # street level: road + car headlights
    s.R(0, 0.95, 1, 1, (8, 12, 26))
    for fx in (0.10, 0.30, 0.55, 0.78, 0.92):
        s.EC(fx, 0.975, 0.008, 0.008 * s.w / s.h, (255, 240, 180))
    # interceptor trail arcing up to the burst + second trail
    s.LN(0.28, 0.95, 0.52, 0.40, (255, 255, 255), width=3)
    s.LN(0.28, 0.95, 0.52, 0.40, (255, 180, 60), width=1)
    s.LN(0.70, 0.95, 0.60, 0.46, (220, 220, 220), width=2)
    s.burst(0.56, 0.36, 0.085, (255, 160, 40))
    s.burst(0.56, 0.36, 0.05, (255, 220, 90))
    for fx, fy in [(0.46, 0.28), (0.66, 0.30), (0.60, 0.24), (0.50, 0.44)]:
        s.EC(fx, fy, 0.008, 0.008 * s.w / s.h, (255, 200, 100))
    s.cloud(0.24, 0.30, 1.0, fill=(200, 210, 230))
    s.cloud(0.78, 0.52, 0.9, fill=(180, 190, 215))


def scene2(s):
    """Los Angeles quake: leaning tower, cracked road, seismograph."""
    s.R(0, 0, 1, 0.6, (150, 200, 232))
    s.cloud(0.2, 0.12, 1.0)
    s.cloud(0.7, 0.08, 0.9)
    s.sun(0.86, 0.14, 0.05)
    s.R(0, 0.6, 1, 1, (110, 120, 130))
    s.R(0.03, 0.44, 0.12, 0.98, (70, 82, 100))
    s.R(0.14, 0.32, 0.24, 0.98, (60, 72, 92))
    s.P([(0.14, 0.32), (0.19, 0.24), (0.24, 0.32)], fill=(60, 72, 92))
    s.R(0.27, 0.50, 0.37, 0.98, (76, 88, 106))
    s.R(0.40, 0.40, 0.50, 0.98, (66, 78, 96))
    s.R(0.54, 0.52, 0.64, 0.98, (76, 88, 106))
    s.R(0.82, 0.48, 0.92, 0.98, (70, 82, 100))
    # LEANING tower (tilted right) with a jagged crack down its face
    s.P([(0.68, 0.98), (0.68, 0.36), (0.78, 0.30), (0.82, 0.98)],
        fill=(58, 70, 90))
    s.d.line([s.X(0.72), s.Y(0.34), s.X(0.74), s.Y(0.48), s.X(0.71),
              s.Y(0.62), s.X(0.75), s.Y(0.78), s.X(0.73), s.Y(0.95)],
             fill=(20, 22, 28), width=3)
    for fx in (0.05, 0.17, 0.21, 0.30, 0.44, 0.57, 0.85):
        for fy in (0.5, 0.58, 0.66, 0.74, 0.82, 0.9):
            if (int(fx * 100) + int(fy * 100)) % 4:
                s.R(fx, fy, fx + 0.014, fy + 0.025, (190, 220, 240))
    for fy in (0.42, 0.52, 0.62, 0.72, 0.82, 0.92):
        s.R(0.70 + (0.98 - fy) * 0.03, fy, 0.72 + (0.98 - fy) * 0.03,
            fy + 0.02, (190, 220, 240))
    # cracked ground / road in front
    s.R(0, 0.86, 1, 1, (96, 88, 76))
    s.d.line([s.X(0.28), s.Y(0.86), s.X(0.34), s.Y(0.93), s.X(0.30), s.Y(1.0)],
             fill=(30, 26, 22), width=4)
    s.d.line([s.X(0.58), s.Y(0.86), s.X(0.54), s.Y(0.92), s.X(0.60), s.Y(0.97)],
             fill=(30, 26, 22), width=4)
    s.d.line([s.X(0.44), s.Y(0.86), s.X(0.47), s.Y(0.91), s.X(0.43), s.Y(0.96)],
             fill=(30, 26, 22), width=2)
    # dust clouds at the tower base
    s.cloud(0.68, 0.90, 1.2, fill=(210, 195, 170))
    s.cloud(0.80, 0.93, 1.0, fill=(220, 205, 180))
    # seismograph machine ON THE GROUND, right
    s.R(0.86, 0.86, 0.97, 0.97, (70, 70, 78))
    s.R(0.875, 0.875, 0.955, 0.905, (200, 220, 230))
    s.d.line([s.X(0.88), s.Y(0.89), s.X(0.90), s.Y(0.885), s.X(0.91),
              s.Y(0.90), s.X(0.93), s.Y(0.885), s.X(0.95), s.Y(0.89)],
             fill=(176, 32, 32), width=2)
    s.EC(0.915, 0.845, 0.012, 0.012 * s.w / s.h, (200, 200, 200),
         outline=(40, 40, 40), width=1)
    s.LN(0.915, 0.86, 0.915, 0.885, (40, 40, 40), width=1)
    # fallen traffic-light pole, left
    s.LN(0.06, 0.98, 0.24, 0.88, (50, 50, 50), width=4)
    s.R(0.20, 0.84, 0.26, 0.92, (30, 30, 30))
    s.EC(0.23, 0.855, 0.008, 0.008 * s.w / s.h, (220, 40, 40))
    s.EC(0.23, 0.88, 0.008, 0.008 * s.w / s.h, (230, 180, 40))
    s.EC(0.23, 0.905, 0.008, 0.008 * s.w / s.h, (40, 160, 60))
    # tilted palm + two people running
    s.LN(0.10, 0.98, 0.16, 0.62, (60, 45, 25), width=4)
    for dx, dy in [(-0.07, -0.02), (-0.04, -0.07), (0.04, -0.07),
                   (0.07, -0.02), (0, -0.08)]:
        s.LN(0.16, 0.62, 0.16 + dx, 0.62 + dy, (50, 150, 70), width=3)
    s.person(0.42, 0.99, (200, 60, 40), s=0.85)
    s.person(0.50, 0.99, (40, 90, 180), s=0.85)


def scene3(s):
    """Russia-Ukraine drone war: night sky, drone swarm, bursts, city."""
    s.R(0, 0, 1, 1, (22, 30, 60))
    for fx, fy in [(0.05, 0.08), (0.14, 0.14), (0.30, 0.06), (0.45, 0.10),
                   (0.62, 0.07), (0.78, 0.12), (0.90, 0.06), (0.96, 0.16)]:
        s.star5(fx, fy, 0.010, (255, 255, 255))
    s.EC(0.88, 0.13, 0.04, 0.04 * s.w / s.h, (235, 228, 190))
    # drone swarm crossing the sky
    s.drone(0.18, 0.22, s=1.0)
    s.drone(0.34, 0.16, s=0.85)
    s.drone(0.52, 0.24, s=1.1)
    s.drone(0.70, 0.18, s=0.9)
    s.drone(0.84, 0.28, s=0.8)
    # interceptor trails + explosion bursts where drones are hit
    s.LN(0.10, 0.95, 0.34, 0.30, (255, 255, 255), width=2)
    s.LN(0.90, 0.95, 0.70, 0.32, (255, 220, 150), width=2)
    s.burst(0.36, 0.28, 0.075, (255, 160, 40))
    s.burst(0.36, 0.28, 0.045, (255, 220, 90))
    s.burst(0.68, 0.30, 0.06, (255, 140, 30))
    s.burst(0.68, 0.30, 0.035, (255, 210, 80))
    for fx, fy in [(0.28, 0.36), (0.44, 0.22), (0.60, 0.38), (0.76, 0.24)]:
        s.EC(fx, fy, 0.008, 0.008 * s.w / s.h, (255, 200, 100))
    # smoke drifting
    s.cloud(0.30, 0.42, 1.3, fill=(120, 120, 125))
    s.cloud(0.72, 0.44, 1.2, fill=(140, 140, 145))
    s.cloud(0.50, 0.52, 1.0, fill=(110, 110, 115))
    # city skyline below, some windows lit, one building on fire
    s.R(0, 0.62, 1, 1, (14, 20, 40))
    s.R(0.02, 0.72, 0.12, 0.98, (48, 60, 90))
    s.R(0.14, 0.64, 0.26, 0.98, (42, 54, 84))
    s.R(0.28, 0.70, 0.38, 0.98, (52, 64, 94))
    s.R(0.40, 0.60, 0.52, 0.98, (44, 56, 86))
    s.P([(0.54, 0.98), (0.54, 0.52), (0.60, 0.44), (0.66, 0.52), (0.66, 0.98)],
        fill=(56, 70, 100))
    s.R(0.68, 0.68, 0.78, 0.98, (48, 60, 90))
    s.R(0.80, 0.74, 0.90, 0.98, (44, 56, 86))
    s.R(0.92, 0.70, 0.99, 0.98, (50, 62, 92))
    for fx in (0.05, 0.09, 0.17, 0.21, 0.31, 0.35, 0.43, 0.47, 0.58, 0.62,
               0.71, 0.75, 0.83, 0.87, 0.94, 0.97):
        for fy in (0.74, 0.80, 0.86, 0.92):
            if (int(fx * 100) + int(fy * 100)) % 3:
                s.R(fx, fy, fx + 0.012, fy + 0.02, (255, 214, 120))
    # fire on one rooftop + fire engine lights at street level
    s.burst(0.46, 0.60, 0.05, (255, 150, 30))
    s.burst(0.46, 0.60, 0.028, (255, 210, 80))
    s.R(0, 0.95, 1, 1, (8, 12, 26))
    for fx, c in [(0.12, (220, 40, 40)), (0.38, (40, 120, 220)),
                  (0.62, (220, 40, 40)), (0.86, (255, 200, 60))]:
        s.EC(fx, 0.975, 0.009, 0.009 * s.w / s.h, c)

# ---------------------------------------------------------------- scenes 4-8
def scene4(s):
    """Karachi building collapse: tilted block, rubble, crane, rescue crew."""
    s.R(0, 0, 1, 0.55, (165, 185, 208))
    s.cloud(0.2, 0.10, 1.2, fill=(220, 228, 236))
    s.cloud(0.65, 0.07, 1.0, fill=(220, 228, 236))
    s.sun(0.88, 0.12, 0.04)
    # standing blocks behind
    s.R(0.02, 0.42, 0.14, 0.98, (120, 120, 115))
    s.R(0.86, 0.48, 0.98, 0.98, (130, 125, 118))
    for fx in (0.05, 0.09, 0.89, 0.93):
        for fy in (0.52, 0.62, 0.72, 0.82, 0.92):
            s.R(fx, fy, fx + 0.018, fy + 0.03, (200, 210, 225))
    # the collapsed six-storey block, leaning hard, floors pancaked
    s.P([(0.30, 0.98), (0.30, 0.34), (0.44, 0.26), (0.62, 0.62),
         (0.68, 0.98)], fill=(150, 130, 110))
    for i in range(5):
        fy = 0.34 + i * 0.10
        s.LN(0.30 + i * 0.012, fy, 0.56 + i * 0.015, fy - 0.06,
             (110, 95, 80), width=2)
        for fx in (0.34 + i * 0.01, 0.44 + i * 0.01, 0.52 + i * 0.01):
            s.R(fx, fy + 0.02, fx + 0.03, fy + 0.06, (90, 110, 130))
    # snapped concrete slab jutting out + exposed rebar
    s.P([(0.60, 0.62), (0.74, 0.56), (0.78, 0.64), (0.64, 0.70)],
        fill=(170, 155, 135))
    for dx in (-0.02, 0.0, 0.02, 0.04):
        s.LN(0.74 + dx, 0.56, 0.78 + dx, 0.46, (120, 90, 70), width=1)
    # rubble pile at the base
    s.P([(0.18, 0.98), (0.30, 0.78), (0.48, 0.98)], fill=(140, 125, 105))
    s.P([(0.44, 0.98), (0.56, 0.82), (0.72, 0.98)], fill=(155, 140, 118))
    s.R(0.26, 0.88, 0.32, 0.92, (180, 150, 120))
    s.R(0.52, 0.90, 0.58, 0.94, (165, 135, 105))
    s.R(0.36, 0.92, 0.42, 0.96, (190, 165, 135))
    # dust clouds
    s.cloud(0.30, 0.80, 1.3, fill=(215, 200, 175))
    s.cloud(0.60, 0.84, 1.2, fill=(220, 208, 182))
    # tower crane, right, hook over the rubble
    s.LN(0.82, 0.98, 0.82, 0.18, (240, 190, 60), width=4)
    s.LN(0.82, 0.20, 0.98, 0.20, (240, 190, 60), width=3)
    s.LN(0.82, 0.20, 0.66, 0.28, (240, 190, 60), width=3)
    s.LN(0.70, 0.26, 0.70, 0.44, (60, 60, 60), width=2)
    s.R(0.68, 0.44, 0.72, 0.48, (60, 60, 60))
    s.R(0.80, 0.30, 0.88, 0.38, (220, 170, 40))
    # rescue crew: two workers with helmets + stretcher
    s.person(0.24, 0.99, (220, 120, 30), s=0.9)
    s.EC(0.24, 0.815, 0.024, 0.024 * s.w / s.h, (255, 220, 40))
    s.person(0.76, 0.99, (220, 120, 30), s=0.9)
    s.EC(0.76, 0.815, 0.024, 0.024 * s.w / s.h, (255, 220, 40))
    s.R(0.46, 0.92, 0.62, 0.95, (200, 200, 200))
    s.R(0.48, 0.89, 0.60, 0.92, (255, 255, 255))
    # ambulance light bar, far left
    s.R(0.04, 0.90, 0.14, 0.96, (255, 255, 255), outline=(180, 30, 30), width=1)
    s.R(0.06, 0.87, 0.09, 0.90, (220, 30, 30))
    s.R(0.10, 0.87, 0.13, 0.90, (30, 80, 200))
    s.EC(0.065, 0.97, 0.014, 0.014 * s.w / s.h, (30, 30, 30))
    s.EC(0.125, 0.97, 0.014, 0.014 * s.w / s.h, (30, 30, 30))


def scene5(s):
    """DRC displacement: families walk north with bundles, hills, tents."""
    s.R(0, 0, 1, 0.5, (250, 200, 130))
    s.sun(0.86, 0.13, 0.05, fill=(255, 180, 60))
    s.cloud(0.2, 0.10, 0.9, fill=(250, 230, 200))
    # green hills + distant village
    s.P([(0, 0.5), (0.25, 0.36), (0.5, 0.5)], fill=(120, 150, 90))
    s.P([(0.5, 0.5), (0.75, 0.38), (1, 0.5)], fill=(105, 135, 80))
    s.P([(0.62, 0.50), (0.68, 0.42), (0.74, 0.50)], fill=(150, 110, 70))
    s.R(0.63, 0.50, 0.73, 0.55, (170, 140, 100))
    s.R(0, 0.5, 1, 1, (205, 165, 105))
    # dirt road winding to the camp
    s.P([(0.30, 1.0), (0.42, 0.55), (0.52, 0.55), (0.66, 1.0)],
        fill=(190, 150, 100))
    # camp tents on the right
    for tx, tc in [(0.72, (240, 240, 230)), (0.84, (220, 210, 190))]:
        s.P([(tx, 0.78), (tx + 0.07, 0.62), (tx + 0.14, 0.78)], fill=tc)
        s.R(tx + 0.055, 0.72, tx + 0.085, 0.78, (90, 60, 40))
    # families walking with bundles on their heads
    for fx, shirt in [(0.14, (200, 60, 40)), (0.24, (40, 90, 180)),
                      (0.36, (60, 140, 80)), (0.48, (220, 170, 40)),
                      (0.58, (150, 60, 160))]:
        s.person(fx, 0.97, shirt, s=1.0)
        s.E(fx - 0.028, 0.76, fx + 0.028, 0.80, (180, 140, 90))
        s.R(fx - 0.028, 0.755, fx + 0.028, 0.775, (140, 100, 60))
    # child holding a parent's hand + a goat on the roadside
    s.person(0.30, 0.97, (120, 60, 40), s=0.7)
    s.R(0.66, 0.86, 0.72, 0.92, (220, 220, 215))
    s.EC(0.725, 0.85, 0.016, 0.016 * s.w / s.h, (220, 220, 215))
    s.LN(0.66, 0.92, 0.66, 0.97, (200, 200, 195), width=2)
    s.LN(0.71, 0.92, 0.71, 0.97, (200, 200, 195), width=2)
    # acacia tree, left
    s.LN(0.06, 0.98, 0.06, 0.68, (90, 60, 35), width=4)
    s.LN(0.06, 0.72, 0.00, 0.62, (90, 60, 35), width=3)
    s.LN(0.06, 0.70, 0.13, 0.60, (90, 60, 35), width=3)
    s.E(0.00, 0.54, 0.14, 0.62, (90, 140, 60))
    # smoke column far behind the hills
    s.cloud(0.20, 0.30, 1.4, fill=(110, 110, 110))
    s.cloud(0.26, 0.22, 1.1, fill=(140, 140, 140))


def scene6(s):
    """Duterte ICC trial: courtroom in The Hague, bench, scales, flags."""
    s.R(0, 0, 1, 1, (235, 225, 205))
    # wood-panelled wall + ICC emblem circle
    s.R(0, 0, 1, 0.55, (120, 85, 55))
    s.EC(0.50, 0.24, 0.09, 0.09 * s.w / s.h, (212, 175, 55),
         outline=(90, 60, 30), width=2)
    s.EC(0.50, 0.24, 0.055, 0.055 * s.w / s.h, (240, 230, 210))
    s.d.text((s.X(0.50), s.Y(0.24)), "ICC", font=font(SANS_B, 13),
             fill=(30, 60, 110), anchor="mm")
    # flags flanking the emblem: Netherlands + Philippines
    s.flagpole(0.10, 0.10, 0.55)
    s.R(0.10, 0.10, 0.26, 0.30, (174, 28, 40))
    s.R(0.10, 0.17, 0.26, 0.23, (255, 255, 255))
    s.R(0.10, 0.23, 0.26, 0.30, (33, 70, 139))
    s.flagpole(0.74, 0.10, 0.55)
    s.R(0.74, 0.10, 0.90, 0.30, (0, 56, 168))
    s.R(0.74, 0.20, 0.90, 0.30, (206, 17, 38))
    s.P([(0.74, 0.10), (0.82, 0.20), (0.74, 0.30)], fill=(255, 255, 255))
    s.star5(0.765, 0.20, 0.014, (255, 209, 0))
    # judges' bench with three judges
    s.R(0.14, 0.58, 0.86, 0.78, (90, 60, 35))
    s.R(0.14, 0.58, 0.86, 0.63, (60, 40, 22))
    for fx in (0.26, 0.50, 0.74):
        s.person(fx, 0.60, (20, 20, 20), s=1.15)
        s.R(fx - 0.035, 0.47, fx + 0.035, 0.60, (20, 20, 20))
    # witness stand + dock, left and right
    s.R(0.02, 0.72, 0.12, 0.92, (150, 115, 75))
    s.person(0.07, 0.74, (60, 90, 140), s=0.9)
    s.R(0.88, 0.72, 0.98, 0.92, (150, 115, 75))
    s.person(0.93, 0.74, (120, 40, 40), s=0.9)
    # scales of justice on the bench + gavel
    s.LN(0.50, 0.63, 0.50, 0.55, (212, 175, 55), width=2)
    s.LN(0.44, 0.55, 0.56, 0.55, (212, 175, 55), width=2)
    s.P([(0.44, 0.55), (0.42, 0.60), (0.46, 0.60)], fill=(212, 175, 55))
    s.P([(0.56, 0.55), (0.54, 0.60), (0.58, 0.60)], fill=(212, 175, 55))
    s.R(0.60, 0.80, 0.70, 0.84, (90, 60, 35))
    s.LN(0.65, 0.80, 0.72, 0.74, (90, 60, 35), width=3)
    s.R(0.71, 0.71, 0.76, 0.75, (60, 40, 22))
    # floor + seated observers
    s.R(0, 0.92, 1, 1, (180, 160, 130))
    s.person(0.20, 0.99, (40, 120, 80), s=0.85)
    s.person(0.34, 0.99, (200, 170, 40), s=0.85)
    s.person(0.80, 0.99, (90, 60, 140), s=0.85)


def scene7(s):
    """Netanyahu unity offer: two leaders shake hands, Knesset, Israel flag."""
    s.R(0, 0, 1, 0.55, (146, 196, 228))
    s.cloud(0.18, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    s.sun(0.88, 0.12, 0.04)
    # Knesset-style building with columns, right
    s.R(0.58, 0.48, 0.98, 0.90, (220, 210, 190))
    s.P([(0.56, 0.48), (0.78, 0.34), (1.0, 0.48)], fill=(190, 170, 140))
    for fx in (0.62, 0.71, 0.80, 0.89):
        s.R(fx, 0.52, fx + 0.035, 0.90, (240, 235, 225))
    s.R(0.58, 0.48, 0.98, 0.52, (200, 185, 155))
    # Israel flag on a pole, left — blue stripes + Star of David
    s.flagpole(0.08, 0.10, 0.90)
    s.R(0.08, 0.10, 0.44, 0.34, (255, 255, 255))
    s.R(0.08, 0.10, 0.44, 0.145, (0, 56, 184))
    s.R(0.08, 0.295, 0.44, 0.34, (0, 56, 184))
    s.star5(0.26, 0.22, 0.022, (0, 56, 184))
    s.star5(0.26, 0.22, 0.012, (255, 255, 255))
    # olive tree, far left
    s.LN(0.05, 0.95, 0.05, 0.62, (90, 60, 35), width=3)
    s.E(0.01, 0.52, 0.10, 0.62, (110, 150, 80))
    # two leaders shaking hands at centre
    s.person(0.38, 0.92, (30, 60, 120), s=1.25)
    s.person(0.56, 0.92, (120, 30, 30), s=1.25)
    s.LN(0.40, 0.80, 0.47, 0.78, (232, 180, 140), width=3)
    s.LN(0.54, 0.80, 0.47, 0.78, (232, 180, 140), width=3)
    s.EC(0.47, 0.775, 0.012, 0.012 * s.w / s.h, (232, 180, 140))
    # negotiation table with documents + microphones
    s.R(0.28, 0.90, 0.66, 0.97, (110, 75, 45))
    s.R(0.34, 0.86, 0.44, 0.90, (255, 255, 255))
    s.LN(0.36, 0.875, 0.42, 0.875, (40, 40, 40), width=1)
    s.R(0.52, 0.86, 0.62, 0.90, (255, 255, 255))
    s.LN(0.54, 0.875, 0.60, 0.875, (40, 40, 40), width=1)
    for fx in (0.48, 0.66):
        s.LN(fx, 0.90, fx, 0.84, (40, 40, 40), width=1)
        s.EC(fx, 0.835, 0.008, 0.008 * s.w / s.h, (30, 30, 30))
    # small table flags: Israel + a second blue-white flag
    for fx in (0.30, 0.64):
        s.LN(fx, 0.90, fx, 0.82, (70, 70, 70), width=1)
        s.R(fx, 0.82, fx + 0.05, 0.87, (255, 255, 255),
            outline=(0, 56, 184), width=1)
        s.R(fx, 0.82, fx + 0.05, 0.833, (0, 56, 184))
        s.R(fx, 0.857, fx + 0.05, 0.87, (0, 56, 184))
    s.R(0, 0.90, 1, 1, (150, 140, 120))


def scene8(s):
    """Spain election: ballot box, Spanish flag, voter queue, town hall."""
    s.R(0, 0, 1, 0.55, (146, 196, 228))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.07, 0.9)
    s.sun(0.88, 0.13, 0.04)
    # town hall with roof + VOTE sign
    s.R(0.04, 0.44, 0.96, 0.95, (220, 210, 190))
    s.P([(0.02, 0.44), (0.50, 0.28), (0.98, 0.44)], fill=(140, 60, 50))
    s.R(0.44, 0.62, 0.56, 0.95, (90, 60, 40))
    s.R(0.08, 0.50, 0.20, 0.58, (255, 255, 255), outline=(60, 60, 60), width=1)
    s.d.line([s.X(0.10), s.Y(0.55), s.X(0.13), s.Y(0.52), s.X(0.18), s.Y(0.46)],
             fill=(30, 140, 60), width=3)
    s.R(0.80, 0.50, 0.92, 0.58, (255, 255, 255), outline=(60, 60, 60), width=1)
    s.d.line([s.X(0.82), s.Y(0.55), s.X(0.85), s.Y(0.52), s.X(0.90), s.Y(0.46)],
             fill=(30, 140, 60), width=3)
    # Spanish flag on the roof — red-yellow-red
    s.flagpole(0.50, 0.08, 0.30)
    s.R(0.50, 0.08, 0.74, 0.26, (198, 12, 48))
    s.R(0.50, 0.125, 0.74, 0.215, (255, 194, 0))
    s.R(0.55, 0.155, 0.59, 0.185, (198, 12, 48))
    # ballot box on a table — bigger, with slot + seal + paper going in
    s.R(0.12, 0.80, 0.32, 0.90, (150, 110, 70))
    s.R(0.14, 0.72, 0.30, 0.80, (220, 220, 220), outline=(60, 60, 60), width=1)
    s.LN(0.20, 0.72, 0.25, 0.72, (60, 60, 60), width=2)
    s.EC(0.27, 0.76, 0.012, 0.012 * s.w / s.h, (178, 34, 52))
    s.P([(0.19, 0.60), (0.27, 0.60), (0.25, 0.72), (0.21, 0.72)],
        fill=(255, 255, 255), outline=(60, 60, 60))
    # voting booth with red curtain, right
    s.R(0.86, 0.66, 0.98, 0.95, (170, 40, 40))
    s.R(0.88, 0.66, 0.96, 0.95, (120, 25, 25))
    s.R(0.86, 0.64, 0.98, 0.68, (190, 60, 60))
    # queue of five voters holding ballot papers
    for i, (fx, shirt) in enumerate([(0.40, (200, 60, 40)), (0.52, (40, 90, 180)),
                                     (0.64, (60, 140, 80)), (0.74, (220, 170, 40)),
                                     (0.84, (150, 60, 160))]):
        s.person(fx, 0.97, shirt, s=1.0)
        s.R(fx + 0.028, 0.74, fx + 0.075, 0.82, (255, 255, 255),
            outline=(60, 60, 60), width=1)
        s.LN(fx + 0.04, 0.77, fx + 0.065, 0.77, (40, 40, 40), width=1)

# ---------------------------------------------------------------- scenes 9-13
def scene9(s):
    """Indiana bank closure: columned bank, CLOSED sign, dollar, queue."""
    s.R(0, 0, 1, 0.55, (146, 196, 228))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.07, 0.9)
    s.sun(0.88, 0.12, 0.04)
    # bank building with pediment + tall columns
    s.R(0.08, 0.44, 0.92, 0.95, (215, 205, 185))
    s.P([(0.06, 0.44), (0.50, 0.28), (0.94, 0.44)], fill=(150, 140, 120))
    s.EC(0.50, 0.40, 0.035, 0.035 * s.w / s.h, (212, 175, 55))
    s.d.text((s.X(0.50), s.Y(0.40)), "$", font=font(SANS_B, 12),
             fill=(120, 90, 10), anchor="mm")
    for fx in (0.14, 0.28, 0.42, 0.56, 0.70, 0.84):
        s.R(fx, 0.46, fx + 0.035, 0.95, (240, 235, 220))
        s.R(fx - 0.005, 0.46, fx + 0.04, 0.49, (225, 218, 200))
    # dark doorway with a big CLOSED sign
    s.R(0.44, 0.66, 0.56, 0.95, (40, 40, 45))
    s.R(0.44, 0.70, 0.56, 0.80, (255, 255, 255), outline=(176, 32, 32), width=2)
    s.d.text((s.X(0.50), s.Y(0.75)), "CLOSED", font=font(SANS_B, 7),
             fill=(176, 32, 32), anchor="mm")
    # gold dollar coin, big, left of the door + coin stack
    s.EC(0.24, 0.78, 0.05, 0.05 * s.w / s.h, (255, 205, 60),
         outline=(180, 130, 20), width=2)
    s.d.text((s.X(0.24), s.Y(0.78)), "$", font=font(SANS_B, 14),
             fill=(140, 100, 10), anchor="mm")
    s.R(0.68, 0.90, 0.80, 0.95, (255, 205, 60), outline=(180, 130, 20), width=1)
    s.R(0.70, 0.85, 0.78, 0.90, (255, 215, 90), outline=(180, 130, 20), width=1)
    s.EC(0.74, 0.815, 0.028, 0.028 * s.w / s.h, (255, 205, 60),
         outline=(180, 130, 20), width=1)
    # worried depositors queueing outside
    for fx, shirt in [(0.10, (200, 60, 40)), (0.20, (40, 90, 180)),
                      (0.86, (60, 140, 80)), (0.94, (220, 170, 40))]:
        s.person(fx, 0.99, shirt, s=0.95)
    # steps + fallen papers
    s.R(0, 0.95, 1, 1, (170, 160, 140))
    s.R(0.30, 0.96, 0.38, 0.985, (255, 255, 255))
    s.R(0.62, 0.97, 0.70, 0.995, (255, 255, 255))


def scene10(s):
    """Palmeiras wins Copa Libertadores: stadium, trophy, green shirts."""
    s.R(0, 0, 1, 0.45, (110, 150, 200))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    s.sun(0.86, 0.11, 0.04)
    # stadium bowl with floodlights
    s.P([(0, 0.45), (1, 0.45), (0.92, 0.62), (0.08, 0.62)], fill=(220, 220, 215))
    s.R(0.04, 0.45, 0.96, 0.52, (60, 80, 110))
    for fx in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82):
        s.R(fx, 0.46, fx + 0.05, 0.51, (255, 220, 120))
    for fx in (0.06, 0.94):
        s.LN(fx, 0.45, fx, 0.28, (60, 60, 60), width=3)
        s.EC(fx, 0.27, 0.03, 0.03 * s.w / s.h, (255, 240, 180))
        s.EC(fx, 0.27, 0.05, 0.05 * s.w / s.h, (255, 240, 180))
    # crowd dots in the stands
    for fx in (0.12, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.88):
        for fy, c in [(0.55, (200, 60, 40)), (0.58, (255, 255, 255)),
                      (0.55, (40, 120, 60))]:
            s.EC(fx, fy, 0.008, 0.008 * s.w / s.h, c)
    # green pitch
    s.R(0, 0.62, 1, 1, (40, 140, 60))
    s.LN(0.50, 0.62, 0.50, 1.0, (255, 255, 255), width=2)
    s.EC(0.50, 0.82, 0.09, 0.09 * s.w / s.h, (255, 255, 255),
         outline=(255, 255, 255), width=2)
    # goal, left, with net
    s.LN(0.04, 0.70, 0.04, 0.88, (255, 255, 255), width=3)
    s.LN(0.04, 0.70, 0.16, 0.70, (255, 255, 255), width=3)
    s.LN(0.16, 0.70, 0.16, 0.88, (255, 255, 255), width=2)
    # ball on the spot + players in green celebrating
    s.EC(0.50, 0.90, 0.02, 0.02 * s.w / s.h, (255, 255, 255),
         outline=(40, 40, 40), width=1)
    s.person(0.30, 0.97, (0, 130, 60), s=1.15)
    s.person(0.42, 0.97, (0, 130, 60), s=1.15)
    s.person(0.62, 0.97, (0, 130, 60), s=1.15)
    s.person(0.74, 0.97, (220, 220, 220), s=1.15)
    # captain lifting the gold trophy
    s.person(0.52, 0.97, (0, 130, 60), s=1.25)
    s.LN(0.52, 0.76, 0.52, 0.66, (232, 180, 140), width=3)
    s.E(0.485, 0.56, 0.555, 0.66, (255, 205, 60), outline=(180, 130, 20), width=2)
    s.LN(0.485, 0.60, 0.465, 0.58, (255, 205, 60), width=2)
    s.LN(0.555, 0.60, 0.575, 0.58, (255, 205, 60), width=2)
    s.R(0.505, 0.66, 0.535, 0.70, (255, 205, 60))
    # confetti rain
    for fx, fy, c in [(0.12, 0.20, (255, 60, 60)), (0.26, 0.14, (255, 220, 60)),
                      (0.40, 0.22, (60, 160, 255)), (0.56, 0.16, (255, 60, 60)),
                      (0.70, 0.24, (60, 200, 90)), (0.84, 0.14, (255, 220, 60)),
                      (0.94, 0.26, (255, 60, 60)), (0.34, 0.30, (60, 160, 255))]:
        s.R(fx, fy, fx + 0.018, fy + 0.012, c)


def scene11(s):
    """El Nino floods: submerged street, rescue boat, rain, sandbags."""
    s.R(0, 0, 1, 0.5, (110, 130, 155))
    s.cloud(0.2, 0.08, 1.4, fill=(195, 200, 208))
    s.cloud(0.65, 0.05, 1.2, fill=(195, 200, 208))
    s.cloud(0.45, 0.18, 1.0, fill=(205, 210, 216))
    # half-submerged houses, one roof only
    s.R(0.04, 0.42, 0.30, 0.72, (170, 120, 80))
    s.P([(0.02, 0.42), (0.17, 0.30), (0.32, 0.42)], fill=(140, 60, 50))
    s.R(0.13, 0.55, 0.21, 0.72, (70, 50, 40))
    s.R(0.70, 0.46, 0.96, 0.74, (120, 140, 170))
    s.P([(0.68, 0.46), (0.83, 0.34), (0.98, 0.46)], fill=(90, 60, 60))
    s.R(0.79, 0.58, 0.87, 0.74, (70, 50, 40))
    s.P([(0.52, 0.66), (0.62, 0.58), (0.72, 0.66)], fill=(150, 70, 60))
    # leaning palm, half-submerged
    s.LN(0.38, 0.72, 0.44, 0.48, (60, 45, 25), width=4)
    for dx, dy in [(-0.06, -0.03), (-0.03, -0.07), (0.04, -0.06),
                   (0.06, -0.02)]:
        s.LN(0.44, 0.48, 0.44 + dx, 0.48 + dy, (50, 150, 70), width=3)
    # flood water
    s.R(0, 0.68, 1, 1, (70, 120, 150))
    s.waves(0.78, fill=(200, 225, 235), n=4)
    s.waves(0.9, fill=(200, 225, 235), n=4)
    # submerged car: roof + antenna poke out of the water
    s.R(0.08, 0.74, 0.20, 0.80, (180, 60, 50))
    s.R(0.11, 0.70, 0.17, 0.75, (140, 180, 200))
    s.LN(0.14, 0.70, 0.14, 0.62, (40, 40, 40), width=2)
    # street sign half under water
    s.LN(0.88, 0.98, 0.88, 0.60, (70, 70, 70), width=3)
    s.R(0.84, 0.60, 0.92, 0.68, (30, 110, 60))
    # rescue boat with three people, one waving
    s.P([(0.34, 0.80), (0.62, 0.80), (0.58, 0.90), (0.38, 0.90)],
        fill=(220, 90, 40))
    s.P([(0.34, 0.80), (0.62, 0.80), (0.60, 0.84), (0.36, 0.84)],
        fill=(240, 120, 60))
    s.person(0.42, 0.81, (30, 110, 200), s=0.9)
    s.person(0.52, 0.81, (220, 180, 40), s=0.9)
    s.person(0.58, 0.81, (40, 140, 90), s=0.9)
    s.LN(0.58, 0.68, 0.62, 0.58, (232, 180, 140), width=2)
    s.LN(0.47, 0.80, 0.47, 0.60, (90, 70, 50), width=2)
    s.R(0.47, 0.60, 0.54, 0.66, (255, 255, 255))
    # life ring floating + debris plank + barrel
    s.EC(0.72, 0.92, 0.035, 0.035 * s.w / s.h, (230, 90, 30),
         outline=(255, 255, 255), width=2)
    s.EC(0.72, 0.92, 0.018, 0.018 * s.w / s.h, (70, 120, 150))
    s.R(0.26, 0.93, 0.34, 0.955, (140, 100, 60))
    s.EC(0.82, 0.84, 0.02, 0.02 * s.w / s.h, (90, 110, 130))
    # sandbag row, right
    for fx in (0.90, 0.94, 0.98):
        s.E(fx - 0.025, 0.94, fx + 0.025, 0.985, (190, 170, 130),
            outline=(140, 120, 90))
    # heavy rain streaks
    for fx in (0.08, 0.20, 0.32, 0.44, 0.56, 0.68, 0.80, 0.92):
        s.LN(fx, 0.14, fx - 0.02, 0.26, (210, 220, 230), width=1)
        s.LN(fx, 0.32, fx - 0.02, 0.44, (210, 220, 230), width=1)
        s.LN(fx, 0.52, fx - 0.02, 0.62, (200, 215, 228), width=1)


def scene12(s):
    """Bondi hero: beach, waves, lifeguard tower, medal with ribbon."""
    s.R(0, 0, 1, 0.5, (140, 200, 235))
    s.cloud(0.18, 0.08, 1.0)
    s.cloud(0.66, 0.06, 0.9)
    s.sun(0.88, 0.12, 0.045)
    # sea + sand
    s.R(0, 0.50, 1, 0.72, (40, 120, 180))
    s.waves(0.56, n=4)
    s.waves(0.66, n=4)
    s.R(0, 0.72, 1, 1, (240, 215, 160))
    # lifeguard tower, left
    s.LN(0.12, 0.72, 0.10, 0.48, (200, 60, 40), width=3)
    s.LN(0.20, 0.72, 0.22, 0.48, (200, 60, 40), width=3)
    s.R(0.08, 0.40, 0.24, 0.50, (255, 220, 60))
    s.R(0.08, 0.40, 0.24, 0.44, (200, 60, 40))
    s.R(0.12, 0.44, 0.20, 0.48, (150, 200, 235))
    # surfboard stuck in the sand + beach umbrella
    s.P([(0.30, 0.98), (0.33, 0.78), (0.36, 0.98)], fill=(255, 255, 255),
        outline=(220, 40, 40))
    s.LN(0.30, 0.86, 0.36, 0.86, (220, 40, 40), width=2)
    s.LN(0.82, 0.98, 0.82, 0.70, (90, 60, 40), width=3)
    s.P([(0.72, 0.70), (0.82, 0.58), (0.92, 0.70)], fill=(255, 120, 60))
    s.P([(0.77, 0.70), (0.82, 0.58), (0.87, 0.70)], fill=(255, 255, 255))
    # hero figure in yellow-red lifeguard shirt, arm raised
    s.person(0.52, 0.97, (220, 180, 30), s=1.3)
    s.LN(0.52, 0.78, 0.58, 0.66, (232, 180, 140), width=3)
    s.LN(0.52, 0.78, 0.46, 0.70, (232, 180, 140), width=3)
    # Cross of Valour medal: gold cross on a ribbon, held up
    s.P([(0.58, 0.60), (0.585, 0.66), (0.575, 0.66)], fill=(176, 32, 32))
    s.P([(0.58, 0.66), (0.575, 0.70), (0.585, 0.70)], fill=(176, 32, 32))
    s.R(0.575, 0.63, 0.585, 0.69, (176, 32, 32))
    s.star5(0.58, 0.715, 0.02, (255, 205, 60))
    s.EC(0.58, 0.715, 0.008, 0.008 * s.w / s.h, (180, 130, 20))
    # two more people applauding + a dog on the sand
    s.person(0.40, 0.97, (40, 90, 180), s=1.0)
    s.person(0.66, 0.97, (60, 140, 80), s=1.0)
    s.R(0.90, 0.90, 0.96, 0.95, (180, 140, 90))
    s.EC(0.965, 0.89, 0.014, 0.014 * s.w / s.h, (180, 140, 90))
    # surfer paddling out, far right
    s.R(0.78, 0.60, 0.88, 0.625, (255, 255, 255))
    s.person(0.83, 0.62, (30, 60, 120), s=0.6)


def scene13(s):
    """Georgia protests: crowd with placards, EU flag, parliament building."""
    s.R(0, 0, 1, 0.55, (150, 195, 230))
    s.cloud(0.2, 0.09, 1.0)
    s.cloud(0.68, 0.07, 0.9)
    s.sun(0.88, 0.12, 0.04)
    # parliament building with columns
    s.R(0.04, 0.42, 0.96, 0.95, (215, 205, 185))
    s.P([(0.02, 0.42), (0.50, 0.26), (0.98, 0.42)], fill=(150, 140, 120))
    for fx in (0.10, 0.24, 0.38, 0.52, 0.66, 0.80):
        s.R(fx, 0.44, fx + 0.035, 0.95, (240, 235, 220))
    s.R(0.44, 0.62, 0.56, 0.95, (60, 60, 70))
    s.R(0.04, 0.42, 0.96, 0.46, (200, 185, 155))
    # EU flag on a pole, left — blue field, gold stars in a circle
    # (shifted right so the number badge no longer covers its stars)
    s.flagpole(0.13, 0.08, 0.60)
    s.R(0.13, 0.08, 0.37, 0.32, (0, 51, 153))
    for i in range(12):
        a = -math.pi / 2 + i * math.pi / 6
        s.star5(0.25 + 0.075 * math.cos(a), 0.20 + 0.045 * math.sin(a),
                0.011, (255, 204, 0))
    # crowd of protesters with placards
    for fx, shirt in [(0.36, (200, 60, 40)), (0.46, (40, 90, 180)),
                      (0.56, (60, 140, 80)), (0.66, (220, 170, 40)),
                      (0.76, (150, 60, 160)), (0.86, (30, 60, 120))]:
        s.person(fx, 0.97, shirt, s=1.05)
    # placards on sticks above the crowd
    for fx, col in [(0.36, (255, 255, 255)), (0.50, (0, 51, 153)),
                    (0.64, (255, 255, 255)), (0.78, (255, 255, 255))]:
        s.LN(fx, 0.72, fx, 0.52, (70, 70, 70), width=2)
        s.R(fx - 0.045, 0.44, fx + 0.045, 0.54, col, outline=(60, 60, 60))
    # small EU flag held up, centre-right
    s.LN(0.88, 0.72, 0.88, 0.50, (70, 70, 70), width=2)
    s.R(0.88, 0.50, 0.97, 0.60, (0, 51, 153))
    for i in range(6):
        a = -math.pi / 2 + i * math.pi / 3
        s.star5(0.925 + 0.022 * math.cos(a), 0.55 + 0.016 * math.sin(a),
                0.006, (255, 204, 0))
    # ground
    s.R(0, 0.95, 1, 1, (170, 160, 140))

# ---------------------------------------------------------------- world map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 72), (-55, 60),
     (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-90, 15),
     (-95, 17), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-72, -20),
     (-80, -5), (-81, 2)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (32, -29), (20, -35),
     (15, -25), (12, -10), (9, 0), (-8, 5)],
    [(-6, 36), (0, 38), (3, 42), (7, 44), (10, 44), (12, 42), (15, 40),
     (18, 40), (19, 42), (22, 38), (23, 40), (26, 40), (28, 41), (30, 45),
     (30, 52), (30, 60), (30, 68), (28, 70), (20, 70), (15, 68), (12, 65),
     (10, 62), (8, 59), (6, 58), (8, 57), (10, 55), (8, 54), (5, 53),
     (2, 51), (0, 50), (-2, 48), (-2, 46), (-4, 44), (-9, 43), (-9, 38),
     (-8, 37)],
    [(-5, 50), (-4, 53), (-5, 56), (-3, 58.5), (-1, 57.5), (0, 54),
     (1, 52.5), (0, 51), (-2, 50.5)],
    [(30, 62), (40, 68), (60, 69), (80, 73), (100, 77), (120, 73),
     (140, 72), (160, 70), (178, 66), (170, 60), (158, 52), (140, 40),
     (130, 33), (122, 30), (110, 20), (105, 10), (100, 8), (95, 15),
     (90, 22), (80, 15), (75, 8), (70, 20), (60, 25), (50, 29), (43, 12),
     (40, 20), (35, 30), (30, 36), (28, 42), (30, 46), (30, 55)],
    [(116, -24), (116, -31), (121, -34), (130, -33), (139, -37), (148, -38),
     (153, -28), (150, -22), (146, -19), (142, -15), (137, -17), (132, -18),
     (127, -20), (122, -22), (117, -23)],
    [(95, 6), (98, 4), (101, 1), (104, -2), (106, -5), (105, -6.5),
     (103, -4), (100, 0), (97, 3), (95, 5)],
    [(100, -5.5), (104, -5.5), (108, -6), (112, -6.5), (116, -7),
     (118, -7.5), (118, -10), (114, -10), (110, -9.5), (106, -9),
     (102, -8.5), (100, -7.5)],
    [(109, 2), (112, 3), (115, 1), (117, -2), (115, -4), (111, -3), (109, 0)],
    [(133, -2), (137, -3), (141, -4), (141, -8), (137, -8.5), (133, -6)],
]

SCENES = [scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8,
          scene9, scene10, scene11, scene12, scene13]

# ---------------------------------------------------------------- content
HEROES = [
    ("RIYADH", "STRIKES", "3 MISSILES",
     "Saudi coalition intercepts Houthi missiles",
     "Three Houthi missiles aimed at Riyadh intercepted; coalition vows retaliation.",
     "Riyadh under fire as Houthi threat widens to Red Sea ports"),
    ("LOS ANGELES", "QUAKE", "M5.0",
     "LA M5.0 quake rattles Los Angeles",
     "Offshore quake triggers 40+ aftershocks and shatters glass at airport terminal.",
     "Strongest shaking in years; 40+ aftershocks follow"),
    ("KYIV", "WAR", "1,000+ DRONES",
     "Russia-Ukraine drone strikes kill 3",
     "Russian strikes kill at least three; Moscow claims 1,000+ Ukrainian drones downed in a night, second night running.",
     "Drone war escalates for a second straight night"),
]

NUMBERS = [
    ("3", "Houthi missiles intercepted over Riyadh"),
    ("40+", "aftershocks after the LA quake"),
    ("1,000+", "drones downed in a night, Moscow claims"),
    ("16", "dead in Karachi building collapse"),
    ("$6B", "Indiana lender shut by US regulators"),
    ("100,000", "daily crossers at reopened border"),
]

CARDS = [
    ("KARACHI", "DISASTER", "16 DEAD",
     "Karachi building collapse deaths rise to 16",
     "Six-storey block under construction falls; toll climbs to 16."),
    ("KIVU", "CONFLICT", "M23",
     "DRC M23 fighting displaces thousands",
     "Civilians flee north of Bukavu as army battles M23 rebels."),
    ("THE HAGUE", "COURTS", "ICC",
     "Duterte ICC trial begins",
     "Victims' families seek justice as ex-president faces charges."),
    ("JERUSALEM", "POLITICS", "UNITY",
     "Netanyahu offers unity government",
     "Rotation deal offered to rival Eisenkot amid political deadlock."),
    ("MADRID", "ELECTION", "VOTE",
     "Spain faces decisive election",
     "Vote could unseat PM Sánchez and test a PP-Vox coalition."),
    ("INDIANA", "BANKING", "$6B",
     "Indiana bank closure, $6B",
     "Biggest US bank failure in over two years; $6bn lender shut."),
    ("MONTEVIDEO", "FOOTBALL", "1–0",
     "Palmeiras wins Copa Libertadores",
     "1–0 over Estudiantes in the final; Brazil's Palmeiras lifts the title."),
    ("PIURA", "FLOODS", "FLOODS",
     "El Niño floods swamp Peru and Ecuador",
     "Thousands of homes flooded; Pan-American highway cut."),
    ("SYDNEY", "HONOUR", "VALOUR",
     "Bondi hero receives Cross of Valour",
     "Ahmed Al-Ahmed honoured for disarming the Bondi shooter."),
    ("TBILISI", "PROTEST", "EU PATH",
     "Georgia protests for EU path",
     "Tens of thousands march demanding a return to EU integration."),
]

BRIEFS = [
    (14, "ISLAMABAD", "Pakistan sends troops to Saudi"),
    (15, "JEDDAH", "Houthi threat to Red Sea ports"),
    (16, "BAGHDAD", "Iraq tightens Iran border"),
    (17, "TIRANA", "Albania clashes: officer burned"),
    (18, "PARIS", "ESA first crewed space program"),
    (19, "MEXICO CITY", "Albanese arrives in Mexico"),
    (20, "OTTAWA", "US-Canada defense budget tension"),
    (21, "OTTAWA", "US-Canada auto tariff talks"),
    (22, "HAMBURG", "ITLOS rejects Argentina claim"),
    (23, "BRASILIA", "Brazil GDP seen contracting 0.3%"),
    (24, "SANTIAGO", "Chile copper data after disaster"),
    (25, "PYONGYANG", "North Korea cyber capabilities"),
    (26, "BEIJING", "China-Taiwan reunification row"),
    (27, "BEIJING", "China rejects US tariffs"),
    (28, "TOKYO", "Japan PM Takaichi under scrutiny"),
    (29, "HANOI", "CLMV summit in Hanoi"),
    (30, "MANILA", "Indigenous opposition to AI hub"),
    (31, "SINGAPORE", "Singapore shores up business hub"),
    (32, "TASHKENT", "Uzbek-Kazakh border reopens"),
    (33, "KAMPALA", "Uganda Ebola mRNA vaccine trial"),
    (34, "PRETORIA", "South Africa baobab rescue"),
    (35, "MELBOURNE", "Australia floods; Victoria votes"),
]

PINS = [
    (1, 46.7, 24.7), (2, -118.2, 34.0), (3, 30.5, 50.4), (4, 67.0, 24.9),
    (5, 29.0, -2.5), (6, 4.3, 52.1), (7, 35.2, 31.8), (8, -3.7, 40.4),
    (9, -86.2, 39.8), (10, -56.2, -34.9), (11, -80.6, -5.2),
    (12, 151.2, -33.9), (13, 44.8, 41.7),
]
PIN_NUDGE = {1: (10, 8), 2: (-12, -10), 3: (-24, 2), 4: (16, 14),
             5: (12, 4), 6: (0, -18), 7: (-20, 12), 8: (-14, 6),
             9: (12, 10), 10: (12, -10), 11: (-12, 10), 12: (-12, -10),
             13: (16, -12)}

TABS = [("M. EAST & N. AFRICA", 5, (168, 30, 38)),
        ("EUROPE", 5, NAVY),
        ("N. AMERICA", 5, (110, 60, 130)),
        ("LATIN AMERICA", 5, (20, 120, 120)),
        ("E. & S. ASIA", 5, (46, 125, 70)),
        ("SE ASIA", 5, (0, 90, 160)),
        ("AFRICA & OCEANIA", 5, (100, 100, 100))]

# Brief number -> region tab color (Mana order 29 Nov 21:35 WIB:
# "nomor 14-35 kasih warna warni"). Counts match the BRIEFS grouping
# (MENA 3, Europe 2, N. America 3, Latin America 3, E. & S. Asia 4,
# SE Asia 4, Africa & Oceania 3); index n-14. Only the number is
# colored; city + brief text stay INK.
BRIEF_COLORS = ([TABS[0][2]] * 3 + [TABS[1][2]] * 2 + [TABS[2][2]] * 3 +
                [TABS[3][2]] * 3 + [TABS[4][2]] * 4 + [TABS[5][2]] * 4 +
                [TABS[6][2]] * 3)

UTC_ITEMS = ("LA quake shakes coast · Saudi intercepts Houthi missiles · "
             "Russia-Ukraine drone strikes · Duterte ICC trial begins")

DATE_CHECK_ITEMS = ("29 Nov — M5.0 quake off Los Angeles · "
                    "29 Nov — Saudi coalition intercepts Houthi missiles · "
                    "29 Nov — Duterte ICC trial begins")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # 1. Top line (small, on the paper — NOT a navy masthead bar)
    f = font(SANS_B, 11)
    d.text((M, 6), "THE WORLD ON ONE PAGE", font=f, fill=INK)
    t = ("35 STORIES · 7 REGIONS · 22 FIELDS · EVERY ONE FROM "
         "SUNDAY 29 NOVEMBER 2026")
    d.text((W - M - d.textlength(t, font=f), 6), t, font=f, fill=INK)

    # 2. Big serif date
    f = font(SERIF_B, 36)
    t = "Sunday 29 November 2026"
    d.text(((W - d.textlength(t, font=f)) / 2, 22), t, font=f, fill=NAVY)

    # 3. Red italic ticker
    f = font(SANS_I, 13)
    t = ("Saudi coalition intercepts Houthi missiles · M5.0 quake rattles "
         "Los Angeles · Russia-Ukraine drone strikes kill 3")
    d.text(((W - d.textlength(t, font=f)) / 2, 66), t, font=f, fill=RED)

    # 4. Region tabs
    tw = CW / 7
    y = 86
    for i, (name, n, col) in enumerate(TABS):
        x = M + i * tw
        d.rounded_rectangle([x + 2, y, x + tw - 2, y + 22], radius=4, fill=col)
        t = f"{name} {n}"
        fs = 11
        f = font(SANS_B, fs)
        while d.textlength(t, font=f) > tw - 8 and fs > 8:
            fs -= 1
            f = font(SANS_B, fs)
        d.text((x + tw / 2 - d.textlength(t, font=f) / 2, y + 4), t,
               font=f, fill=(255, 255, 255))

    # 5. SUNDAY IN UTC strip (no invented times)
    # Fill is NAVY (Mana 29 Nov ~21:55 WIB: the (30,30,30) dark-grey
    # strip above the sidebar read as BLACK in the sidebar background;
    # make it the same navy as the sidebar itself).
    y = 112
    d.rectangle([M, y, W - M, y + 22], fill=NAVY)
    d.text((M + 8, y + 4), "SUNDAY IN UTC", font=font(SANS_B, 11), fill=GOLD)
    d.text((M + 130, y + 4), UTC_ITEMS, font=font(SANS, 11),
           fill=(255, 255, 255))

    # 6-7. Heroes 1-3 + numbers sidebar
    # Content inset: each hero's content starts 4px inside its box left
    # edge and is 256px wide, so the 3px box lines keep >=2px of paper
    # from every glyph (the old content grid stepped hw+4 while the box
    # grid steps hw, so hero 1's header started ON its left line and
    # hero 2's tag/badge ended ON its right line). Header sits 2px
    # below the box top so the top line clears the capitals by 2px.
    hero_y = 138
    hero_h = 236
    side_w = 200
    heroes_w = CW - side_w - 8
    hw = heroes_w / 3
    for i, (city, tag, fact, hl, sm, why) in enumerate(HEROES):
        hx = M + i * hw + 4
        header_row(d, hx, hero_y + 2, 256, city, tag)
        sc = S(d, hx, hero_y + 18, hx + 256, hero_y + 96)
        SCENES[i](sc)
        num_badge(d, hx + 13, hero_y + 31, i + 1)
        fact_badge(d, hx + 256, hero_y + 22, fact)
        card_body(d, hx, hero_y + 102, 256, hl, sm, why=why,
                  hf_size=16, sf_size=11)
    # thick black marker boxes, one per hero card (Mana's sketch):
    # adjacent heroes share the mid-gap edge; hero 3 stops 2px short
    # of the sidebar (its box edge sits mid-gap) and the sidebar box
    # shares that same edge, so the two 3px lines coincide exactly
    # like adjacent cards share an edge (no 5px merged band).
    card_box(d, M, hero_y, M + hw, hero_y + hero_h)
    card_box(d, M + hw, hero_y, M + 2 * hw, hero_y + hero_h)
    card_box(d, M + 2 * hw, hero_y, M + 3 * hw + 6, hero_y + hero_h)
    # sidebar
    sx = W - M - side_w
    d.rectangle([sx, hero_y, W - M, hero_y + hero_h], fill=NAVY)
    d.text((sx + 10, hero_y + 6), "THE DAY IN NUMBERS",
           font=font(SANS_B, 12), fill=GOLD)
    fcap = font(SANS, 9)
    if max(d.textlength(c, font=fcap) for _, c in NUMBERS) > side_w - 20:
        fcap = font(SANS, 8)
    yy = hero_y + 28
    for big, cap in NUMBERS:
        d.text((sx + 10, yy), big, font=font(SANS_B, 15),
               fill=(255, 255, 255))
        yy += 18
        d.text((sx + 10, yy), cap, font=fcap, fill=(200, 205, 215))
        yy += 15
    # thick PAPER-cream box around the whole sidebar (Mana correction
    # 29 Nov ~21:47 WIB: the box stays — only its colour changes from
    # black to the page background; ref4 geometry unchanged).
    sidebar_box(d, M + 3 * hw + 6, hero_y, W - M, hero_y + hero_h)
    hero_end = hero_y + hero_h

    # 8. Cards 4-13, 2 rows x 5 cols
    # Content inset 4px (was 3px) + header 2px below the box top, so
    # the 3px box lines keep >=2px of paper from every glyph on the
    # left and top sides (old inset left only 1px of paper on the left
    # and 0px on top). Right edges unchanged, so right gaps stay 3px.
    cw = CW / 5
    row_h = 160
    for r in range(2):
        y0 = hero_end + 8 + r * row_h
        for c in range(5):
            i = r * 5 + c
            city, tag, fact, hl, sm = CARDS[i]
            x = M + c * cw
            header_row(d, x + 4, y0 + 2, cw - 9, city, tag)
            sc = S(d, x + 4, y0 + 16, x + cw - 5, y0 + 60)
            SCENES[3 + i](sc)
            num_badge(d, x + 17, y0 + 29, 4 + i)
            fact_badge(d, x + cw - 5, y0 + 20, fact)
            card_body(d, x + 4, y0 + 66, cw - 9, hl, sm,
                      hf_size=13, sf_size=10)
    # thick black marker boxes, one per card 4-13: cell bounds, so
    # neighbours share a vertical side and each row's top/bottom
    # edge runs continuous. (The old faint row-0 divider line is
    # gone — the box edges replace it.)
    for r in range(2):
        y0 = hero_end + 8 + r * row_h
        for c in range(5):
            card_box(d, M + c * cw, y0, M + (c + 1) * cw, y0 + row_h)
    cards_end = hero_end + 8 + 2 * row_h

    # 9. Bottom: briefs left, map right
    by = cards_end + 6
    d.line([M, by - 2, W - M, by - 2], fill=(200, 190, 170), width=1)
    map_w = 340
    left_w = CW - map_w - 12
    f = font(SANS_B, 13)
    d.text((M, by + 2), "ALSO ON SUNDAY 29 NOVEMBER", font=f, fill=INK)
    d.text((W - M - map_w, by + 2), "WHERE IT HAPPENED", font=f, fill=INK)
    f2 = font(SANS, 9)
    t = "22 more stories"
    d.text((W - M - map_w - 12 - d.textlength(t, font=f2), by + 4), t,
           font=f2, fill=GREY)
    t = "pins = story numbers"
    d.text((W - M - d.textlength(t, font=f2), by + 4), t, font=f2, fill=GREY)

    fb = font(SANS, 10)
    fbn = font(SANS_B, 10)
    col_w = left_w / 2
    row_h2 = 14
    for idx, (n, city, hl) in enumerate(BRIEFS):
        col = 0 if idx < 11 else 1
        row = idx % 11
        x = M + col * col_w
        y = by + 24 + row * row_h2
        d.text((x, y), f"{n}.", font=fbn, fill=BRIEF_COLORS[n - 14])
        d.text((x + 24, y), city + " —", font=fbn, fill=INK)
        cx = x + 24 + d.textlength(city + " — ", font=fbn)
        d.text((cx, y), hl, font=fb, fill=INK)
    # map
    mx0, my0 = W - M - map_w, by + 22
    mx1, my1 = W - M, by + 22 + 154
    d.rectangle([mx0, my0, mx1, my1], fill=MAPBG)
    mw, mh = mx1 - mx0, my1 - my0

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (90 - lat) / 180 * mh)

    for poly in CONTINENTS:
        d.polygon([proj(lo, la) for lo, la in poly], fill=CREAM)
    f3 = font(SANS_I, 10)
    d.text(proj(-20, -45), "ATLANTIC", font=f3, fill=(200, 210, 230))
    d.text(proj(-165, -35), "PACIFIC OCEAN", font=f3, fill=(200, 210, 230))
    for n, lo, la in PINS:
        px, py = proj(lo, la)
        dx, dy = PIN_NUDGE.get(n, (0, 0))
        num_badge(d, px + dx, py + dy, n)
    map_end = my1

    # 10. Date check (height follows the intro text: 1 line here)
    y = map_end + 6
    t = ("Every story on this page happened, or was first reported, on "
         "Sunday 29 November 2026 (in any time zone). All 35 items come "
         "from Mana's 29 Nov summary of the day's events.")
    intro_lines = wrap(d, t, font(SANS, 11), CW - 20)
    items_y = y + 22 + len(intro_lines) * 14 + 4
    dc_h = items_y - y + 13 + 6
    d.rectangle([M, y, W - M, y + dc_h], outline=RED, width=2)
    d.text((M + 10, y + 5), "DATE CHECK", font=font(SANS_B, 12), fill=RED)
    text_block(d, M + 10, y + 22, t, font(SANS, 11), INK, CW - 20, 14)
    d.text((M + 10, items_y), DATE_CHECK_ITEMS, font=font(SANS, 10), fill=INK)

    # 11. HOW SURE legend + sources
    y = y + dc_h + 6
    d.text((M, y), "HOW SURE:", font=font(SANS_B, 11), fill=INK)
    xx = M + d.textlength("HOW SURE: ", font=font(SANS_B, 11))
    fdef = font(SANS, 10)
    for label, bg, fg, defi in [
            ("OFFICIAL", GREEN, (255, 255, 255),
             "an authority's own word, count or data"),
            ("REPORTED", YELLOW, INK, "carried by named outlets"),
            ("CLAIM", RED, (255, 255, 255), "one side's word, unverified"),
            ("SOURCES", (90, 50, 140), (255, 255, 255), "unnamed sources")]:
        w = pill(d, xx, y - 1, label, bg, fg, size=9)
        xx += w + 4
        d.text((xx, y), defi, font=fdef, fill=INK)
        xx += d.textlength(defi, font=fdef) + 10
    y += 16
    d.text((M, y), "Sources: Mana's 29 Nov summary · Scenes are drawn "
           "illustrations, not photographs.", font=font(SANS, 10), fill=GREY)

    # 12. Footer
    y += 18
    d.rectangle([M, y, W - M, y + 26], fill=NAVY)
    f = font(SANS_B, 12)
    d.text((M + 10, y + 5), "THE WORLD ON ONE PAGE", font=f, fill=GOLD)
    t = "SUNDAY 29 NOVEMBER 2026 · ONE PAGE"
    d.text((W - M - 10 - d.textlength(t, font=f), y + 5), t, font=f, fill=GOLD)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry-ref.png")
    img.save(out)


if __name__ == "__main__":
    main()
