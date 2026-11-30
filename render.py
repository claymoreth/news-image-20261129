#!/usr/bin/env python3
"""World Dispatch v3 — Sunday 29 November 2026 (reference layout).

A one-page newspaper front page, 1024x1024, drawn entirely with PIL.
45 stories from Mana's 29 Nov 2026 summary (7 regions, outside Indonesia).
Layout reproduces the reference newspaper Mana sent on 1 Dec ~01:28 WIB
("World Dispatch, Wednesday 25 November 2026"): masthead + huge serif
date, navy ticker strip, heroes 01-03 full width, cards 04-12 (3x3,
scene left / text right), navy stats strip, "Also on Sunday" + region
tabs, briefs 13-45 (3 cols x 11), bottom row (Story locator map with
red pins 01-12 | THE DAY IN UTC | DATE CHECK), navy footer with sources
+ pill legend. Only the layout is copied — every word is our own content.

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

# ---------------------------------------------------------------- new scenes (v2)
def scene14_force(s):
    """International force enters Gaza: convoy of trucks, blue helmets."""
    s.R(0, 0, 1, 0.55, (150, 195, 230))
    s.cloud(0.2, 0.09, 1.0)
    s.cloud(0.68, 0.07, 0.9)
    s.sun(0.88, 0.12, 0.04)
    # hills + road
    s.P([(0, 0.55), (0.3, 0.40), (0.6, 0.55)], fill=(120, 150, 90))
    s.P([(0.55, 0.55), (0.8, 0.42), (1, 0.55)], fill=(105, 135, 80))
    s.R(0, 0.55, 1, 1, (190, 170, 130))
    s.R(0, 0.72, 1, 0.98, (120, 110, 100))
    s.LN(0.05, 0.85, 0.95, 0.85, (255, 255, 255), width=2)
    # convoy: three trucks with light-blue flags
    for tx, cab in [(0.08, (30, 90, 160)), (0.38, (30, 110, 60)),
                    (0.68, (120, 60, 30))]:
        s.R(tx, 0.58, tx + 0.16, 0.74, (240, 240, 235),
            outline=(80, 80, 80), width=1)
        s.R(tx + 0.16, 0.62, tx + 0.22, 0.74, cab)
        s.R(tx + 0.175, 0.64, tx + 0.205, 0.69, (180, 220, 240))
        s.EC(tx + 0.05, 0.75, 0.016, 0.016 * s.w / s.h, (30, 30, 30))
        s.EC(tx + 0.13, 0.75, 0.016, 0.016 * s.w / s.h, (30, 30, 30))
        s.EC(tx + 0.19, 0.75, 0.016, 0.016 * s.w / s.h, (30, 30, 30))
        s.LN(tx + 0.08, 0.58, tx + 0.08, 0.48, (70, 70, 70), width=1)
        s.R(tx + 0.08, 0.48, tx + 0.14, 0.54, (90, 160, 220))
    # peacekeepers with blue helmets walking beside the convoy
    for fx in (0.32, 0.62, 0.92):
        s.person(fx, 0.97, (90, 160, 220), s=0.95)
        s.EC(fx, 0.815, 0.024, 0.024 * s.w / s.h, (60, 130, 210))
    # checkpoint barrier, far left
    s.LN(0.02, 0.62, 0.02, 0.78, (90, 60, 40), width=3)
    s.R(0.02, 0.62, 0.07, 0.66, (255, 255, 255), outline=(176, 32, 32), width=1)


def scene15_strait(s):
    """Strait of Hormuz: tanker crossing a narrow strait, cliffs each side."""
    s.R(0, 0, 1, 0.5, (140, 195, 235))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    s.sun(0.88, 0.12, 0.045)
    # cliffs left and right
    s.P([(0, 0.5), (0.14, 0.30), (0.20, 0.5)], fill=(150, 120, 85))
    s.P([(1, 0.5), (0.86, 0.28), (0.80, 0.5)], fill=(140, 110, 80))
    s.E(0.07, 0.30, 0.13, 0.36, (220, 215, 200))
    s.E(0.90, 0.28, 0.95, 0.34, (220, 215, 200))
    # sea
    s.R(0, 0.5, 1, 1, (40, 110, 170))
    s.waves(0.58, n=4)
    s.waves(0.72, n=4)
    s.waves(0.88, n=4)
    # tanker: long hull, deck, bridge tower, containers
    s.R(0.16, 0.62, 0.84, 0.76, (140, 40, 40))
    s.R(0.16, 0.62, 0.84, 0.66, (180, 60, 60))
    s.R(0.20, 0.54, 0.34, 0.62, (240, 240, 235))
    s.R(0.22, 0.56, 0.32, 0.60, (90, 140, 180))
    s.R(0.68, 0.50, 0.78, 0.62, (255, 255, 255), outline=(80, 80, 80), width=1)
    s.R(0.70, 0.52, 0.76, 0.56, (90, 140, 180))
    s.R(0.70, 0.57, 0.76, 0.60, (90, 140, 180))
    for fx, c in [(0.38, (220, 170, 40)), (0.48, (40, 120, 90)),
                  (0.58, (220, 120, 40))]:
        s.R(fx, 0.55, fx + 0.08, 0.62, c, outline=(60, 60, 60), width=1)
    # wake behind the tanker + a small patrol boat
    s.waves(0.80, fill=(220, 235, 245), n=3)
    s.R(0.86, 0.80, 0.96, 0.86, (240, 240, 235))
    s.R(0.89, 0.76, 0.93, 0.80, (60, 90, 140))


def scene16_border(s):
    """Iraq-Iran border: fence, watchtower, flag, desert hills."""
    s.R(0, 0, 1, 0.55, (250, 210, 140))
    s.sun(0.86, 0.13, 0.05, fill=(255, 180, 60))
    s.cloud(0.2, 0.10, 0.9, fill=(250, 230, 200))
    # desert hills + ground
    s.P([(0, 0.55), (0.3, 0.42), (0.6, 0.55)], fill=(190, 150, 95))
    s.P([(0.55, 0.55), (0.8, 0.44), (1, 0.55)], fill=(175, 135, 85))
    s.R(0, 0.55, 1, 1, (215, 175, 115))
    # watchtower, right
    s.LN(0.78, 0.98, 0.74, 0.52, (90, 60, 35), width=4)
    s.LN(0.88, 0.98, 0.92, 0.52, (90, 60, 35), width=4)
    s.LN(0.76, 0.72, 0.90, 0.72, (90, 60, 35), width=3)
    s.R(0.72, 0.38, 0.94, 0.54, (150, 110, 70))
    s.R(0.74, 0.41, 0.79, 0.48, (90, 140, 180))
    s.R(0.87, 0.41, 0.92, 0.48, (90, 140, 180))
    s.P([(0.70, 0.38), (0.83, 0.28), (0.96, 0.38)], fill=(120, 60, 40))
    # border fence running across, with barbed wire on top
    for fx in (0.06, 0.18, 0.30, 0.42, 0.54, 0.66):
        s.LN(fx, 0.98, fx, 0.62, (70, 70, 70), width=3)
    s.LN(0.02, 0.66, 0.70, 0.66, (70, 70, 70), width=2)
    s.LN(0.02, 0.78, 0.70, 0.78, (70, 70, 70), width=2)
    s.LN(0.02, 0.90, 0.70, 0.90, (70, 70, 70), width=2)
    for fx in (0.10, 0.22, 0.34, 0.46, 0.58):
        s.LN(fx, 0.60, fx + 0.03, 0.56, (120, 120, 120), width=1)
        s.LN(fx, 0.60, fx - 0.03, 0.56, (120, 120, 120), width=1)
    # flag on a pole + a patrol guard
    s.flagpole(0.10, 0.30, 0.62)
    s.R(0.10, 0.30, 0.24, 0.44, (200, 40, 40))
    s.R(0.10, 0.345, 0.24, 0.395, (255, 255, 255))
    s.person(0.60, 0.99, (60, 90, 60), s=1.0)
    s.EC(0.60, 0.815, 0.024, 0.024 * s.w / s.h, (90, 110, 60))


def scene17_swiss(s):
    """Swiss referendum: snowy Alps, red cross flag, ballot box."""
    s.R(0, 0, 1, 0.5, (150, 195, 235))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    s.sun(0.88, 0.12, 0.04)
    # Alps with snowcaps
    s.P([(0, 0.5), (0.22, 0.18), (0.44, 0.5)], fill=(120, 130, 150))
    s.P([(0.18, 0.24), (0.22, 0.18), (0.26, 0.24)], fill=(255, 255, 255))
    s.P([(0.40, 0.5), (0.62, 0.14), (0.84, 0.5)], fill=(100, 112, 135))
    s.P([(0.58, 0.20), (0.62, 0.14), (0.66, 0.20)], fill=(255, 255, 255))
    s.P([(0.78, 0.5), (0.92, 0.26), (1, 0.5)], fill=(120, 130, 150))
    s.R(0, 0.5, 1, 1, (90, 140, 80))
    # Swiss flag on a pole, left — red square, white cross
    s.flagpole(0.08, 0.12, 0.62)
    s.R(0.08, 0.12, 0.30, 0.34, (218, 41, 28))
    s.R(0.175, 0.16, 0.205, 0.30, (255, 255, 255))
    s.R(0.13, 0.215, 0.25, 0.245, (255, 255, 255))
    # ballot box on a table, centre, with a paper going in
    s.R(0.38, 0.80, 0.62, 0.90, (150, 110, 70))
    s.R(0.40, 0.72, 0.60, 0.80, (220, 220, 220), outline=(60, 60, 60), width=1)
    s.LN(0.46, 0.72, 0.54, 0.72, (60, 60, 60), width=2)
    s.EC(0.57, 0.76, 0.012, 0.012 * s.w / s.h, (218, 41, 28))
    s.P([(0.45, 0.60), (0.53, 0.60), (0.51, 0.72), (0.47, 0.72)],
        fill=(255, 255, 255), outline=(60, 60, 60))
    # two voters with ballot papers
    for fx, shirt in [(0.72, (200, 60, 40)), (0.84, (40, 90, 180))]:
        s.person(fx, 0.97, shirt, s=1.0)
        s.R(fx + 0.028, 0.74, fx + 0.075, 0.82, (255, 255, 255),
            outline=(60, 60, 60), width=1)
    # chalet, right
    s.R(0.86, 0.66, 0.98, 0.80, (150, 110, 70))
    s.P([(0.84, 0.66), (0.92, 0.58), (1.0, 0.66)], fill=(120, 60, 40))
    s.R(0, 0.90, 1, 1, (170, 160, 140))


def scene18_drones(s):
    """Iran unveils drones: three drones in formation over a parade stand."""
    s.R(0, 0, 1, 0.55, (150, 195, 230))
    s.cloud(0.2, 0.10, 1.0)
    s.cloud(0.68, 0.07, 0.9)
    s.sun(0.88, 0.12, 0.04)
    # parade ground + stand with flags
    s.R(0, 0.55, 1, 1, (180, 170, 150))
    s.R(0.30, 0.68, 0.70, 0.78, (120, 100, 80))
    s.R(0.30, 0.68, 0.70, 0.71, (90, 70, 55))
    for fx, c in [(0.32, (0, 128, 90)), (0.50, (255, 255, 255)),
                  (0.66, (218, 41, 28))]:
        s.LN(fx, 0.68, fx, 0.56, (70, 70, 70), width=1)
        s.R(fx, 0.56, fx + 0.05, 0.62, c, outline=(60, 60, 60), width=1)
    # three drones in formation, big in the sky
    s.drone(0.22, 0.24, s=1.3)
    s.drone(0.50, 0.16, s=1.5)
    s.drone(0.78, 0.24, s=1.3)
    # flight trails behind them
    s.LN(0.10, 0.24, 0.18, 0.24, (255, 255, 255), width=2)
    s.LN(0.34, 0.16, 0.44, 0.16, (255, 255, 255), width=2)
    s.LN(0.66, 0.24, 0.74, 0.24, (255, 255, 255), width=2)
    # officials on the stand + crowd below
    for fx in (0.40, 0.50, 0.60):
        s.person(fx, 0.70, (30, 30, 30), s=0.9)
    for fx, shirt in [(0.14, (200, 60, 40)), (0.24, (40, 90, 180)),
                      (0.76, (60, 140, 80)), (0.88, (220, 170, 40))]:
        s.person(fx, 0.97, shirt, s=1.0)


def scene19_refinery(s):
    """Ukraine hits Russian oil sites: refinery towers, flames, smoke."""
    s.R(0, 0, 1, 0.55, (90, 70, 90))
    s.EC(0.86, 0.14, 0.045, 0.045 * s.w / s.h, (240, 220, 170))
    s.cloud(0.20, 0.12, 1.1, fill=(70, 60, 70))
    s.cloud(0.60, 0.08, 1.0, fill=(70, 60, 70))
    # refinery: distillation towers, pipes, storage tanks
    s.R(0, 0.55, 1, 1, (60, 55, 60))
    for fx, h in [(0.08, 0.30), (0.20, 0.38), (0.34, 0.28)]:
        s.R(fx, 0.55 - h * 0.5, fx + 0.07, 0.98, (120, 115, 110))
        s.R(fx - 0.01, 0.55 - h * 0.5, fx + 0.08, 0.60 - h * 0.5,
            (150, 145, 140))
    s.LN(0.10, 0.60, 0.42, 0.60, (150, 145, 140), width=3)
    s.LN(0.10, 0.72, 0.42, 0.72, (150, 145, 140), width=3)
    s.EC(0.60, 0.80, 0.09, 0.09 * s.w / s.h, (160, 155, 150),
         outline=(100, 95, 95), width=1)
    s.EC(0.78, 0.84, 0.07, 0.07 * s.w / s.h, (150, 145, 140),
         outline=(100, 95, 95), width=1)
    s.R(0.52, 0.62, 0.56, 0.98, (130, 125, 120))
    # flames on two towers + thick smoke
    s.burst(0.235, 0.32, 0.07, (255, 150, 30))
    s.burst(0.235, 0.32, 0.04, (255, 210, 80))
    s.burst(0.115, 0.38, 0.05, (255, 140, 30))
    s.burst(0.115, 0.38, 0.028, (255, 200, 80))
    s.cloud(0.24, 0.20, 1.4, fill=(60, 55, 60))
    s.cloud(0.12, 0.26, 1.1, fill=(80, 75, 80))
    s.cloud(0.40, 0.16, 1.2, fill=(70, 65, 70))
    # sparks + fire engine lights at street level
    for fx, fy in [(0.30, 0.44), (0.18, 0.50), (0.36, 0.36), (0.28, 0.56)]:
        s.EC(fx, fy, 0.008, 0.008 * s.w / s.h, (255, 200, 100))
    s.R(0, 0.95, 1, 1, (40, 35, 40))
    for fx, c in [(0.14, (220, 40, 40)), (0.50, (40, 120, 220)),
                  (0.86, (220, 40, 40))]:
        s.EC(fx, 0.975, 0.009, 0.009 * s.w / s.h, c)


def scene20_rocket(s):
    """Europe's crewed space programme: rocket on the launchpad, stars."""
    s.R(0, 0, 1, 1, (18, 28, 60))
    for fx, fy in [(0.06, 0.08), (0.16, 0.14), (0.28, 0.06), (0.40, 0.10),
                   (0.58, 0.07), (0.72, 0.12), (0.86, 0.06), (0.94, 0.16),
                   (0.12, 0.26), (0.88, 0.28)]:
        s.star5(fx, fy, 0.010, (255, 255, 255))
    s.EC(0.88, 0.13, 0.04, 0.04 * s.w / s.h, (235, 228, 190))
    # launch tower, left of the rocket
    s.LN(0.30, 0.98, 0.30, 0.22, (120, 120, 130), width=4)
    s.LN(0.30, 0.30, 0.38, 0.30, (120, 120, 130), width=3)
    s.LN(0.30, 0.46, 0.38, 0.46, (120, 120, 130), width=3)
    s.LN(0.30, 0.62, 0.38, 0.62, (120, 120, 130), width=3)
    # rocket: white body, blue band, nose cone, fins, window
    s.R(0.44, 0.30, 0.56, 0.86, (240, 240, 235))
    s.P([(0.44, 0.30), (0.50, 0.14), (0.56, 0.30)], fill=(200, 40, 40))
    s.R(0.44, 0.52, 0.56, 0.58, (0, 51, 153))
    s.EC(0.50, 0.42, 0.022, 0.022 * s.w / s.h, (120, 200, 240),
         outline=(60, 60, 60), width=1)
    s.P([(0.44, 0.86), (0.38, 0.98), (0.44, 0.98)], fill=(200, 40, 40))
    s.P([(0.56, 0.86), (0.62, 0.98), (0.56, 0.98)], fill=(200, 40, 40))
    # EU stars ring on the rocket body
    for i in range(8):
        a = -math.pi / 2 + i * math.pi / 4
        s.star5(0.50 + 0.028 * math.cos(a), 0.68 + 0.020 * math.sin(a),
                0.006, (255, 204, 0))
    # flame + smoke billowing at the base
    s.burst(0.50, 0.94, 0.06, (255, 180, 40))
    s.burst(0.50, 0.94, 0.035, (255, 230, 120))
    s.cloud(0.32, 0.94, 1.4, fill=(210, 210, 215))
    s.cloud(0.68, 0.96, 1.3, fill=(200, 200, 205))
    s.cloud(0.50, 0.98, 1.2, fill=(220, 220, 225))
    # launchpad ground
    s.R(0, 0.95, 1, 1, (40, 45, 60))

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

HERO_SCENES = [scene7, scene14_force, scene4]
CARD_SCENES = [scene1, scene3, scene18_drones, scene15_strait,
               scene16_border, scene8, scene17_swiss, scene1,
               scene19_refinery, scene20_rocket]

# ---------------------------------------------------------------- content
HEROES = [
    ("JERUSALEM", "POLITICS", "NO DEAL",
     "Israel unity talks end without a deal",
     "Netanyahu and rival Eisenkot fail to agree despite a PM rotation offer.",
     "Rotation was offered; still no deal."),
    ("GAZA", "FORCES", "INTL FORCE",
     "Israel allows international force into Gaza",
     "Trial deployment of foreign troops to disarm Hamas is approved.",
     "First foreign force in Gaza to disarm Hamas."),
    ("GAZA", "AID", "2 DEAD",
     "Strike on Gaza clinic kills two medics",
     "UN aid chief condemns the strike on an MSF clinic.",
     "Two MSF medics killed in the strike."),
]

NUMBERS = [
    ("6,025", "Ebola deaths in DRC"),
    ("19.5M", "Sudanese facing severe hunger"),
    ("54%", "Swiss voters back arms-export easing"),
    ("30", "Chinese aircraft near Taiwan"),
    ("M7.5", "Aleutian quake off Alaska"),
    ("11", "dead in the Taiz attack"),
]

CARDS = [
    ("JAZAN", "MISSILES", "3-5 MISSILES",
     "Saudi coalition intercepts Houthi missiles",
     "Coalition stops 3-5 Houthi missiles."),
    ("TAIZ", "ATTACK", "11 DEAD",
     "Deadly attack in Taiz kills 11",
     "Attack kills 11, including children."),
    ("TEHRAN", "DRONES", "3 NEW",
     "Iran unveils three new combat drones",
     "IRGC shows three new combat drones."),
    ("HORMUZ", "STRAIT", "2-DAY PLAN",
     "Hormuz opening plan still on table",
     "Two-day shipping plan still on table."),
    ("BAGHDAD", "BORDER", "FORTIFIED",
     "Iraq tightens border with Iran",
     "Baghdad builds forts on Iran border."),
    ("MADRID", "ELECTION", "PP + VOX",
     "Spain's right wins snap election",
     "PP and Vox win; Sánchez era ends."),
    ("BERN", "VOTE", "54%",
     "Swiss vote eases arms exports",
     "54% back easing arms-export rules."),
    ("ZAPORIZHZHIA", "STRIKES", "ENERGY HIT",
     "Russia hits vital Ukraine infrastructure",
     "Strikes hit Zaporizhzhia and Odesa."),
    ("MOSCOW", "OIL", "3 HIT",
     "Ukraine hits three Russian oil sites",
     "One refinery hit twice in five days."),
    ("PARIS", "SPACE", "€10B",
     "Europe decides fate of crewed space plan",
     "Ministers decide the €10B space plan."),
]

BRIEFS = [
    (14, "FRANKFURT", "De Cos to lead ECB from Feb 2027"),
    (15, "LONDON", "UK pensions dept hit by hackers"),
    (16, "TIRANA", "Student protest turns violent"),
    (17, "MOE BYE", "Myanmar air strikes kill 30"),
    (18, "TAIPEI", "30 Chinese aircraft near Taiwan"),
    (19, "TAICHUNG", "Taiwan local vote splits"),
    (20, "KAMCHATKA", "M6.2 quake hits Kamchatka"),
    (21, "ANKARA", "Pakistan-Saudi-Turkey defence pact"),
    (22, "KABUL", "Blast kills 10 schoolchildren"),
    (23, "ISLAMABAD", "Donkey trade to China worries"),
    (24, "ANCHORAGE", "M7.5 quake off the Aleutians"),
    (25, "WASHINGTON", "Nvidia chief faces Congress"),
    (26, "INDIANA", "US seizes United Fidelity Bank"),
    (27, "NEW JERSEY", "Coastal floods, emergency declared"),
    (28, "WASHINGTON", "Thanksgiving flights disrupted"),
    (29, "NEW YORK", "Trump family token falls 50%+"),
    (30, "TEXAS", "SpaceX expands AI data centres"),
    (31, "AYACUCHO", "Peru helicopter crash kills 8"),
    (32, "MEXICO CITY", "UN rapporteur arrives in Mexico"),
    (33, "LIMA", "El Niño floods hit Ecuador, Peru"),
    (34, "BUENOS AIRES", "Argentina fails on Falklands drilling"),
    (35, "SAN SALVADOR", "Bukele ultimatum to Haiti gangs"),
    (36, "KINSHASA", "Ebola deaths pass 6,000"),
    (37, "BUKAVU", "M23 violence displaces thousands"),
    (38, "KHARTOUM", "19.5M Sudanese face hunger"),
    (39, "BENGHAZI", "Drone strike hits Russian ship"),
    (40, "KAMPALA", "Uganda trials mRNA Ebola vaccine"),
    (41, "JOHANNESBURG", "National day of prayer held"),
    (42, "SYDNEY", "Australia floods force evacuations"),
    (43, "CANBERRA", "Bondi hero wins Cross of Valour"),
    (44, "MELBOURNE", "Labor loses in Victoria"),
    (45, "AUSTRALIA", "Australia sweeps baseball qualifiers"),
]

PINS = [
    (1, 34.78, 32.08), (2, 34.45, 31.50), (3, 34.45, 31.50),
    (4, 42.55, 16.90), (5, 44.00, 13.60), (6, 51.40, 35.70),
    (7, 56.50, 26.60), (8, 45.00, 34.00), (9, -3.70, 40.40),
    (10, 7.45, 46.95), (11, 35.18, 47.85), (12, 37.60, 55.75),
    (13, 2.35, 48.85),
]
# Optimizer-verified (pins.py, simulated annealing over integer nudges,
# 6 restarts x 300k steps, seeded): minimum pairwise pin distance 15.5px
# with r=7 map badges (14px diameter, so badges never touch); max
# displacement 12.6px (cap 20). Pins 1-3 are a tight triangle around the
# shared Gaza point (each <= 11.5px from it, on Egypt/Saudi/Turkey around
# the Levant); 10/13/9 are small nudges on western Europe; 11/12 on
# eastern Europe/Russia; 4/5/6/7/8 on or just offshore Arabia/Iran.
# Pins 4 and 5 sit just off Arabia's south coast (Ethiopia / Gulf of
# Aden, 3-4px off the lobe) because the lobe is too small for five
# mutually 15px-separated pins -- the closest honest fit; everything
# else is on its home landmass.
PIN_NUDGE = {1: (-8, 9), 2: (8, 5), 3: (-4, -7), 4: (-5, 8),
             5: (9, 7), 6: (12, -4), 7: (4, 4), 8: (2, -8),
             9: (-8, 5), 10: (6, 3), 11: (-6, -9), 12: (7, -5),
             13: (-4, 0)}

TABS = [("MIDDLE EAST", 8, (168, 30, 38)),
        ("EUROPE", 8, NAVY),
        ("ASIA", 7, (110, 60, 130)),
        ("N. AMERICA", 7, (20, 120, 120)),
        ("LATIN AMERICA", 5, (46, 125, 70)),
        ("AFRICA", 6, (0, 90, 160)),
        ("OCEANIA & PACIFIC", 4, (100, 100, 100))]

# Brief number -> region tab color. Counts match the BRIEFS grouping
# (Europe 3, Asia 7, N. America 7, Latin America 5, Africa 6,
# Oceania & Pacific 4); index n-14. Only the number is colored;
# city + brief text stay INK. (Middle East has no briefs: all 8 of
# its stories are heroes/cards 1-8.)
BRIEF_COLORS = ([TABS[1][2]] * 3 + [TABS[2][2]] * 7 + [TABS[3][2]] * 7 +
                [TABS[4][2]] * 5 + [TABS[5][2]] * 6 + [TABS[6][2]] * 4)

UTC_ITEMS = ("M7.5 quake off the Aleutians · Houthi missiles intercepted · "
             "Spain's right wins election · Ebola deaths pass 6,000")

DATE_CHECK_ITEMS = ("29 Nov — M7.5 quake off the Aleutians · "
                    "29 Nov — Houthi missiles intercepted over Jazan · "
                    "29 Nov — Spain's right wins snap election")


# ---------------------------------------------------------------- new scenes (v4)
SERIF_I = FB + "LiberationSerif-Italic.ttf"
RULE = (200, 190, 170)  # thin separator grey


def scene21_note(s):
    """Bahrain protest note: ministry building, Bahrain + Lebanon flags,
    desk with a sealed envelope handed over by a diplomat."""
    s.R(0, 0, 1, 0.42, (150, 195, 230))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    s.sun(0.88, 0.12, 0.04)
    # ministry building with columns + pediment, filling the middle
    s.R(0.04, 0.42, 0.96, 0.72, (215, 205, 185))
    s.P([(0.02, 0.42), (0.50, 0.28), (0.98, 0.42)], fill=(150, 140, 120))
    for fx in (0.10, 0.24, 0.38, 0.52, 0.66, 0.80):
        s.R(fx, 0.44, fx + 0.035, 0.72, (240, 235, 220))
    s.R(0.44, 0.56, 0.56, 0.72, (60, 60, 70))
    s.R(0.04, 0.42, 0.96, 0.46, (200, 185, 155))
    # Bahrain flag (red/white serrated) on a pole, left
    s.flagpole(0.08, 0.10, 0.42)
    s.R(0.08, 0.10, 0.30, 0.30, (255, 255, 255))
    s.P([(0.08, 0.10), (0.16, 0.14), (0.08, 0.18), (0.16, 0.22),
         (0.08, 0.26), (0.16, 0.30), (0.30, 0.30), (0.30, 0.10)],
        fill=(206, 17, 38))
    # Lebanon flag (red-white-red + cedar) on a pole, right
    s.flagpole(0.70, 0.10, 0.42)
    s.R(0.70, 0.10, 0.92, 0.30, (255, 255, 255))
    s.R(0.70, 0.10, 0.92, 0.165, (206, 17, 38))
    s.R(0.70, 0.235, 0.92, 0.30, (206, 17, 38))
    s.P([(0.81, 0.17), (0.82, 0.20), (0.84, 0.19), (0.83, 0.22),
         (0.85, 0.22), (0.82, 0.235), (0.80, 0.235), (0.79, 0.22),
         (0.81, 0.22), (0.80, 0.19), (0.82, 0.20)], fill=(0, 122, 61))
    # desk + sealed envelope + red wax seal, foreground
    s.R(0.18, 0.78, 0.82, 0.88, (110, 75, 45))
    s.R(0.30, 0.66, 0.52, 0.78, (255, 255, 255), outline=(120, 120, 120),
        width=1)
    s.LN(0.33, 0.69, 0.49, 0.69, (40, 40, 40), width=1)
    s.LN(0.33, 0.72, 0.49, 0.72, (40, 40, 40), width=1)
    s.LN(0.33, 0.75, 0.43, 0.75, (40, 40, 40), width=1)
    s.EC(0.41, 0.72, 0.022, 0.022 * s.w / s.h, (206, 17, 38))
    s.EC(0.41, 0.72, 0.012, 0.012 * s.w / s.h, (150, 10, 25))
    # second envelope + inkwell on the desk
    s.R(0.56, 0.70, 0.72, 0.78, (240, 235, 220), outline=(120, 120, 120),
        width=1)
    s.LN(0.58, 0.73, 0.70, 0.73, (40, 40, 40), width=1)
    s.R(0.76, 0.74, 0.80, 0.78, (30, 30, 40))
    # diplomat in a dark suit handing the envelope over
    s.person(0.12, 0.98, (30, 30, 40), s=1.15)
    s.LN(0.13, 0.82, 0.22, 0.78, (232, 180, 140), width=3)
    s.person(0.90, 0.98, (60, 60, 90), s=1.15)
    s.LN(0.89, 0.82, 0.80, 0.78, (232, 180, 140), width=3)
    # ground + carpet runner
    s.R(0, 0.88, 1, 1, (150, 140, 120))
    s.R(0.30, 0.88, 0.70, 1.0, (140, 40, 40))


def scene22_press(s):
    """West Bank journalist: big video camera on a tripod, PRESS vest,
    stone wall and olive hills behind, dust in the air."""
    s.R(0, 0, 1, 0.40, (150, 195, 230))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    s.sun(0.88, 0.12, 0.04)
    # olive hills + trees
    s.P([(0, 0.40), (0.3, 0.28), (0.6, 0.40)], fill=(120, 150, 90))
    s.P([(0.55, 0.40), (0.8, 0.30), (1, 0.40)], fill=(105, 135, 80))
    for fx, fy in [(0.12, 0.30), (0.38, 0.26), (0.66, 0.32), (0.88, 0.28)]:
        s.LN(fx, 0.40, fx, fy, (90, 60, 35), width=3)
        s.E(fx - 0.05, fy - 0.06, fx + 0.05, fy, (110, 150, 80))
    # stone wall across the middle
    s.R(0, 0.40, 1, 0.62, (180, 165, 140))
    for fx in (0.05, 0.20, 0.35, 0.50, 0.65, 0.80, 0.95):
        s.LN(fx, 0.40, fx, 0.62, (140, 125, 105), width=2)
    s.LN(0, 0.50, 1, 0.50, (140, 125, 105), width=2)
    # big video camera on a tripod, foreground centre-left
    s.LN(0.30, 0.98, 0.30, 0.72, (40, 40, 40), width=4)
    s.LN(0.30, 0.98, 0.20, 0.72, (40, 40, 40), width=3)
    s.LN(0.30, 0.98, 0.40, 0.72, (40, 40, 40), width=3)
    s.R(0.16, 0.56, 0.44, 0.72, (30, 30, 35))
    s.R(0.44, 0.60, 0.52, 0.68, (50, 50, 55))
    s.EC(0.525, 0.64, 0.028, 0.028 * s.w / s.h, (90, 140, 180),
         outline=(200, 200, 200), width=2)
    s.EC(0.20, 0.585, 0.010, 0.010 * s.w / s.h, (220, 40, 40))
    s.R(0.20, 0.52, 0.34, 0.56, (200, 40, 40))
    s.d.text((s.X(0.27), s.Y(0.54)), "TV", font=font(SANS_B, 8),
             fill=(255, 255, 255), anchor="mm")
    s.R(0.16, 0.72, 0.22, 0.76, (220, 40, 40))
    # journalist in a blue PRESS vest behind the camera
    s.person(0.58, 0.98, (30, 90, 180), s=1.2)
    s.R(0.545, 0.76, 0.615, 0.86, (255, 255, 255), outline=(30, 90, 180),
        width=1)
    s.d.text((s.X(0.58), s.Y(0.81)), "PRESS", font=font(SANS_B, 7),
             fill=(30, 90, 180), anchor="mm")
    s.LN(0.58, 0.76, 0.58, 0.66, (40, 40, 40), width=2)
    s.EC(0.58, 0.65, 0.012, 0.012 * s.w / s.h, (30, 30, 30))
    # second reporter with a handheld mic + camera, right
    s.person(0.78, 0.98, (200, 60, 40), s=1.1)
    s.LN(0.78, 0.80, 0.86, 0.70, (40, 40, 40), width=2)
    s.EC(0.86, 0.69, 0.012, 0.012 * s.w / s.h, (30, 30, 30))
    s.person(0.90, 0.98, (60, 140, 80), s=1.0)
    s.R(0.885, 0.78, 0.915, 0.86, (30, 30, 35))
    # dust clouds + a thrown stone in the air
    s.cloud(0.14, 0.66, 1.2, fill=(210, 195, 170))
    s.cloud(0.70, 0.70, 1.0, fill=(215, 200, 175))
    s.EC(0.52, 0.44, 0.012, 0.012 * s.w / s.h, (120, 110, 100))
    # ground
    s.R(0, 0.90, 1, 1, (170, 160, 140))


def scene23_rugby(s):
    """Nations Championship final: stadium bowl, floodlights, crowd,
    green pitch, blue v green teams, oval ball, H-posts, scoreboard."""
    s.R(0, 0, 1, 0.42, (110, 150, 200))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    s.sun(0.86, 0.11, 0.04)
    # stadium bowl with floodlights
    s.P([(0, 0.42), (1, 0.42), (0.92, 0.58), (0.08, 0.58)],
        fill=(220, 220, 215))
    s.R(0.04, 0.42, 0.96, 0.48, (60, 80, 110))
    for fx in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82):
        s.R(fx, 0.43, fx + 0.05, 0.47, (255, 220, 120))
    for fx in (0.06, 0.94):
        s.LN(fx, 0.42, fx, 0.26, (60, 60, 60), width=3)
        s.EC(fx, 0.25, 0.03, 0.03 * s.w / s.h, (255, 240, 180))
        s.EC(fx, 0.25, 0.05, 0.05 * s.w / s.h, (255, 240, 180))
    # crowd dots in the stands
    for fx in (0.12, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.88):
        for fy, c in [(0.51, (200, 60, 40)), (0.54, (255, 255, 255)),
                      (0.51, (40, 120, 60))]:
            s.EC(fx, fy, 0.008, 0.008 * s.w / s.h, c)
    # scoreboard: FRA v RSA
    s.R(0.40, 0.30, 0.60, 0.40, (20, 20, 25))
    s.d.text((s.X(0.50), s.Y(0.35)), "FRA v RSA",
             font=font(SANS_B, 9), fill=(255, 220, 60), anchor="mm")
    # green pitch with white lines
    s.R(0, 0.58, 1, 1, (40, 140, 60))
    s.LN(0.08, 0.62, 0.92, 0.62, (255, 255, 255), width=2)
    s.LN(0.08, 0.94, 0.92, 0.94, (255, 255, 255), width=2)
    s.LN(0.50, 0.58, 0.50, 1.0, (255, 255, 255), width=2)
    # H-shaped goalposts, left and right
    for fx in (0.06, 0.94):
        s.LN(fx, 0.58, fx, 0.78, (255, 255, 255), width=3)
        s.LN(fx - 0.03, 0.70, fx + 0.03, 0.70, (255, 255, 255), width=3)
        s.LN(fx - 0.03, 0.70, fx - 0.03, 0.58, (255, 255, 255), width=2)
        s.LN(fx + 0.03, 0.70, fx + 0.03, 0.58, (255, 255, 255), width=2)
    # oval ball in the air, centre
    s.E(0.47, 0.66, 0.53, 0.71, (255, 255, 255), outline=(120, 60, 30),
        width=1)
    s.LN(0.485, 0.685, 0.515, 0.685, (120, 60, 30), width=1)
    # blue team (France) vs green team (South Africa)
    s.person(0.30, 0.97, (0, 60, 160), s=1.15)
    s.person(0.42, 0.97, (0, 60, 160), s=1.15)
    s.person(0.62, 0.97, (0, 130, 60), s=1.15)
    s.person(0.74, 0.97, (0, 130, 60), s=1.15)
    # ball carrier reaching out + tackler
    s.person(0.52, 0.97, (0, 60, 160), s=1.25)
    s.LN(0.52, 0.76, 0.58, 0.70, (232, 180, 140), width=3)
    s.person(0.68, 0.97, (220, 180, 40), s=1.1)


def scene24_holodomor(s):
    """Holodomor remembrance: dusk sky, wheat field filling the frame,
    a lit candle in the foreground, stars coming out."""
    s.R(0, 0, 1, 0.38, (70, 50, 90))
    s.R(0, 0.30, 1, 0.42, (140, 80, 70))
    for fx, fy in [(0.08, 0.08), (0.20, 0.14), (0.34, 0.06), (0.52, 0.10),
                   (0.68, 0.07), (0.84, 0.12), (0.94, 0.06), (0.44, 0.18)]:
        s.star5(fx, fy, 0.010, (255, 240, 200))
    s.EC(0.88, 0.16, 0.04, 0.04 * s.w / s.h, (240, 220, 180))
    # low sun on the horizon
    s.EC(0.18, 0.38, 0.05, 0.05 * s.w / s.h, (255, 170, 70))
    # wheat field: dense stalks with grain heads across the whole frame
    s.R(0, 0.42, 1, 1, (170, 130, 60))
    for i in range(14):
        fx = 0.03 + i * 0.07
        h = 0.16 + (0.10 if i % 3 == 0 else 0.05 if i % 3 == 1 else 0.0)
        s.LN(fx, 0.98, fx, 0.98 - h - 0.10, (150, 115, 45), width=2)
        # grain head: small oval + kernels
        s.E(fx - 0.014, 0.98 - h - 0.16, fx + 0.014, 0.98 - h - 0.06,
            (220, 175, 70))
        for dy in (-0.14, -0.11, -0.08):
            s.LN(fx - 0.012, 0.98 - h + dy, fx + 0.012, 0.98 - h + dy,
                 (190, 145, 50), width=1)
    # second row of shorter stalks, offset
    for i in range(12):
        fx = 0.06 + i * 0.08
        s.LN(fx, 0.98, fx, 0.82, (140, 105, 40), width=2)
        s.E(fx - 0.011, 0.76, fx + 0.011, 0.82, (210, 165, 65))
    # lit candle on a small stone, foreground centre
    s.R(0.44, 0.86, 0.56, 0.92, (150, 140, 125))
    s.R(0.485, 0.72, 0.515, 0.86, (245, 240, 230))
    s.P([(0.50, 0.62), (0.52, 0.68), (0.48, 0.68)], fill=(255, 180, 40))
    s.P([(0.50, 0.65), (0.515, 0.69), (0.485, 0.69)], fill=(255, 230, 120))
    s.EC(0.50, 0.66, 0.03, 0.03 * s.w / s.h, (255, 200, 90))
    # a few red poppies among the wheat
    for fx, fy in [(0.22, 0.88), (0.78, 0.90), (0.66, 0.86)]:
        s.EC(fx, fy, 0.012, 0.012 * s.w / s.h, (200, 40, 40))
        s.EC(fx, fy, 0.005, 0.005 * s.w / s.h, (40, 40, 40))


def scene25_train(s):
    """Kim's state visit: red train crossing a viaduct, mountains,
    station with China + North Korea flags, waiting officials."""
    s.R(0, 0, 1, 0.40, (150, 195, 230))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    s.sun(0.88, 0.12, 0.04)
    # mountains behind
    s.P([(0, 0.40), (0.22, 0.16), (0.44, 0.40)], fill=(120, 130, 150))
    s.P([(0.18, 0.22), (0.22, 0.16), (0.26, 0.22)], fill=(255, 255, 255))
    s.P([(0.40, 0.40), (0.62, 0.12), (0.84, 0.40)], fill=(100, 112, 135))
    s.P([(0.58, 0.18), (0.62, 0.12), (0.66, 0.18)], fill=(255, 255, 255))
    s.P([(0.78, 0.40), (0.92, 0.24), (1, 0.40)], fill=(120, 130, 150))
    # viaduct + ground
    s.R(0, 0.40, 1, 1, (170, 160, 140))
    for fx in (0.08, 0.26, 0.44, 0.62, 0.80, 0.94):
        s.R(fx, 0.62, fx + 0.04, 0.98, (140, 130, 115))
    s.R(0, 0.58, 1, 0.64, (120, 110, 95))
    # red train: locomotive + three cars, windows lit
    s.R(0.06, 0.44, 0.94, 0.58, (180, 30, 30))
    s.R(0.06, 0.44, 0.94, 0.48, (220, 60, 60))
    s.R(0.06, 0.50, 0.20, 0.58, (140, 20, 20))
    s.R(0.08, 0.46, 0.14, 0.50, (180, 220, 240))
    for fx in (0.24, 0.32, 0.40, 0.48, 0.56, 0.64, 0.72, 0.80, 0.88):
        s.R(fx, 0.49, fx + 0.045, 0.55, (255, 240, 180))
    s.LN(0.06, 0.58, 0.94, 0.58, (40, 40, 40), width=2)
    for fx in (0.12, 0.28, 0.44, 0.60, 0.76, 0.90):
        s.EC(fx, 0.585, 0.012, 0.012 * s.w / s.h, (30, 30, 30))
    # smoke from the locomotive + speed lines
    s.cloud(0.10, 0.36, 1.2, fill=(230, 230, 235))
    s.cloud(0.04, 0.30, 1.0, fill=(240, 240, 245))
    # station platform with China + North Korea flags
    s.R(0.30, 0.72, 0.70, 0.80, (200, 190, 170))
    s.flagpole(0.34, 0.66, 0.72)
    s.R(0.34, 0.66, 0.46, 0.76, (222, 41, 16))
    s.star5(0.375, 0.695, 0.014, (255, 222, 0))
    s.flagpole(0.56, 0.66, 0.72)
    s.R(0.56, 0.66, 0.68, 0.76, (255, 255, 255))
    s.R(0.56, 0.66, 0.68, 0.695, (0, 60, 160))
    s.R(0.56, 0.725, 0.68, 0.76, (206, 17, 38))
    s.EC(0.62, 0.71, 0.014, 0.014 * s.w / s.h, (206, 17, 38))
    # waiting officials on the platform
    for fx, shirt in [(0.38, (30, 30, 30)), (0.48, (30, 30, 30)),
                      (0.64, (60, 60, 90))]:
        s.person(fx, 0.80, shirt, s=0.9)
    # red carpet on the platform
    s.R(0.30, 0.80, 0.70, 0.84, (180, 30, 30))

# ---------------------------------------------------------------- v4 content
# All words from Mana's 40-story summary (stories-mana-29nov-v3.md).
# Edition date ASSUMED "Sunday 29 November 2026" — flag to Mana at preview.
PILL_OFFICIAL = ("OFFICIAL", GREEN, (255, 255, 255))
PILL_REPORT = ("REPORT", (140, 40, 40), (255, 255, 255))
PILL_CLAIM = ("CLAIM", (200, 45, 45), (255, 255, 255))

HEROES4 = [
    ("GAZA · STABILISATION", "TRIAL FORCE",
     "Israel approves Gaza stabilisation force",
     "Trial US-led force will disarm Hamas.",
     "First force to disarm Hamas.",
     "Israeli government", PILL_OFFICIAL),
    ("GAZA · AID", "2 KILLED",
     "MSF staff killed in Gaza clinic strike",
     "UN aid chief condemns the strike on an MSF clinic; two aid workers dead.",
     "Two MSF medics killed.",
     "UN · Tom Fletcher · MSF", PILL_OFFICIAL),
    ("SAUDI ARABIA · DEFENCE", "INTERCEPTED",
     "Saudi intercepts Houthi missiles",
     "Coalition says it destroyed Houthi ballistic missiles aimed at Saudi Arabia.",
     "Coalition: missiles destroyed.",
     "Saudi-led coalition", PILL_CLAIM),
]
HERO_SCENES4 = [scene14_force, scene4, scene1]

SIDEBAR4 = [
    ("24", "killed in Myanmar school-bus crash"),
    ("11", "workers killed in Balochistan"),
    ("140", "Russian drones launched at Ukraine"),
    ("6.2", "Kamchatka quake magnitude"),
    ("8", "soldiers killed in Peru helicopter crash"),
    ("11/22", "KMT mayoral wins in Taiwan"),
]

CARDS4 = [
    ("JERUSALEM · POLITICS", "POWER SHARE",
     "Netanyahu offers Eisenkot power share",
     "PM offers rival Eisenkot a power-sharing deal, asking months more on Iran.",
     "Rotation offer still on the table.",
     "Netanyahu · Eisenkot", PILL_REPORT, scene7),
    ("BAHRAIN · DIPLOMACY", "PROTEST NOTE",
     "Bahrain protests to Lebanon over remarks",
     "Bahrain summons Lebanon's envoy and hands over a formal protest note.",
     "Protest note delivered in Beirut.",
     "Bahrain foreign ministry", PILL_OFFICIAL, scene21_note),
    ("WEST BANK · PRESS", "PROBE OPENED",
     "Settlers attack Spanish TV journalist",
     "Police open a probe after settlers attack journalist Laura de Chiclana.",
     "Police open an investigation.",
     "Israeli police · Laura de Chiclana", PILL_OFFICIAL, scene22_press),
    ("MADRID · ELECTION", "PP + VOX",
     "Spain's right wins snap election",
     "PP and Vox projected to win a majority, ending eight years of Sánchez.",
     "Sánchez era ends after eight years.",
     "PP · Vox · Sánchez", PILL_OFFICIAL, scene8),
    ("ZAPORIZHZHIA · WAR", "140 DRONES",
     "Ukraine hits Russian drone command",
     "Kyiv strikes a drone command post and oil sites in Tatarstan and Samara.",
     "140 drones fired at Ukraine.",
     "Ukrainian forces · Russian forces", PILL_REPORT, scene3),
    ("KAMCHATKA · QUAKE", "M6.2",
     "M6.2 quake shakes Kamchatka",
     "Russia's geophysics agency reports a magnitude 6.2 quake on Kamchatka.",
     "Magnitude 6.2, Russian Far East.",
     "Russian Academy of Sciences", PILL_OFFICIAL, scene2),
    ("TIRANA · PROTEST", "8 HURT",
     "Student protest turns violent in Tirana",
     "Anti-government student protests turn into clashes that hurt eight.",
     "Eight hurt, three arrested.",
     "Student protesters", PILL_REPORT, scene13),
    ("LONDON · RUGBY", "FIRST FINAL",
     "France face South Africa in first final",
     "France and South Africa meet in the first Nations Championship final.",
     "First Nations Championship final.",
     "Nations Championship", PILL_OFFICIAL, scene23_rugby),
    ("KYIV · MEMORY", "1932–1933",
     "World marks Holodomor famine tragedy",
     "The world and Europe mark the 1932–1933 Holodomor famine in Ukraine.",
     "Famine of 1932–1933 remembered.",
     "International community", PILL_REPORT, scene24_holodomor),
    ("BEIJING · DIPLOMACY", "STATE VISIT",
     "Kim accepts invite to visit China",
     "Kim accepts Xi Jinping's invite for a state visit, after turning down Trump.",
     "State visit to China soon.",
     "Kim Jong-un · Xi Jinping", PILL_REPORT, scene25_train),
]

# (n, city, headline, pill-or-None) — pills only where the summary supports
# one: 17 = unnamed investigation report, 22 = unnamed observers/activists,
# 23 = unnamed global report -> SOURCES. 14 is unofficial results (caveat,
# not a source type) -> no pill.
PILL_SOURCES = ("SOURCES", (110, 80, 130), (255, 255, 255))
BRIEFS4 = [
    (14, "TAIPEI", "KMT wins 11 of 22 mayoral races", None),
    (15, "MANDALAY", "School bus plunges into ravine, 24 dead", None),
    (16, "BAGO", "Nationalists protest ICJ genocide ruling", None),
    (17, "TOKYO", "LDP funding scandal shadows Takaichi", PILL_SOURCES),
    (18, "HONG KONG", "Fire guts logistics warehouse", None),
    (19, "KOHLU", "Gunmen kill 11 workers in Balochistan", None),
    (20, "RIYADH", "Pakistan sends troops to Saudi Arabia", None),
    (21, "NEW DELHI", "India pushes bigger parliament, women's quota", None),
    (22, "DHAKA", "Fears of political violence grow in Bangladesh", PILL_SOURCES),
    (23, "ASIA", "Illegal gold rush spreads deadly disease", PILL_SOURCES),
    (24, "LOS ANGELES", "El Niño storm threatens floods", None),
    (25, "WASHINGTON", "Nvidia chief faces Congress on China chips", None),
    (26, "SPACE X", "Musk: Google eyes SpaceX compute", None),
    (27, "NEW YORK", "MLB faces strike and lockout threat", None),
    (28, "MEXICO CITY", "UN rapporteur arrives in Mexico", None),
    (29, "BOSTON", "Storm disrupts East Coast travel", None),
    (30, "AYACUCHO", "Peru helicopter crash kills 8", None),
    (31, "LIMA", "El Niño floods hit Peru and Ecuador", None),
    (32, "BUENOS AIRES", "El Al launches first Israel–Argentina flight", None),
    (33, "LATIN AMERICA", "Press freedom under pressure in Latin America", None),
    (34, "COSTA RICA", "Costa Rica's UN envoy ban stirs debate", None),
    (35, "SOUTH KIVU", "M23 clashes displace thousands in South Kivu", None),
    (36, "DARFUR", "Famine worsens in Darfur and Kordofan", None),
    (37, "SOUTH AFRICA", "ANC official dies in N4 crash", None),
    (38, "NIGERIA", "Nigeria election body faces pressure", None),
    (39, "GUINEA-BISSAU", "Guinea-Bissau delays vote to 2028", None),
    (40, "COMOROS", "Comoros agrees new IMF deal", None),
]

TABS4 = [("TIMUR TENGAH", 6, (168, 30, 38)),
         ("EROPA", 6, NAVY),
         ("ASIA TIMUR & TENGGARA", 6, (110, 60, 130)),
         ("ASIA SELATAN", 5, (0, 90, 160)),
         ("AMERIKA UTARA", 6, (20, 120, 120)),
         ("AMERIKA LATIN", 5, (46, 125, 70)),
         ("AFRIKA", 6, (100, 100, 100))]

TICKER4 = ("Israel approves Gaza stabilisation force · "
           "Spain's right wins election · M6.2 quake hits Kamchatka")
UTC_ITEMS4 = ["Israel approves Gaza force", "Spain's right wins election",
              "M6.2 quake hits Kamchatka", "Taiwan local vote splits",
              "Peru helicopter crash kills 8"]
DATE_CHECK_TEXT4 = ("Every story on this page happened, or was first "
                    "reported, on Sunday 29 November 2026. All 40 items "
                    "come from Mana's 29 Nov summary.")

# (n, lon, lat) — illustrated stories 1-13. 1/2 Gaza, 4 Jerusalem,
# 6 West Bank are one tight Levant cluster; nudges spread them.
PINS4 = [
    (1, 34.45, 31.50), (2, 34.45, 31.50), (3, 42.55, 16.90),
    (4, 35.21, 31.77), (5, 35.50, 33.89), (6, 35.20, 31.90),
    (7, -3.70, 40.40), (8, 35.18, 47.85), (9, 158.65, 53.02),
    (10, 19.82, 41.33), (11, -0.13, 51.50), (12, 30.52, 50.45),
    (13, 116.41, 39.90),
]
PIN_NUDGE4 = {1: (0, 6), 2: (-8, -1), 3: (0, 0), 4: (8, 2),
              5: (0, -2), 6: (9, -8), 7: (0, 0), 8: (0, 0),
              9: (0, 0), 10: (0, 0), 11: (0, 0), 12: (-3, -4),
              13: (0, 0)}
# Optimizer-verified (pins-v4c.py, simulated annealing, seeded, 6 restarts,
# map 340x162, top 810): min pairwise 9.5px (pins 2/5), max displacement
# 12.0px (pin 6).
# r=7 badges are geometrically impossible on this 340x120 map (10 of 13
# pins sit in a ~50x25px Europe/Middle-East region), so r=4 square pins
# (8px) are used, as in v3. All pins on land, right region; Levant pins
# 1/2/4/5/6 are displaced up to 12px (~12-18 deg) — the honest best fit.
# Blue dots: brief stories 14-40 (approximate city coords, r=2).
DOTS4 = [
    (121.56, 25.03), (96.15, 21.98), (96.48, 17.34), (139.69, 35.68),
    (114.17, 22.32), (69.25, 29.90), (46.68, 24.71), (77.21, 28.61),
    (90.41, 23.81), (100.0, 15.0), (-118.24, 34.05), (-77.04, 38.90),
    (-99.0, 31.0), (-74.01, 40.71), (-99.13, 19.43), (-71.06, 42.36),
    (-74.22, -13.16), (-77.04, -12.05), (-58.38, -34.60), (-70.0, -15.0),
    (-84.09, 9.93), (29.0, -3.0), (24.5, 13.0), (28.05, -26.20),
    (8.0, 9.0), (-15.60, 11.86), (43.87, -11.65),
]


def why_line(d, x, y, w, why):
    """One-line 'WHY IT MATTERS ...' — red bold label + regular text.
    Only for heroes (shortened texts, width checked by hand)."""
    f1 = font(SANS_B, 9)
    f2 = font(SANS, 10)
    lab = "WHY IT MATTERS "
    d.text((x, y), lab, font=f1, fill=RED)
    lw = d.textlength(lab, font=f1)
    d.text((x + lw, y), why, font=f2, fill=INK)


def why_block(d, x, y, w, why):
    """'WHY IT MATTERS ...' wrapped to <=2 lines, red bold label + red
    left bar (reference style). Returns the y below the block."""
    f1 = font(SANS_B, 9)
    f2 = font(SANS, 10)
    lab = "WHY IT MATTERS "
    # wrap with a 16px margin: the bold label is wider than the regular
    # font the wrapper measures with, so the drawn line never overshoots
    lines = wrap(d, lab + why, f2, w - 16)[:2]
    yy = y
    first = True
    for ln in lines:
        if first:
            d.text((x + 8, yy), lab, font=f1, fill=RED)
            lw = d.textlength(lab, font=f1)
            d.text((x + 8 + lw, yy), ln[len(lab):], font=f2, fill=INK)
            first = False
        else:
            d.text((x + 8, yy), ln, font=f2, fill=INK)
        yy += 12
    d.rectangle([x, y, x + 3, yy - 2], fill=RED)
    return yy


def mini_pill(d, x, y, spec):
    """Tiny inline pill for briefs (height 9, fits a 9.5px row)."""
    label, bg, fg = spec
    f = font(SANS_B, 7)
    w = int(d.textlength(label, font=f)) + 8
    d.rounded_rectangle([x, y, x + w, y + 9], radius=2, fill=bg)
    d.text((x + 4, y + 1), label, font=f, fill=fg)
    return w


def square_pin4(d, cx, cy, n):
    """Red square map pin, 8x8, white number (reference style)."""
    f = font(SANS_B, 7)
    t = str(n)
    r = 4
    d.rectangle([cx - r, cy - r, cx + r, cy + r], fill=RED,
                outline=(255, 255, 255), width=1)
    d.text((cx - d.textlength(t, font=f) / 2, cy - 5), t, font=f,
           fill=(255, 255, 255))


def square_badge(d, x, y, n):
    """White square badge with dark number (reference style)."""
    f = font(SANS_B, 12)
    t = "%02d" % n
    d.rectangle([x, y, x + 26, y + 20], fill=(255, 255, 255),
                outline=(40, 40, 40), width=1)
    d.text((x + 13 - d.textlength(t, font=f) / 2, y + 4), t, font=f,
           fill=INK)


def pill_at(d, x_right, y, spec):
    label, bg, fg = spec
    f = font(SANS_B, 9)
    w = int(d.textlength(label, font=f)) + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 15], radius=3,
                        fill=bg)
    d.text((x_right - w + 6, y + 2), label, font=f, fill=fg)
    return w


# ---------------------------------------------------------------- v4 layout
# Reference: "THE WORLD ON ONE PAGE — Friday 27 November 2026" (the layout
# Mana sent 1 Dec ~01:59 WIB). Same sections, order and proportions; OUR
# content (40 stories, 29 Nov 2026, 7 regions). The reference's words,
# stories, numbers and date are never copied. Geometry (y): top line 6,
# masthead 18-76, ticker 80-94, tabs 98-118, UTC strip 122-142,
# heroes+sidebar 146-362, cards row1 368-560, row2 564-756,
# Also-on 762-780 (ONE combined heading "27 MORE STORIES ALSO ON SUNDAY
# 29 NOVEMBER", per the user's correction 1 Dec 02:27 WIB), briefs 786-918,
# map heading 786, map 810-972,
# DATE CHECK 924-972, footer 982-1004.

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # 1. Top line: paper name left, story count right (red)
    f = font(SANS_B, 11)
    d.text((M, 6), "THE WORLD ON ONE PAGE", font=f, fill=NAVY)
    t = "40 STORIES · 7 REGIONS · EVERY ONE FROM SUNDAY 29 NOVEMBER 2026"
    f2 = font(SANS_B, 10)
    d.text((W - M - d.textlength(t, font=f2), 7), t, font=f2, fill=RED)

    # 2. Masthead: huge navy serif date, centred
    size = 58
    while size > 40:
        fdate = font(SERIF_B, size)
        t = "Sunday 29 November 2026"
        if d.textlength(t, font=fdate) <= 940:
            break
        size -= 2
    d.text((W / 2 - d.textlength(t, font=fdate) / 2, 18), t, font=fdate,
           fill=NAVY)

    # 3. Red italic serif ticker, centred
    ft = font(SERIF_I, 14)
    w = d.textlength(TICKER4, font=ft)
    d.text((W / 2 - w / 2, 80), TICKER4, font=ft, fill=RED)

    # 4. Region tabs (7, counts sum to 40)
    tw = CW / 7
    y = 98
    for i, (name, n, col) in enumerate(TABS4):
        x = M + i * tw
        d.rounded_rectangle([x + 2, y, x + tw - 2, y + 20], radius=4,
                            fill=col)
        t = f"{name} {n}"
        fs = 11
        ff = font(SANS_B, fs)
        while d.textlength(t, font=ff) > tw - 8 and fs > 8:
            fs -= 1
            ff = font(SANS_B, fs)
        d.text((x + tw / 2 - d.textlength(t, font=ff) / 2, y + 4), t,
               font=ff, fill=(255, 255, 255))

    # 5. UTC strip (navy): label + story items, NO clock times
    d.rectangle([M, 122, W - M, 142], fill=NAVY)
    f = font(SANS_B, 11)
    x = M + 8
    d.text((x, 127), "SUNDAY IN UTC", font=f, fill=GOLD)
    x += d.textlength("SUNDAY IN UTC", font=f) + 14
    f3 = font(SANS, 11)
    fd = font(SANS_B, 11)
    for i, item in enumerate(UTC_ITEMS4):
        if i:
            d.text((x, 127), "·", font=fd, fill=GOLD)
            x += d.textlength("·", font=fd) + 8
        d.text((x, 127), item, font=f3, fill=(255, 255, 255))
        x += d.textlength(item, font=f3) + 8

    # 6. Heroes 1-3 + THE DAY IN NUMBERS sidebar (4 columns)
    hw = CW / 4  # 250
    for i, (city, fact, hl, sm, why, src, pill_spec) in enumerate(HEROES4):
        x = M + i * hw
        sc = S(d, x + 2, 146, x + hw - 2, 242)
        HERO_SCENES4[i](sc)
        square_badge(d, x + 6, 150, i + 1)
        fact_badge(d, x + hw - 2, 150, fact)
        d.text((x + 2, 246), city, font=font(SANS_B, 11), fill=INK)
        pill_at(d, x + hw - 2, 245, pill_spec)
        y = text_block(d, x + 2, 262, hl, font(SERIF_B, 20), INK,
                       hw - 8, 23, max_lines=2)
        text_block(d, x + 2, 312, sm, font(SANS, 11), (60, 60, 60),
                   hw - 8, 13, max_lines=2)
        why_line(d, x + 2, 338, hw - 8, why)
        d.text((x + 2, 352), src, font=font(SANS, 9), fill=GREY)
    for i in (1, 2, 3):
        d.line([M + i * hw, 146, M + i * hw, 362], fill=RULE, width=1)
    # sidebar (navy)
    sx0 = M + 3 * hw
    d.rectangle([sx0, 146, W - M, 362], fill=NAVY)
    d.text((sx0 + 10, 152), "THE DAY IN NUMBERS", font=font(SANS_B, 13),
           fill=GOLD)
    for k, (big, cap) in enumerate(SIDEBAR4):
        y = 178 + k * 30
        d.text((sx0 + 10, y), big, font=font(SERIF_B, 22), fill=GOLD)
        bw = d.textlength(big, font=font(SERIF_B, 22))
        text_block(d, sx0 + 18 + bw, y + 2, cap, font(SANS, 10),
                   (255, 255, 255), hw - 30 - bw, 12, max_lines=2)
    d.line([M, 364, W - M, 364], fill=RULE, width=1)

    # 7. Cards 4-13: 2 rows x 5 cols, scene on top
    cw = CW / 5  # 200
    for idx, (city, fact, hl, sm, why, src, pill_spec, scene_fn) in \
            enumerate(CARDS4):
        r, c = idx // 5, idx % 5
        y0 = 368 + r * 196
        x = M + c * cw
        sc = S(d, x + 2, y0, x + cw - 2, y0 + 76)
        scene_fn(sc)
        square_badge(d, x + 6, y0 + 4, 4 + idx)
        fact_badge(d, x + cw - 2, y0 + 4, fact)
        d.text((x + 2, y0 + 80), city, font=font(SANS_B, 10), fill=INK)
        pill_at(d, x + cw - 2, y0 + 79, pill_spec)
        y = text_block(d, x + 2, y0 + 94, hl, font(SERIF_B, 15), INK,
                       cw - 8, 17, max_lines=2)
        text_block(d, x + 2, y0 + 130, sm, font(SANS, 10), (60, 60, 60),
                   cw - 8, 12, max_lines=2)
        why_block(d, x + 2, y0 + 156, cw - 8, why)
        d.text((x + 2, y0 + 182), src, font=font(SANS, 9), fill=GREY)
    for c in (1, 2, 3, 4):
        d.line([M + c * cw, 368, M + c * cw, 756], fill=RULE, width=1)
    d.line([M, 561, W - M, 561], fill=RULE, width=1)

    # 7b. Thick black divider — the line the user drew on the preview:
    # solid black, 6px (rows 759-764), full width margin to margin.
    # Measured band on his markup: y=759-766. Rows 757-767 are empty
    # in v4 (cards end 756, ALSO ON glyphs start 768), so the line
    # clears all text above and below.
    d.rectangle([M, 759, W - M, 764], fill=(0, 0, 0))

    # 8. ONE combined ALSO ON heading, in the user's exact word order
    # (correction 1 Dec 02:27 WIB: "satuin kalimatnya" — the count and the
    # date are ONE sentence, not two separate elements):
    # "27 MORE STORIES ALSO ON SUNDAY 29 NOVEMBER"
    # Whole line in INK (correction 1 Dec 02:29 WIB: "ganti warna nya
    # jadi hitam" — the red part becomes black, so the combined line is
    # one color), same font (SERIF_B 24), same baseline, starting at (M, 762).
    # The separate small red "27 more stories" (SANS_B 11, right-aligned
    # to x=660) is GONE — the count now lives inside the heading itself.
    # "WHERE IT HAPPENED" stays below the line as the map's heading (§10).
    _f = font(SERIF_B, 24)
    _part1 = "27 MORE STORIES "
    d.text((M, 762), _part1, font=_f, fill=INK)
    d.text((M + d.textlength(_part1, font=_f), 762),
           "ALSO ON SUNDAY 29 NOVEMBER", font=_f, fill=INK)

    # 9. Briefs 14-40: 2 cols (col 1: 14-27, col 2: 28-40)
    col_w = 324
    for idx, (n, city, hl, pill_spec) in enumerate(BRIEFS4):
        col, row = idx // 14, idx % 14
        x = M + col * col_w
        y = 786 + row * 9.5
        fnum = font(SANS_B, 9)
        d.text((x, y), f"{n}.", font=fnum, fill=RED)
        cx = x + 20
        d.text((cx, y), city + " — ", font=font(SANS_B, 9), fill=INK)
        cx += d.textlength(city + " — ", font=font(SANS_B, 9))
        d.text((cx, y), hl, font=font(SANS, 9), fill=INK)
        if pill_spec is not None:
            px = cx + d.textlength(hl, font=font(SANS, 9)) + 5
            mini_pill(d, px, y, pill_spec)

    # 10. Map heading (moved down from the ALSO ON line in v4c, per the
    # user's crop) + map (navy bg, cream continents, red pins 1-13,
    # blue dots 14-40). Map top 810 (was 786 in v4b); bottom stays
    # 972, aligned with the DATE CHECK box bottom.
    d.text((672, 786), "WHERE IT HAPPENED", font=font(SERIF_B, 18),
           fill=INK)
    mx0, my0, mx1, my1 = 672, 810, W - M, 972
    d.rectangle([mx0, my0, mx1, my1], fill=MAPBG)
    mw, mh = mx1 - mx0, my1 - my0

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (90 - lat) / 180 * mh)

    for lo in range(-180, 181, 30):
        x = mx0 + (lo + 180) / 360 * mw
        d.line([(x, my0), (x, my1)], fill=(35, 55, 85), width=1)
    for la in range(-60, 91, 30):
        y = my0 + (90 - la) / 180 * mh
        d.line([(mx0, y), (mx1, y)], fill=(35, 55, 85), width=1)
    for poly in CONTINENTS:
        d.polygon([proj(lo, la) for lo, la in poly], fill=CREAM)
    for lo, la in DOTS4:
        px, py = proj(lo, la)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(80, 140, 220),
                  outline=(255, 255, 255), width=1)
    for n, lo, la in PINS4:
        px, py = proj(lo, la)
        dx, dy = PIN_NUDGE4.get(n, (0, 0))
        square_pin4(d, px + dx, py + dy, n)
    # legend just below the enlarged map, above the footer
    f = font(SANS, 8)
    d.text((672, 976), "■ numbered: pictured above  ·  ● dot: also on Sunday",
           font=f, fill=GREY)

    # 11. DATE CHECK (red box, left ~2/3)
    d.rectangle([M, 924, 660, 972], outline=RED, width=2)
    d.text((M + 10, 930), "DATE CHECK", font=font(SANS_B, 12), fill=RED)
    text_block(d, M + 10, 948, DATE_CHECK_TEXT4, font(SANS, 10), INK,
               628, 12, max_lines=2)

    # 12. Footer: HOW SURE legend + scenes note
    f = font(SANS, 9)
    t = ("HOW SURE:  OFFICIAL an authority's own word, count or data  ·  "
         "REPORTED carried by named outlets  ·  CLAIM one side's word, "
         "unverified  ·  SOURCES unnamed sources")
    d.text((M, 986), t, font=f, fill=INK)
    t2 = "Scenes are drawn illustrations, not photographs."
    d.text((W - M - d.textlength(t2, font=f), 986), t2, font=f, fill=INK)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry-v4e.png")
    img.save(out)


if __name__ == "__main__":
    main()
