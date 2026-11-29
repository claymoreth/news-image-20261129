#!/usr/bin/env python3
"""World Dispatch — Sunday 29 November 2026: The World in One Day.

A one-page newspaper front page, 1024x936, drawn entirely with PIL.
35 stories from Mana's 29 Nov 2026 summary (7 regions, outside Indonesia).
Layout follows the World Dispatch entry of 28 Nov 2026 (1024x936):
masthead + navy ticker, 4x3 featured cards, three numbered lists,
GLOBAL SNAPSHOT map, STORY LOCATOR map, THE DAY IN UTC / DATE CHECK /
EARLIER EVENTS boxes, navy sources strip.

Deterministic: no randomness, no timestamps, no network. Rebuilds
byte-identical. This is the build script; the submitted main.py only
copies the rendered entry.png to /output/entry.png (stdlib only).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 936
M = 11  # outer margin

PAPER = (251, 246, 233)
CREAM = (247, 241, 222)
NAVY = (13, 42, 67)
MAPBG = (18, 58, 90)
RED = (176, 32, 32)
GOLD = (201, 162, 39)
GREEN = (30, 125, 79)
INK = (28, 28, 28)
GREY = (96, 96, 96)
SKY = (146, 196, 228)
SKY_DUSK = (38, 62, 110)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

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


def num_badge(d, cx, cy, n, r=8, bg=NAVY, fg=(255, 255, 255)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg, outline=(255, 255, 255), width=1)
    s = str(n)
    f = font(SANS_B, 9 if len(s) < 2 else 8)
    d.text((cx, cy), s, font=f, fill=fg, anchor="mm")


def text_num_badge(d, x, y, n):
    """Small navy number badge for the card text row (left of region label)."""
    d.rounded_rectangle([x, y, x + 20, y + 12], radius=3, fill=NAVY)
    d.text((x + 10, y + 6), "%02d" % n, font=font(SANS_B, 9),
           fill=(255, 255, 255), anchor="mm")


def official_badge_text(d, x_right, y):
    """Small green OFFICIAL pill for the card text row (right end)."""
    f = font(SANS_B, 6)
    t = "OFFICIAL"
    w = d.textlength(t, font=f) + 8
    d.rounded_rectangle([x_right - w, y, x_right, y + 12], radius=6,
                        fill=GREEN)
    d.text((x_right - w / 2, y + 6), t, font=f, fill=(255, 255, 255),
           anchor="mm")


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
        import math
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((fx + rr * math.cos(ang),
                        fy + rr * math.sin(ang) * self.w / self.h))
        self.P(pts, fill=fill)

    def burst(self, fx, fy, r, fill=(255, 160, 40)):
        import math
        pts = []
        for i in range(24):
            ang = i * math.pi / 12
            rr = r if i % 2 == 0 else r * 0.55
            pts.append((fx + rr * math.cos(ang),
                        fy + rr * math.sin(ang) * self.w / self.h))
        self.P(pts, fill=fill)

    def person(self, fx, fy_feet, shirt, skin=(232, 180, 140), s=1.0):
        self.EC(fx, fy_feet - 0.155 * s, 0.028 * s, 0.028 * s * self.w / self.h, skin)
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
    """Los Angeles quake: leaning tower, cracked road, seismograph on ground."""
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
    # seismograph machine ON THE GROUND, right: instrument box + paper roll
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
    """Russia-Ukraine drone war: night sky, drone swarm, bursts, city below."""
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


# ---------------------------------------------------------------- scenes 4-6
def scene4(s):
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


def scene5(s):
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


def scene6(s):
    """DRC displacement: families walk north with bundles, hills, camp tents."""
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


# ---------------------------------------------------------------- scenes 7-9
def scene7(s):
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


def scene8(s):
    """Netanyahu unity offer: two leaders shake hands, Knesset, Israel flag."""
    s.R(0, 0, 1, 0.55, SKY)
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


def scene9(s):
    """Spain election: ballot box, Spanish flag, voter queue, town hall."""
    s.R(0, 0, 1, 0.55, SKY)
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


# ---------------------------------------------------------------- scenes 10-12
def scene10(s):
    """Indiana bank closure: columned bank, CLOSED sign, dollar, queue."""
    s.R(0, 0, 1, 0.55, SKY)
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


def scene11(s):
    """Palmeiras wins Copa Libertadores: stadium, trophy, green shirts, confetti."""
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


SCENES = [scene1, scene2, scene3, scene4, scene5, scene6,
          scene7, scene8, scene9, scene10, scene11, scene12]


# ---------------------------------------------------------------- world map
# Simplified continent outlines as (lon, lat) polygons, equirectangular.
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


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=MAPBG)
    mw, mh = x1 - x0, y1 - y0

    def proj(lon, lat):
        return (x0 + (lon + 180) / 360 * mw, y0 + (90 - lat) / 180 * mh)

    for poly in CONTINENTS:
        d.polygon([proj(lo, la) for lo, la in poly], fill=CREAM)
    f = font(SANS, 7)
    d.text(proj(-60, 38), "ATLANTIC", font=f, fill=(190, 205, 225))
    d.text(proj(-160, -30), "PACIFIC OCEAN", font=f, fill=(190, 205, 225))
    return proj


# (story no, lon, lat) for the STORY LOCATOR pins (featured 1-12).
LOCATOR_PINS = [
    (1, 46.7, 24.7), (2, -118.2, 34.0), (3, 30.5, 50.4), (4, -77.0, -12.0),
    (5, 67.0, 24.9), (6, 29.2, -2.5), (7, 4.3, 52.1), (8, 35.2, 31.8),
    (9, -3.7, 40.4), (10, -86.0, 40.0), (11, -56.2, -34.9), (12, 151.3, -33.9),
]
PIN_NUDGE = {1: (13, -11), 2: (-13, -11), 3: (13, -11), 4: (-13, 10),
             5: (13, 10), 6: (13, -11), 7: (13, -11), 8: (-14, 10),
             9: (-14, -12), 10: (13, 10), 11: (13, -11), 12: (-13, -11)}

# Red dots for GLOBAL SNAPSHOT: one per story location (all 35).
SNAPSHOT_DOTS = [
    (46.7, 24.7), (-118.2, 34.0), (30.5, 50.4), (-77.0, -12.0),
    (67.0, 24.9), (29.2, -2.5), (4.3, 52.1), (35.2, 31.8),
    (-3.7, 40.4), (-86.0, 40.0), (-56.2, -34.9), (151.3, -33.9),
    (73.1, 33.7), (39.2, 21.5), (47.0, 33.0), (44.8, 41.7),
    (19.8, 41.3), (2.3, 48.9), (-99.1, 19.4), (-75.7, 45.4),
    (-77.0, 38.9), (-57.8, -51.7), (-47.9, -15.8), (-70.7, -33.4),
    (125.8, 39.0), (121.6, 25.0), (116.4, 39.9), (139.7, 35.7),
    (105.9, 21.0), (121.0, 14.6), (103.8, 1.35), (68.0, 41.0),
    (32.6, 0.3), (28.2, -25.7), (145.0, -37.8),
]

# ---------------------------------------------------------------- content
FEATURED = [
    ("M.EAST", "Saudi Coalition Intercepts Houthi Missiles",
     "Three missiles bound for Riyadh stopped."),
    ("N. AMERICA", "LA M5.0 Quake Rattles Los Angeles",
     "40+ aftershocks; glass breaks at airport."),
    ("EUROPE", "Russia-Ukraine Drone Strikes Kill 3",
     "Moscow says 1,000+ drones downed overnight."),
    ("S. AMERICA", "El Niño Floods Swamp Peru and Ecuador",
     "Thousands of homes flooded; highway cut."),
    ("S. ASIA", "Karachi Building Collapse Deaths Rise to 16",
     "Six-storey block under construction falls."),
    ("AFRICA", "DRC M23 Fighting Displaces Thousands",
     "Civilians flee north of Bukavu."),
    ("SE ASIA", "Duterte ICC Trial Begins",
     "Victims' families seek justice in The Hague."),
    ("M.EAST", "Netanyahu Offers Unity Government",
     "Rotation deal offered to rival Eisenkot."),
    ("EUROPE", "Spain Faces Decisive Election",
     "Vote could unseat PM Sánchez."),
    ("N. AMERICA", "Indiana Bank Closure, $6B",
     "Biggest US bank failure in over two years."),
    ("S. AMERICA", "Palmeiras Wins Copa Libertadores",
     "1–0 over Estudiantes in Montevideo."),
    ("OCEANIA", "Bondi Hero Receives Cross of Valour",
     "Ahmed Al-Ahmed honoured in Australia."),
]

LISTS = [
    ("13 – 20", "MORE TOP STORIES", [
        (13, "M.EAST", "Pakistan sends troops to Saudi"),
        (14, "M.EAST", "Houthi threat to Red Sea ports"),
        (15, "M.EAST", "Iraq tightens Iran border"),
        (16, "EUROPE", "Georgia protests for EU path"),
        (17, "EUROPE", "Albania clashes: officer burned"),
        (18, "EUROPE", "ESA first crewed space program"),
        (19, "N. AMERICA", "Albanese arrives in Mexico"),
        (20, "N. AMERICA", "US-Canada defense budget tension"),
    ]),
    ("21 – 27", "GLOBAL HIGHLIGHTS", [
        (21, "N. AMERICA", "US-Canada auto tariff talks"),
        (22, "S. AMERICA", "ITLOS rejects Argentina claim"),
        (23, "S. AMERICA", "Brazil GDP seen contracting 0.3%"),
        (24, "S. AMERICA", "Chile copper data after disaster"),
        (25, "E. ASIA", "North Korea cyber capabilities"),
        (26, "E. ASIA", "China-Taiwan reunification row"),
        (27, "E. ASIA", "China rejects US tariffs"),
    ]),
    ("28 – 35", "KEY UPDATES", [
        (28, "E. ASIA", "Japan PM Takaichi under scrutiny"),
        (29, "SE ASIA", "CLMV summit in Hanoi"),
        (30, "SE ASIA", "Indigenous opposition to AI hub"),
        (31, "SE ASIA", "Singapore shores up business hub"),
        (32, "C. ASIA", "Uzbek-Kazakh border reopens"),
        (33, "AFRICA", "Uganda Ebola mRNA vaccine trial"),
        (34, "AFRICA", "South Africa baobab rescue"),
        (35, "OCEANIA", "Australia floods; Victoria votes"),
    ]),
]

TAG_COLORS = {"M.EAST": (176, 32, 32), "N. AMERICA": (30, 90, 160),
              "S. AMERICA": (40, 120, 80), "EUROPE": (90, 50, 140),
              "S. ASIA": (180, 110, 20), "E. ASIA": (160, 40, 90),
              "AFRICA": (140, 80, 20), "SE ASIA": (20, 130, 130),
              "C. ASIA": (120, 90, 160), "OCEANIA": (20, 110, 150)}

TICKER = ("LA Quake M5.0 Shakes Coast  •  Saudi Coalition Intercepts "
          "Houthi Missiles  •  Russia-Ukraine Drone Strikes Kill 3")

UTC_ITEMS = [
    "LA quake shakes coast",
    "Saudi intercepts missiles",
    "Russia-Ukraine drone strikes",
    "Duterte ICC trial begins",
]
DATE_CHECK_ITEMS = [
    "29 Nov — M5.0 quake off Los Angeles",
    "29 Nov — Saudi coalition intercepts Houthi missiles",
    "29 Nov — Duterte ICC trial begins",
]
EARLIER_ITEMS = [
    "Houthi conflict in the region continues",
    "Russia-Ukraine war grinds on",
    "Duterte ICC case still proceeding",
]


# ---------------------------------------------------------------- layout
def globe_logo(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(204, 40, 40))
    d.ellipse([cx - r * 0.55, cy - r, cx + r * 0.55, cy + r],
              outline=(255, 255, 255), width=2)
    d.line([cx - r, cy, cx + r, cy], fill=(255, 255, 255), width=2)
    d.line([cx, cy - r, cx, cy + r], fill=(255, 255, 255), width=2)
    d.arc([cx - r, cy - r * 0.45, cx + r, cy + r * 0.45], 0, 360,
          fill=(255, 255, 255), width=2)


def fit_headline(d, text, maxw):
    for size in (13, 12, 11):
        f = font(SERIF_B, size)
        if len(wrap(d, text, f, maxw)) <= 2:
            return f
    return font(SERIF_B, 11)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # 1. Masthead
    d.text((M, 3), "World", font=font(SERIF_B, 27), fill=NAVY)
    d.text((M, 31), "Dispatch", font=font(SERIF_B, 27), fill=NAVY)
    globe_logo(d, 158, 30, 16)
    date = "Sunday 29 November 2026"
    f_date = font(SERIF_B, 41)
    dw = d.textlength(date, font=f_date)
    d.text(((W - dw) / 2, 9), date, font=f_date, fill=NAVY)
    # tagline in the empty space right of the date: two lines,
    # right-aligned, Serif Bold 27 — same font AND size as "World Dispatch".
    f_tag = font(SERIF_B, 27)
    d.text((W - M, 3), "The World", font=f_tag, fill=NAVY, anchor="ra")
    d.text((W - M, 31), "in One Day", font=f_tag, fill=NAVY, anchor="ra")
    d.line([M, 62, W - M, 62], fill=NAVY, width=2)

    # 2. Ticker
    d.rectangle([M, 67, W - M, 91], fill=NAVY)
    f_tick = font(SANS_B, 12)
    while d.textlength(TICKER, font=f_tick) > W - 2 * M - 20:
        f_tick = font(SANS_B, f_tick.size - 1)
    tw = d.textlength(TICKER, font=f_tick)
    total = 6 + 5 + tw  # gold dot (6px) + gap + text
    tx0 = (W - total) / 2
    d.ellipse([tx0, 76, tx0 + 6, 82], fill=GOLD)
    d.text((tx0 + 11, 79), TICKER, font=f_tick, fill=(255, 255, 255),
           anchor="lm")

    # 3. Featured grid 4 x 3
    cw, ch, gap = 246, 155, 6
    scene_h = 91
    gy = 97
    for row in range(3):
        for col in range(4):
            i = row * 4 + col
            x = M + col * (cw + gap)
            y = gy + row * (ch + gap)
            region, headline, summary = FEATURED[i]
            d.rectangle([x, y, x + cw, y + ch], fill=(255, 255, 255),
                        outline=(200, 190, 170), width=1)
            sc = S(d, x + 1, y + 1, x + cw - 1, y + scene_h)
            SCENES[i](sc)
            by = y + scene_h + 5
            text_num_badge(d, x + 6, by, i + 1)
            d.text((x + 30, by), region, font=font(SANS_B, 9), fill=RED)
            official_badge_text(d, x + cw - 6, by)
            hf = fit_headline(d, headline, cw - 12)
            text_block(d, x + 6, by + 13, headline, hf, INK, cw - 12, 15,
                       max_lines=2)
            sf = font(SANS, 9)
            text_block(d, x + 6, by + 44, summary, sf, (60, 60, 60),
                       cw - 12, 10, max_lines=1)

    # 4. Numbered lists + GLOBAL SNAPSHOT
    ly = 576
    list_w = 244
    snap_x = 763
    for li, (rng, title, items) in enumerate(LISTS):
        x = M + li * (list_w + gap)
        d.rectangle([x, ly, x + list_w, ly + 20], fill=NAVY)
        f_rng = font(SANS_B, 10)
        f_ttl = font(SANS_B, 9)
        rw = d.textlength(rng, font=f_rng)
        tw2 = d.textlength(title, font=f_ttl)
        gx = x + (list_w - (rw + 9 + tw2)) / 2
        d.text((gx, ly + 10), rng, font=f_rng,
               fill=(255, 255, 255), anchor="lm")
        d.text((gx + rw + 9, ly + 10), title, font=f_ttl,
               fill=GOLD, anchor="lm")
        d.rectangle([x, ly + 20, x + list_w, ly + 170], fill=CREAM,
                    outline=(200, 190, 170), width=1)
        ry = ly + 23
        for n, tag, text in items:
            d.text((x + 5, ry), str(n), font=font(SANS_B, 9), fill=RED)
            d.text((x + 25, ry), tag, font=font(SANS_B, 7),
                   fill=TAG_COLORS[tag])
            text_block(d, x + 80, ry, text, font(SANS, 9), INK,
                       list_w - 84, 10, max_lines=2)
            ry += 19
            if n != items[-1][0]:
                d.line([x + 5, ry - 2, x + list_w - 5, ry - 2],
                       fill=(220, 210, 190), width=1)
    # snapshot map
    d.rectangle([snap_x, ly, W - M, ly + 20], fill=NAVY)
    d.text((snap_x + (W - M - snap_x) / 2, ly + 10), "GLOBAL SNAPSHOT",
           font=font(SANS_B, 10), fill=(255, 255, 255), anchor="mm")
    proj = draw_map(d, snap_x, ly + 20, W - M, ly + 170)
    for lo, la in SNAPSHOT_DOTS:
        px, py = proj(lo, la)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(220, 40, 40),
                  outline=(255, 255, 255), width=1)

    # 5. Footer row: locator / UTC / date check / earlier events
    fy = 753
    fh = 139
    # STORY LOCATOR
    loc_x, loc_w = M, 336
    d.rectangle([loc_x, fy, loc_x + loc_w, fy + 19], fill=NAVY)
    d.text((loc_x + loc_w / 2, fy + 9), "STORY LOCATOR",
           font=font(SANS_B, 10), fill=(255, 255, 255), anchor="mm")
    proj2 = draw_map(d, loc_x, fy + 19, loc_x + loc_w, fy + fh)
    for n, lo, la in LOCATOR_PINS:
        px, py = proj2(lo, la)
        dx, dy = PIN_NUDGE[n]
        num_badge(d, px + dx, py + dy, n, r=8)
    # THE DAY IN UTC
    utc_x, utc_w = 353, 195
    d.rectangle([utc_x, fy, utc_x + utc_w, fy + fh], fill=CREAM,
                outline=(200, 190, 170), width=1)
    d.text((utc_x + utc_w / 2, fy + 9), "THE DAY IN UTC",
           font=font(SANS_B, 12), fill=NAVY, anchor="ma")
    uy = fy + 45
    for item in UTC_ITEMS:
        d.ellipse([utc_x + 9, uy + 3, utc_x + 14, uy + 8], fill=RED)
        uy = text_block(d, utc_x + 19, uy, item, font(SANS, 9), INK,
                        utc_w - 26, 11, max_lines=2) + 6
    # DATE CHECK
    dc_x, dc_w = 554, 156
    d.rectangle([dc_x, fy, dc_x + dc_w, fy + fh], fill=CREAM,
                outline=(200, 190, 170), width=1)
    d.text((dc_x + dc_w / 2, fy + 9), "DATE CHECK", font=font(SANS_B, 11),
           fill=RED, anchor="ma")
    dy = fy + 30
    for item in DATE_CHECK_ITEMS:
        dy = text_block(d, dc_x + 8, dy, item, font(SANS, 9), INK,
                        dc_w - 16, 11, max_lines=2) + 8
    # EARLIER EVENTS
    ee_x, ee_w = 717, 296
    d.rectangle([ee_x, fy, ee_x + ee_w, fy + fh], fill=CREAM,
                outline=(200, 190, 170), width=1)
    d.text((ee_x + ee_w / 2, fy + 9), "EARLIER EVENTS",
           font=font(SANS_B, 11), fill=RED, anchor="ma")
    ey = fy + 30
    for item in EARLIER_ITEMS:
        d.ellipse([ee_x + 9, ey + 3, ee_x + 14, ey + 8], fill=RED)
        ey = text_block(d, ee_x + 19, ey, item, font(SANS, 9), INK,
                        ee_w - 26, 11, max_lines=2) + 8

    # 6. Navy footer strip
    sy = 898
    d.rectangle([M, sy, W - M, sy + 27], fill=NAVY)
    src = ("Sources: Mana's 29 Nov summary · Scenes are drawn illustrations, "
           "not photographs.")
    f_src = font(SANS, 9)
    d.text((M + 8, sy + 13), src, font=f_src, fill=(255, 255, 255),
           anchor="lm")
    claim = "35 STORIES · 7 REGIONS"
    f_cl = font(SANS_B, 9)
    d.text((W - M - 8 - d.textlength(claim, font=f_cl), sy + 13), claim,
           font=f_cl, fill=GOLD, anchor="lm")

    out = os.environ.get("RENDER_OUT", "entry.png")
    img.save(out)


if __name__ == "__main__":
    main()
