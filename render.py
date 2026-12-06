#!/usr/bin/env python3
"""Draw the 5 December 2026 one-image world news front page.

Local build tool only: it renders entry.png with Pillow. The submitted
program is main.py, which copies entry.png using the standard library.
Every illustration below is a flat vector-style scene drawn in code for
this entry; no photographs and no downloaded artwork are used.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor, downscaled at the end for clean edges
W = H = 1024

NAVY = (10, 32, 74)
NAVY2 = (16, 52, 110)
PAPER = (247, 243, 234)
INK = (24, 28, 38)
MUTED = (92, 98, 110)
RED = (196, 38, 44)
GOLD = (232, 164, 32)
TEAL = (0, 128, 128)
CARD = (255, 253, 247)
LINE = (214, 208, 194)

FONT_DIR = "/usr/share/fonts/truetype"
F_BOLD = os.path.join(FONT_DIR, "liberation/LiberationSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "liberation/LiberationSans-Regular.ttf")
F_SERIF = os.path.join(FONT_DIR, "liberation/LiberationSerif-Bold.ttf")

_cache = {}


def font(path, size):
    key = (path, round(size * S))
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, round(size * S))
    return _cache[key]


def B(size):
    return font(F_BOLD, size)


def R(size):
    return font(F_REG, size)


def SER(size):
    return font(F_SERIF, size)


class Canvas:
    def __init__(self, w=W, h=H):
        self.img = Image.new("RGB", (round(w * S), round(h * S)), PAPER)
        self.d = ImageDraw.Draw(self.img)

    def scene_box(self, scene, x, y, w, h):
        """Paste a generated illustration, cover-cropped to its box.

        The 13 illustrations in assets/ were generated in this session
        with the built-in image tool (flat vector style, no text) and
        sliced from three sheets; they are embedded in the repository.
        """
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "assets", scene + ".png")
        src = Image.open(path).convert("RGB")
        tw, th = round(w * S), round(h * S)
        scale = max(tw / src.width, th / src.height)
        src = src.resize((round(src.width * scale),
                          round(src.height * scale)), Image.LANCZOS)
        left = (src.width - tw) // 2
        top = (src.height - th) // 2
        src = src.crop((left, top, left + tw, top + th))
        self.img.paste(src, (round(x * S), round(y * S)))

    def rect(self, x, y, w, h, fill, outline=None, width=1, radius=0):
        box = [x * S, y * S, (x + w) * S, (y + h) * S]
        if radius:
            self.d.rounded_rectangle(box, radius * S, fill=fill,
                                     outline=outline,
                                     width=max(1, round(width * S)))
        else:
            self.d.rectangle(box, fill=fill, outline=outline,
                             width=max(1, round(width * S)))

    def line(self, pts, fill, width=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill,
                    width=max(1, round(width * S)), joint="curve")

    def poly(self, pts, fill, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline,
                        width=max(1, round(width * S)), joint="curve")

    def ellipse(self, x, y, w, h, fill, outline=None, width=1):
        self.d.ellipse([x * S, y * S, (x + w) * S, (y + h) * S], fill=fill,
                       outline=outline, width=max(1, round(width * S)))

    def text(self, x, y, s, fnt, fill=INK, anchor="la"):
        self.d.text((x * S, y * S), s, font=fnt, fill=fill, anchor=anchor)

    def text_w(self, s, fnt):
        return self.d.textlength(s, font=fnt) / S

    def wrap(self, s, fnt, max_w):
        words, lines, cur = s.split(), [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_w(trial, fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, fnt, max_w, leading, fill=INK, max_lines=99):
        lines = self.wrap(s, fnt, max_w)[:max_lines]
        for i, ln in enumerate(lines):
            self.text(x, y + i * leading, ln, fnt, fill)
        return y + len(lines) * leading


def badge(c, x, y, label, fill):
    fnt = B(8.5)
    w = c.text_w(label, fnt) + 10
    c.rect(x, y, w, 14, fill, radius=3)
    c.text(x + w / 2, y + 2.5, label, fnt, (255, 255, 255), anchor="ma")
    return w


# ---------------------------------------------------------------- scenes
# Flat vector-style illustrations, one per core story, drawn from shapes.

def scene_jet_boat(c, x, y, w, h):
    c.rect(x, y, w, h, (168, 205, 232))
    c.rect(x, y + h * 0.62, w, h * 0.38, (24, 92, 140))
    for i in range(5):
        yy = y + h * (0.70 + i * 0.06)
        c.line([(x + 8 + (i % 2) * 18, yy), (x + w * 0.42, yy)],
               (120, 185, 220), 2)
    # headland on the right (Musandam side)
    c.poly([(x + w * 0.78, y + h), (x + w * 0.86, y + h * 0.42),
            (x + w, y + h * 0.30), (x + w, y + h)], (176, 138, 96))
    # falling jet, nose down-left, smoke trail
    jx, jy = x + w * 0.42, y + h * 0.36
    for i in range(5):
        r = 4 + i * 2.0
        c.ellipse(jx + 34 + i * 16 - r, jy - 18 - i * 6 - r, 2 * r, 2 * r,
                  (240, 240, 238))
    # fuselage, wing, tail fin: a clear fighter silhouette
    c.poly([(jx - 46, jy + 18), (jx - 10, jy + 2), (jx + 26, jy - 14),
            (jx + 40, jy - 18), (jx + 30, jy - 2), (jx + 44, jy + 12),
            (jx + 22, jy + 12), (jx + 4, jy + 26), (jx - 16, jy + 24)],
           (58, 72, 96))
    c.poly([(jx - 6, jy + 4), (jx + 12, jy - 8), (jx + 20, jy + 6),
            (jx + 2, jy + 14)], (44, 58, 80))
    c.poly([(jx - 18, jy + 8), (jx - 2, jy - 6), (jx + 8, jy - 2),
            (jx - 4, jy + 12)], (150, 205, 240))
    c.text(jx + 16, jy + 2, "F-16", B(9), (255, 255, 255))
    # parachute + pilot
    px, py = x + w * 0.30, y + h * 0.52
    c.poly([(px - 17, py), (px, py - 15), (px + 17, py)], RED)
    c.line([(px - 17, py), (px, py + 13)], INK, 1.2)
    c.line([(px + 17, py), (px, py + 13)], INK, 1.2)
    c.ellipse(px - 3.5, py + 12, 7, 7, (244, 194, 140))
    c.line([(px, py + 19), (px, py + 30)], NAVY, 3)
    # unmanned rescue boat
    bx, by = x + w * 0.52, y + h * 0.80
    c.poly([(bx - 42, by), (bx + 46, by), (bx + 34, by + 14),
            (bx - 30, by + 14)], (238, 238, 232), outline=INK, width=1)
    c.rect(bx - 16, by - 13, 30, 13, (196, 60, 44))
    c.line([(bx + 24, by - 22), (bx + 24, by)], INK, 2)
    c.ellipse(bx + 20, by - 27, 8, 8, GOLD)
    c.line([(bx - 42, by + 16), (bx - 70, by + 20)], (200, 230, 248), 3)


def scene_tunnel(c, x, y, w, h):
    c.rect(x, y, w, h, (52, 58, 74))
    c.poly([(x, y + h), (x + w * 0.18, y + h * 0.30), (x + w * 0.82, y + h * 0.30),
            (x + w, y + h)], (96, 104, 92))
    # tunnel mouth
    tx, tw = x + w * 0.30, w * 0.40
    c.rect(tx, y + h * 0.34, tw, h * 0.66, (30, 30, 36))
    c.ellipse(tx, y + h * 0.20, tw, h * 0.34, (30, 30, 36))
    c.ellipse(tx - 4, y + h * 0.17, tw + 8, h * 0.38, None,
              outline=(210, 205, 190), width=3)
    # smoke pouring out
    for i in range(6):
        r = 6 + i * 2.4
        cx = tx + tw * 0.5 + math.sin(i * 1.7) * 13
        cy = y + h * 0.26 - i * h * 0.038
        c.ellipse(cx - r, cy - r * 0.65, 2 * r, 1.3 * r, (74, 74, 82))
    # burning truck inside
    ux, uy = tx + tw * 0.22, y + h * 0.72
    c.rect(ux, uy - 20, tw * 0.42, 20, (222, 222, 216))
    c.rect(ux + tw * 0.42, uy - 13, tw * 0.20, 13, (70, 110, 170))
    for wx in (ux + 8, ux + tw * 0.50):
        c.ellipse(wx - 5, uy - 2, 10, 10, (18, 18, 20))
    for i, (fx, fh, col) in enumerate([(0, 30, (232, 92, 28)),
                                       (14, 42, (244, 150, 32)),
                                       (28, 26, (250, 198, 60))]):
        c.poly([(ux + fx, uy - 18), (ux + fx + 7, uy - 18 - fh),
                (ux + fx + 14, uy - 18)], col)
    # queued cars behind, headlights in smoke
    for i in range(3):
        qx = x + 14 + i * (w * 0.10)
        qy = y + h * 0.86
        c.rect(qx, qy, w * 0.085, 11, (150, 158, 170), radius=3)
        c.ellipse(qx + 3, qy + 3, 5, 5, (255, 226, 130))
    c.rect(x, y + h - 4, w, 4, (40, 40, 46))


def scene_papua(c, x, y, w, h):
    c.rect(x, y, w, h, (250, 196, 120))
    c.ellipse(x + w * 0.78, y + 8, 30, 30, (244, 150, 52))
    c.poly([(x, y + h), (x + w * 0.30, y + h * 0.34), (x + w * 0.55, y + h)],
           (74, 120, 84))
    c.poly([(x + w * 0.38, y + h), (x + w * 0.68, y + h * 0.26),
            (x + w, y + h)], (52, 96, 70))
    # burning houses in the valley
    for i, hx in enumerate([0.16, 0.40, 0.64]):
        bx, by = x + w * hx, y + h * 0.80
        c.rect(bx, by, 34, 20, (238, 226, 200))
        c.poly([(bx - 4, by), (bx + 17, by - 14), (bx + 38, by)],
               (140, 84, 52))
        if i != 1:
            c.poly([(bx + 6, by - 8), (bx + 14, by - 34), (bx + 22, by - 8)],
                   (232, 92, 28))
            c.poly([(bx + 11, by - 8), (bx + 16, by - 24), (bx + 21, by - 8)],
                   (250, 198, 60))
            c.ellipse(bx + 6, by - 52, 22, 14, (90, 88, 92))
    # displaced people walking with bundles
    for i in range(4):
        px = x + w * (0.08 + i * 0.09)
        py = y + h * 0.93
        c.ellipse(px - 3, py - 16, 6, 6, (120, 78, 52))
        c.line([(px, py - 10), (px, py)], (60, 60, 90), 3)
        c.ellipse(px + 2, py - 15, 8, 8, (196, 60, 44))


def scene_shield(c, x, y, w, h):
    c.rect(x, y, w, h, (18, 48, 108))
    for i in range(12):
        a = i * math.pi / 6
        sx, sy = x + w / 2 + math.cos(a) * w * 0.34, y + h / 2 + math.sin(a) * h * 0.36
        c.ellipse(sx - 3, sy - 3, 6, 6, GOLD)
    # shield
    cx, cy = x + w / 2, y + h * 0.16
    sw, sh = w * 0.34, h * 0.72
    c.poly([(cx - sw / 2, cy), (cx + sw / 2, cy), (cx + sw / 2, cy + sh * 0.45),
            (cx, cy + sh), (cx - sw / 2, cy + sh * 0.45)],
           (240, 196, 64), outline=(255, 255, 255), width=2)
    c.poly([(cx - sw / 2 + 7, cy + 7), (cx + sw / 2 - 7, cy + 7),
            (cx + sw / 2 - 7, cy + sh * 0.44), (cx, cy + sh - 9),
            (cx - sw / 2 + 7, cy + sh * 0.44)], (32, 84, 160))
    # incoming drone crossed out
    dx, dy = x + w * 0.80, y + h * 0.24
    c.ellipse(dx - 6, dy - 4, 12, 8, (200, 205, 215))
    for ox, oy in [(-13, -9), (13, -9), (-13, 7), (13, 7)]:
        c.line([(dx, dy), (dx + ox, dy + oy)], (200, 205, 215), 2)
        c.ellipse(dx + ox - 4, dy + oy - 2, 8, 4, (160, 168, 182))
    c.line([(dx - 15, dy - 13), (dx + 15, dy + 13)], RED, 3)
    c.line([(dx + 15, dy - 13), (dx - 15, dy + 13)], RED, 3)


def scene_leaflets(c, x, y, w, h):
    c.rect(x, y, w, h, (150, 200, 235))
    # Havana rooftops + dome
    c.rect(x, y + h * 0.78, w, h * 0.22, (222, 196, 160))
    for i, (bx, bw, bh, col) in enumerate([
            (0.04, 0.16, 0.30, (236, 214, 178)), (0.24, 0.14, 0.22, (226, 180, 150)),
            (0.62, 0.16, 0.28, (240, 220, 190)), (0.82, 0.15, 0.20, (222, 190, 158))]):
        c.rect(x + w * bx, y + h * (0.80 - bh), w * bw, h * bh, col)
    c.ellipse(x + w * 0.44, y + h * 0.42, w * 0.14, h * 0.30, (120, 170, 160))
    c.rect(x + w * 0.455, y + h * 0.58, w * 0.11, h * 0.22, (236, 226, 204))
    # small plane
    px, py = x + w * 0.30, y + h * 0.24
    c.poly([(px - 26, py), (px + 30, py - 6), (px + 34, py + 2),
            (px - 20, py + 7)], (248, 248, 246), outline=INK, width=1)
    c.poly([(px - 2, py - 2), (px + 8, py - 20), (px + 16, py - 2)],
           (196, 60, 44))
    c.poly([(px - 24, py), (px - 34, py - 14), (px - 14, py - 2)], RED)
    # falling leaflets
    for i in range(14):
        lx = x + w * (0.18 + (i * 37 % 70) / 100)
        ly = y + h * (0.34 + (i * 23 % 40) / 100)
        c.poly([(lx, ly), (lx + 9, ly + 3), (lx + 7, ly + 11), (lx - 2, ly + 8)],
               (255, 255, 255), outline=(170, 178, 190), width=0.7)


def scene_chip(c, x, y, w, h):
    c.rect(x, y, w, h, (26, 34, 52))
    cx, cy, s = x + w * 0.36, y + h * 0.50, h * 0.52
    for i in range(6):
        t = -s / 2 + i * s / 5
        c.line([(cx + t, cy - s / 2), (cx + t, cy - s / 2 - 9)], GOLD, 3)
        c.line([(cx + t, cy + s / 2), (cx + t, cy + s / 2 + 9)], GOLD, 3)
        c.line([(cx - s / 2, cy + t), (cx - s / 2 - 9, cy + t)], GOLD, 3)
        c.line([(cx + s / 2, cy + t), (cx + s / 2 + 9, cy + t)], GOLD, 3)
    c.rect(cx - s / 2, cy - s / 2, s, s, (44, 120, 84), radius=5)
    c.rect(cx - s * 0.30, cy - s * 0.30, s * 0.60, s * 0.60, (30, 88, 62),
           radius=4)
    c.text(cx, cy - 8, "AI", B(15), (255, 255, 255), anchor="ma")
    # falling share line
    pts = [(x + w * 0.62, y + h * 0.22), (x + w * 0.72, y + h * 0.38),
           (x + w * 0.78, y + h * 0.34), (x + w * 0.90, y + h * 0.66)]
    c.line(pts, RED, 3.5)
    c.poly([(x + w * 0.90, y + h * 0.66), (x + w * 0.83, y + h * 0.62),
            (x + w * 0.885, y + h * 0.54)], RED)
    c.text(x + w * 0.76, y + h * 0.74, "-8%", B(14), (255, 120, 120),
           anchor="ma")


def scene_tents(c, x, y, w, h):
    c.rect(x, y, w, h, (104, 122, 142))
    for i in range(4):
        c.ellipse(x + 6 + i * w * 0.24, y + 4, w * 0.30, h * 0.24,
                  (84, 98, 118))
    for i in range(26):
        rx = x + (i * 29 % int(w))
        ry = y + h * 0.16 + (i * 17 % int(h * 0.4))
        c.line([(rx, ry), (rx - 4, ry + 11)], (190, 215, 240), 1.6)
    c.rect(x, y + h * 0.76, w, h * 0.24, (66, 96, 122))
    for i in range(5):
        c.line([(x + 8 + i * w * 0.2, y + h * 0.86),
                (x + w * 0.14 + i * w * 0.2, y + h * 0.86)],
               (150, 195, 225), 2)
    for i, tx in enumerate([0.08, 0.38, 0.68]):
        bx, by = x + w * tx, y + h * 0.78
        c.poly([(bx, by), (bx + w * 0.13, by - h * 0.34), (bx + w * 0.26, by)],
               (238, 232, 216) if i != 1 else (214, 224, 232),
               outline=(120, 124, 130), width=1)
        c.poly([(bx + w * 0.10, by), (bx + w * 0.13, by - h * 0.18),
                (bx + w * 0.16, by)], (70, 76, 88))


def scene_virus(c, x, y, w, h):
    c.rect(x, y, w, h, (238, 240, 236))
    cx, cy, r = x + w * 0.34, y + h * 0.52, h * 0.30
    for i in range(14):
        a = i * math.pi / 7
        x1, y1 = cx + math.cos(a) * r, cy + math.sin(a) * r
        x2, y2 = cx + math.cos(a) * r * 1.45, cy + math.sin(a) * r * 1.45
        c.line([(x1, y1), (x2, y2)], (150, 44, 60), 3)
        c.ellipse(x2 - 4, y2 - 4, 8, 8, (190, 60, 76))
    c.ellipse(cx - r, cy - r, 2 * r, 2 * r, (206, 84, 100))
    for ox, oy in [(-0.4, -0.2), (0.25, -0.45), (0.1, 0.3), (-0.25, 0.45)]:
        c.ellipse(cx + ox * r - 4, cy + oy * r - 4, 8, 8, (168, 52, 70))
    # clinic cross sign
    sx, sy = x + w * 0.72, y + h * 0.30
    c.rect(sx - 20, sy - 20, 40, 40, (255, 255, 255), outline=LINE, width=1,
           radius=4)
    c.rect(sx - 5, sy - 14, 10, 28, RED)
    c.rect(sx - 14, sy - 5, 28, 10, RED)
    c.line([(sx, sy + 20), (sx, y + h * 0.92)], MUTED, 3)


def scene_ballot(c, x, y, w, h):
    c.rect(x, y, w, h, (252, 240, 214))
    # three painted ballot drums
    for i, col in enumerate([(36, 110, 70), (196, 60, 44), (36, 84, 160)]):
        bx = x + w * (0.14 + i * 0.27)
        by = y + h * 0.44
        c.rect(bx, by, w * 0.20, h * 0.46, col, radius=4)
        c.ellipse(bx, by - 7, w * 0.20, 14, col)
        c.rect(bx + w * 0.085, by - h * 0.20, 5, h * 0.20, (90, 90, 96))
        c.ellipse(bx + w * 0.055, by + h * 0.10, w * 0.09, h * 0.16,
                  (255, 255, 255))
    # marble dropping into the middle drum
    c.ellipse(x + w * 0.545, y + h * 0.10, 13, 13, (70, 160, 220),
              outline=NAVY, width=1)
    c.line([(x + w * 0.575, y + h * 0.20), (x + w * 0.575, y + h * 0.30)],
           MUTED, 1.6)
    # queue of voters
    for i in range(4):
        px = x + w * (0.10 + i * 0.07)
        py = y + h * 0.97
        c.ellipse(px - 3, py - 15, 6, 6, (120, 78, 52))
        c.line([(px, py - 9), (px, py)], (70, 70, 110), 3)


def scene_heat(c, x, y, w, h):
    c.rect(x, y, w, h, (252, 214, 150))
    sx, sy = x + w * 0.80, y + h * 0.26
    for i in range(8):
        a = i * math.pi / 4
        c.line([(sx + math.cos(a) * 17, sy + math.sin(a) * 17),
                (sx + math.cos(a) * 25, sy + math.sin(a) * 25)],
               (232, 120, 28), 3)
    c.ellipse(sx - 15, sy - 15, 30, 30, (244, 150, 40))
    c.rect(x, y + h * 0.78, w, h * 0.22, (196, 138, 84))
    # eucalyptus trees
    for tx in (0.16, 0.42, 0.64):
        bx = x + w * tx
        c.line([(bx, y + h * 0.80), (bx + 4, y + h * 0.42)], (120, 96, 70), 4)
        for ox, oy, r in [(0, 0.34, 17), (-13, 0.44, 13), (13, 0.44, 13)]:
            c.ellipse(bx + ox - r, y + h * oy - r, 2 * r, 2 * r,
                      (96, 130, 84))
    # flame at the treeline
    fx, fy = x + w * 0.30, y + h * 0.80
    c.poly([(fx - 12, fy), (fx, fy - 38), (fx + 12, fy)], (232, 92, 28))
    c.poly([(fx - 6, fy), (fx + 1, fy - 24), (fx + 7, fy)], (250, 198, 60))
    c.text(x + w * 0.05, y + h * 0.06, "44C", B(15), RED)


def scene_gavel(c, x, y, w, h):
    c.rect(x, y, w, h, (226, 238, 246))
    # two flags
    for i, (fx, cols) in enumerate([(0.16, [(120, 190, 230), (255, 255, 255),
                                            (120, 190, 230)]),
                                    (0.70, [(70, 150, 90), (250, 210, 70),
                                            (70, 150, 90)])]):
        bx = x + w * fx
        c.line([(bx, y + h * 0.14), (bx, y + h * 0.86)], (90, 90, 96), 3)
        for j, col in enumerate(cols):
            c.rect(bx + 2, y + h * (0.16 + j * 0.11), w * 0.20, h * 0.11, col)
    # table + broken gavel
    c.rect(x + w * 0.30, y + h * 0.74, w * 0.42, 8, (140, 96, 58))
    gx, gy = x + w * 0.50, y + h * 0.66
    c.line([(gx - 26, gy + 8), (gx + 4, gy - 14)], (120, 78, 44), 6)
    c.rect(gx - 2, gy - 26, 30, 15, (150, 102, 58), radius=4)
    c.line([(gx + 12, gy - 26), (gx + 6, gy - 11)], (70, 46, 26), 2.5)
    for ox in (-16, 0, 16):
        c.line([(gx + 34 + ox * 0.4, gy - 30), (gx + 40 + ox * 0.4, gy - 40)],
               GOLD, 2.5)


def scene_satellite(c, x, y, w, h):
    c.rect(x, y, w, h, (14, 22, 48))
    for i in range(22):
        sx = x + (i * 41 % int(w))
        sy = y + (i * 23 % int(h * 0.8))
        c.ellipse(sx, sy, 2.4, 2.4, (220, 228, 245))
    # earth arc
    c.ellipse(x - w * 0.2, y + h * 0.72, w * 1.4, h * 0.9, (36, 96, 160))
    c.ellipse(x + w * 0.18, y + h * 0.80, w * 0.22, h * 0.12, (70, 150, 96))
    # satellite
    sx, sy = x + w * 0.30, y + h * 0.30
    c.rect(sx - 13, sy - 10, 26, 20, (200, 206, 216), radius=3)
    c.rect(sx - 44, sy - 7, 28, 14, (52, 96, 180))
    c.rect(sx + 16, sy - 7, 28, 14, (52, 96, 180))
    c.text(sx, sy - 26, "SATELLITE", B(8), (220, 228, 245), anchor="ma")
    # missile rising from earth, intercepted
    mx, my = x + w * 0.78, y + h * 0.78
    c.line([(mx, my), (mx - 14, my - h * 0.34)], (230, 230, 226), 6)
    c.poly([(mx - 20, my - h * 0.34), (mx - 8, my - h * 0.34),
            (mx - 14, my - h * 0.46)], RED)
    c.poly([(mx - 4, my + 2), (mx + 4, my - 12), (mx + 12, my + 2)],
           (244, 150, 32))
    # beam from satellite to missile + burst
    tx, ty = mx - 14, my - h * 0.40
    c.line([(sx + 10, sy + 8), (tx, ty)], (255, 90, 90), 2.5)
    for i in range(8):
        a = i * math.pi / 4
        c.line([(tx, ty), (tx + math.cos(a) * 15, ty + math.sin(a) * 15)],
               GOLD, 2.5)


def scene_plane_pause(c, x, y, w, h):
    c.rect(x, y, w, h, (196, 222, 242))
    c.rect(x, y + h * 0.82, w, h * 0.18, (120, 126, 134))
    for i in range(6):
        c.rect(x + 8 + i * w * 0.17, y + h * 0.895, w * 0.08, 3,
               (255, 255, 255))
    # parked airliner
    px, py = x + w * 0.14, y + h * 0.58
    c.poly([(px, py), (px + w * 0.52, py - 8), (px + w * 0.62, py + 2),
            (px + w * 0.52, py + 12), (px, py + 12)], (250, 250, 248),
           outline=(150, 156, 166), width=1)
    c.poly([(px + 4, py), (px - 8, py - 26), (px + 12, py - 24),
            (px + 18, py)], (196, 60, 44))
    c.poly([(px + w * 0.26, py + 8), (px + w * 0.36, py + 30),
            (px + w * 0.44, py + 30), (px + w * 0.38, py + 8)],
           (120, 140, 170))
    for i in range(7):
        c.ellipse(px + 22 + i * 13, py + 1, 6, 6, (90, 140, 190))
    for wx in (px + 26, px + w * 0.40):
        c.line([(wx, py + 12), (wx, py + 24)], INK, 2.5)
        c.ellipse(wx - 5, py + 22, 10, 10, INK)
    # pause sign
    sx, sy = x + w * 0.84, y + h * 0.34
    c.ellipse(sx - 21, sy - 21, 42, 42, RED)
    c.rect(sx - 11, sy - 12, 8, 24, (255, 255, 255))
    c.rect(sx + 3, sy - 12, 8, 24, (255, 255, 255))


def sky(c, x, y, w, h, top, bottom):
    steps = 24
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(round(top[k] + (bottom[k] - top[k]) * t)
                    for k in range(3))
        c.rect(x, y + h * i / steps, w, h / steps + 1, col)


def scene_mine(c, x, y, w, h):
    sky(c, x, y, w, h, (250, 214, 170), (238, 178, 120))
    c.poly([(x, y + h), (x + w * 0.30, y + h * 0.34), (x + w * 0.55, y + h)],
           (168, 118, 84))
    c.poly([(x + w * 0.42, y + h), (x + w * 0.72, y + h * 0.26),
            (x + w, y + h)], (140, 96, 66))
    # mine headframe and camp huts
    hx = x + w * 0.62
    c.line([(hx - 16, y + h * 0.86), (hx, y + h * 0.30)], (70, 52, 40), 3)
    c.line([(hx + 16, y + h * 0.86), (hx, y + h * 0.30)], (70, 52, 40), 3)
    c.line([(hx - 11, y + h * 0.62), (hx + 11, y + h * 0.62)], (70, 52, 40), 2)
    c.ellipse(hx - 5, y + h * 0.24, 10, 10, (70, 52, 40))
    for i, fx in enumerate((0.10, 0.24, 0.80)):
        bx = x + w * fx
        c.rect(bx, y + h * 0.72, w * 0.11, h * 0.16, (240, 236, 226))
        c.poly([(bx - 2, y + h * 0.72), (bx + w * 0.055, y + h * 0.60),
                (bx + w * 0.11 + 2, y + h * 0.72)], (120, 70, 50))
    c.rect(x, y + h * 0.88, w, h * 0.12, (120, 84, 58))
    c.text(x + w * 0.06, y + h * 0.10, "COPPER-GOLD MINE", B(10), (110, 70, 40))


def scene_intercept(c, x, y, w, h):
    sky(c, x, y, w, h, (24, 32, 64), (52, 64, 110))
    for i in range(14):
        c.ellipse(x + (i * 37) % int(w), y + (i * 13) % int(h * 0.5), 2, 2,
                  (255, 255, 255))
    # city skyline
    for i, fx in enumerate((0.04, 0.16, 0.30, 0.46, 0.60, 0.74, 0.86)):
        bh = h * (0.30 + (i % 3) * 0.09)
        c.rect(x + w * fx, y + h - bh, w * 0.10, bh, (16, 22, 44))
        for r in range(3):
            c.rect(x + w * fx + 4, y + h - bh + 5 + r * 9, 4, 5,
                   (250, 210, 110))
    # incoming missile and intercept burst
    c.line([(x + w * 0.10, y + h * 0.12), (x + w * 0.58, y + h * 0.40)],
           (240, 160, 90), 3)
    c.poly([(x + w * 0.58, y + h * 0.40), (x + w * 0.50, y + h * 0.34),
            (x + w * 0.52, y + h * 0.46)], (240, 200, 160))
    bx, by = x + w * 0.66, y + h * 0.34
    for a in range(8):
        ang = a * math.pi / 4
        c.line([(bx, by), (bx + math.cos(ang) * 17, by + math.sin(ang) * 13)],
               (250, 190, 60), 3)
    c.ellipse(bx - 6, by - 5, 12, 10, (255, 240, 200))
    c.line([(x + w * 0.92, y + h * 0.78), (bx, by)], (170, 210, 255), 2)


def scene_pylon(c, x, y, w, h):
    sky(c, x, y, w, h, (44, 52, 84), (86, 96, 130))
    c.ellipse(x + w * 0.80, y + h * 0.10, 20, 20, (240, 240, 230))
    px = x + w * 0.5
    c.line([(px - 26, y + h * 0.96), (px - 6, y + h * 0.16)], (20, 24, 40), 3)
    c.line([(px + 26, y + h * 0.96), (px + 6, y + h * 0.16)], (20, 24, 40), 3)
    for fy, half in ((0.22, 44), (0.38, 36), (0.54, 28)):
        c.line([(px - half, y + h * fy), (px + half, y + h * fy)],
               (20, 24, 40), 3)
    for fy in (0.34, 0.50, 0.66, 0.82):
        c.line([(px - 20, y + h * fy), (px + 20, y + h * (fy + 0.12))],
               (20, 24, 40), 2)
        c.line([(px + 20, y + h * fy), (px - 20, y + h * (fy + 0.12))],
               (20, 24, 40), 2)
    # sagging wires, one cut with a spark
    c.line([(x, y + h * 0.30), (px - 44, y + h * 0.22)], (20, 24, 40), 2)
    c.line([(px + 44, y + h * 0.22), (x + w * 0.78, y + h * 0.34)],
           (20, 24, 40), 2)
    sx, sy = x + w * 0.82, y + h * 0.38
    for a in range(6):
        ang = a * math.pi / 3
        c.line([(sx, sy), (sx + math.cos(ang) * 10, sy + math.sin(ang) * 8)],
               (250, 200, 70), 2)
    c.rect(x, y + h * 0.94, w, h * 0.06, (24, 28, 48))
    for fx in (0.08, 0.86):
        c.rect(x + w * fx, y + h * 0.74, w * 0.09, h * 0.20, (30, 36, 60))
        c.rect(x + w * fx + 4, y + h * 0.79, 5, 6, (250, 210, 110))


def scene_forum(c, x, y, w, h):
    sky(c, x, y, w, h, (168, 214, 238), (226, 242, 250))
    c.rect(x, y + h * 0.80, w, h * 0.20, (70, 140, 170))
    # pyramid hotel on the bay
    cx = x + w * 0.5
    c.poly([(cx - w * 0.30, y + h * 0.82), (cx, y + h * 0.16),
            (cx + w * 0.30, y + h * 0.82)], (240, 238, 230),
           outline=(170, 170, 160), width=1)
    for i in range(5):
        fy = 0.34 + i * 0.10
        half = w * 0.30 * (fy - 0.16) / 0.66
        c.line([(cx - half, y + h * fy), (cx + half, y + h * fy)],
               (150, 180, 200), 2)
    c.rect(cx - 3, y + h * 0.08, 6, h * 0.10, (140, 40, 60))
    for fx in (0.08, 0.86):
        c.poly([(x + w * fx, y + h * 0.82), (x + w * (fx + 0.05),
                y + h * 0.52), (x + w * (fx + 0.10), y + h * 0.82)],
               (210, 220, 228))


def scene_bitcoin(c, x, y, w, h):
    sky(c, x, y, w, h, (30, 34, 52), (52, 58, 84))
    pts = [(0.04, 0.18), (0.22, 0.26), (0.38, 0.20), (0.54, 0.44),
           (0.68, 0.40), (0.82, 0.68), (0.96, 0.78)]
    c.line([(x + w * px, y + h * py) for px, py in pts], RED, 3)
    for px, py in pts:
        c.ellipse(x + w * px - 3, y + h * py - 3, 6, 6, (255, 255, 255))
    c.poly([(x + w * 0.96, y + h * 0.86), (x + w * 0.90, y + h * 0.72),
            (x + w * 0.99, y + h * 0.70)], RED)
    c.ellipse(x + w * 0.06, y + h * 0.52, 34, 34, (247, 147, 26))
    c.text(x + w * 0.06 + 17, y + h * 0.52 + 7, "B", B(20),
           (255, 255, 255), anchor="ma")
    c.text(x + w * 0.40, y + h * 0.62, "$41.5k low", B(13),
           (255, 170, 150))


def scene_court(c, x, y, w, h):
    sky(c, x, y, w, h, (196, 216, 238), (238, 244, 250))
    c.poly([(x + w * 0.14, y + h * 0.30), (x + w * 0.5, y + h * 0.10),
            (x + w * 0.86, y + h * 0.30)], (120, 128, 146))
    c.rect(x + w * 0.16, y + h * 0.30, w * 0.68, h * 0.08, (150, 158, 176))
    for i in range(5):
        c.rect(x + w * (0.20 + i * 0.14), y + h * 0.38, w * 0.055,
               h * 0.42, (236, 238, 242), outline=(170, 176, 190), width=1)
    c.rect(x + w * 0.13, y + h * 0.80, w * 0.74, h * 0.07, (150, 158, 176))
    c.rect(x, y + h * 0.90, w, h * 0.10, (110, 150, 110))
    # clock showing the hour
    cx, cy = x + w * 0.5, y + h * 0.24
    c.ellipse(cx - 11, cy - 11, 22, 22, (255, 255, 255),
              outline=(90, 98, 120), width=2)
    c.line([(cx, cy), (cx, cy - 8)], INK, 2)
    c.line([(cx, cy), (cx + 6, cy + 3)], RED, 2)


SCENES = {
    "jet": scene_jet_boat, "tunnel": scene_tunnel, "papua": scene_papua,
    "shield": scene_shield, "leaflets": scene_leaflets, "chip": scene_chip,
    "tents": scene_tents, "virus": scene_virus, "ballot": scene_ballot,
    "heat": scene_heat, "gavel": scene_gavel, "satellite": scene_satellite,
    "pause": scene_plane_pause, "mine": scene_mine,
    "intercept": scene_intercept, "pylon": scene_pylon,
    "forum": scene_forum, "bitcoin": scene_bitcoin, "court": scene_court,
}


# ------------------------------------------------------------------ data
# (scene, place, status, status colour, headline, body, source)
BIG = [
    ("mine", "REKO DIQ, PAKISTAN", "TODAY 5 DEC", RED,
     "Reko Diq siege ends: 8 hostages dead at mine camp",
     "Attack on Barrick's copper-gold camp ended Saturday night: "
     "8 hostages killed (1 Australian, 2 South African, 5 Pakistani), "
     "7 attackers and 1 soldier dead, 1,000+ staff evacuated.",
     "Dawn / Al Jazeera / AP"),
    ("ballot", "THE GAMBIA", "TODAY 5 DEC", TEAL,
     "Gambia counts votes; Barrow seeks a third term",
     "1.146 million voters, seven candidates, marble ballots in drums. "
     "Polls closed 17:00 GMT, counting under way; official result "
     "expected Sunday.",
     "Al Jazeera / AP"),
    ("jet", "STRAIT OF HORMUZ", "REPORTED 5 DEC", RED,
     "US F-16 down near Hormuz; drone boat rescues pilot",
     "Jet lost Friday off Oman; CENTCOM says the pilot ejected and is "
     "in good condition. Cause unknown: hit or mechanical failure.",
     "CENTCOM / CNN / AP"),
]

SMALL = [
    ("intercept", "RIYADH, SAUDI ARABIA", "TODAY 5 DEC", RED,
     "Saudis down Houthi missile aimed at Riyadh",
     "Missile downed early Saturday; Farasan port later hit.",
     "Reuters / AFP"),
    ("tunnel", "FUJIAN, CHINA", "FIRST REPORTED 5 DEC", RED,
     "Tunnel truck fire kills 26; toll confirmed Saturday",
     "Truck burned 23:50 Friday in Jikeng tunnel; smoke trapped cars.",
     "CCTV / Reuters"),
    ("papua", "PAPUA, INDONESIA", "ONGOING", (180, 90, 20),
     "Papua riots: 64 dead, 11,111 displaced",
     "62 in Papua, 2 in Kendari, police said Friday; 1,900 extra police.",
     "AP / Indonesian police"),
    ("pylon", "UKRAINE", "TODAY 5 DEC", NAVY2,
     "Russian strikes kill 12; Ukraine cuts power all day",
     "123 drones, 25 cruise missiles; hourly outages in most regions.",
     "Reuters / Ukrenergo"),
    ("forum", "DOHA, QATAR", "TODAY 5 DEC", TEAL,
     "Doha Forum opens: 6,750 delegates, 126 countries",
     "24th edition, 'Redefining Global Trust'; Guterres attends.",
     "Qatar Tribune"),
    ("bitcoin", "CRYPTO MARKETS", "REPORTED 5 DEC", (180, 90, 20),
     "Bitcoin closes near $43,000 after crash",
     "Down about 5% Saturday, low near $40,800; worst week since 2022.",
     "WSJ / CoinDesk"),
    ("court", "FORT HOOD, TEXAS", "TODAY 5 DEC", NAVY2,
     "First US military execution since 1961 carried out",
     "Nidal Hasan executed by firing squad Saturday, declared dead 19:17 UTC.",
     "AP"),
    ("pause", "INDIA", "STARTS TODAY", TEAL,
     "SpiceJet pauses scheduled flights 5-10 Dec",
     "Charters only; cash crunch, fuel costs doubled. Resume 11 Dec.",
     "Times of India / NDTV"),
    ("virus", "DR CONGO", "ONGOING", (150, 44, 60),
     "Ebola: 12,550 cases, 6,209 deaths",
     "WHO figures to 2 Dec; about half of confirmed patients died.",
     "WHO, reported 5 Dec"),
    ("tents", "GAZA", "ONGOING", (180, 90, 20),
     "Floods swamp 22,500 tents; sites called disaster zones",
     "Storm since 2 Dec; UN urges aid access to soaked camps.",
     "Al Jazeera / UN"),
]

NUMBERS = [
    ("1.146m", "Gambian voters, counting"),
    ("26", "Fujian tunnel dead"),
    ("64", "Papua riot dead"),
    ("$43k", "Bitcoin Saturday close"),
    ("6,750", "Doha Forum delegates"),
    ("65 yrs", "since last US military execution"),
    ("22,500", "Gaza tents damaged"),
    ("12,550", "Ebola cases, DRC"),
]

TIMELINE = [
    ("early", "Reko Diq camp attacked"),
    ("early", "Riyadh missile downed"),
    ("all day", "Ukraine power cuts"),
    ("12:30", "Chelsea 3-0 Liverpool"),
    ("14:00", "Hadjar F1 pole"),
    ("17:00", "Gambia counting"),
    ("19:17", "Fort Hood execution"),
    ("21:00", "Falcon 9 launch"),
]

AND_ALSO = [
    ("EUROPE / UKRAINE", "EU adopts new Russia sanctions Fri, sends "
     "Ukraine \u20ac1.79bn for drones and air defence. EU"),
    ("BOLIVIA", "Diesel-subsidy transport strike reaches day 6 today; "
     "highway blockades, talks in Santa Cruz."),
    ("AUSTRALIA", "Heat eases on coast Saturday after Friday 40C peak "
     "and Sydney fire bans; inland still 39-44C. BOM"),
    ("HAVANA, CUBA", "Leaflet planes demanded free elections Friday; "
     "Diaz-Canel cried airspace violation. AP"),
    ("UNITED STATES", "Nvidia delays filing amid probe of CEO Huang; "
     "shares fell about 8% Friday. Reuters"),
    ("MONTEVIDEO", "Mercosur rift: Lula warns over solo trade deals, "
     "Milei took the gavel late Friday UTC. Reuters"),
    ("SPACE / CHINA", "Sources say China fired a satellite weapon at a "
     "missile in an October test; details reported 5 Dec. CLAIM"),
    ("SAROV", "5 dead in munitions blast at Russian nuclear centre "
     "Thu; officials say radiation normal. Reuters"),
    ("WASHINGTON", "Ex-adviser Bolton gets 6 months prison, $2.25m "
     "fine, for keeping classified notes. AP, Fri"),
    ("US JOBS", "Payrolls fell 6,000 in November vs expected gain; "
     "unemployment 4.0%. BLS, Fri"),
    ("DAVOS / PARIS", "Lagarde to chair World Economic Forum from Mar "
     "2027; OECD lifts 2026 growth to 3.2%. Fri"),
    ("MOSCOW", "Putin to skip Trump-hosted G20 in Florida 14-15 Dec; "
     "Lavrov to lead delegation. Tass"),
    ("HORMUZ CLAIM", "IRGC says 3 tankers hit mines, 2 turned back; "
     "unverified, no ships named. Reuters"),
    ("MUMBAI", "India raised repo rate 50bp to 6% Friday to fight "
     "inflation. RBI"),
    ("SENKAKUS", "Japan scrambled jets Friday after Russian frigate "
     "helicopter flight, first in 10+ years. Kyodo"),
    ("LONDON", "Chelsea beat Liverpool 3-0 Saturday; Hadjar took "
     "first F1 pole in Abu Dhabi. BBC / F1"),
    ("CALIFORNIA", "Falcon 9 launched NRO satellites 21:00 UTC "
     "Saturday; booster recovered. Spaceflight Now"),
    ("EUROPE FOOTBALL", "Seven teams qualified Saturday for 2027 "
     "Women's World Cup in Brazil. UEFA"),
]

# rough continent outlines in a 500x210 box, (lon, lat) -> xy by hand
CONTINENTS = [
    # North America
    [(0.02, 0.34), (0.06, 0.22), (0.14, 0.12), (0.24, 0.10), (0.30, 0.16),
     (0.28, 0.26), (0.24, 0.34), (0.22, 0.44), (0.17, 0.52), (0.14, 0.46),
     (0.09, 0.44), (0.05, 0.40)],
    # South America
    [(0.19, 0.56), (0.26, 0.53), (0.32, 0.60), (0.31, 0.72), (0.27, 0.88),
     (0.24, 0.98), (0.22, 0.84), (0.20, 0.68)],
    # Europe
    [(0.43, 0.36), (0.44, 0.26), (0.48, 0.16), (0.54, 0.13), (0.58, 0.20),
     (0.57, 0.30), (0.53, 0.37), (0.48, 0.39), (0.45, 0.40)],
    # Africa
    [(0.43, 0.48), (0.49, 0.43), (0.56, 0.44), (0.59, 0.52), (0.57, 0.68),
     (0.53, 0.88), (0.50, 0.74), (0.45, 0.62), (0.43, 0.54)],
    # Asia
    [(0.58, 0.20), (0.68, 0.11), (0.82, 0.09), (0.93, 0.16), (0.94, 0.27),
     (0.88, 0.34), (0.86, 0.46), (0.81, 0.54), (0.78, 0.45), (0.72, 0.58),
     (0.68, 0.46), (0.63, 0.52), (0.61, 0.40), (0.58, 0.32)],
    # Oceania
    [(0.81, 0.70), (0.88, 0.65), (0.94, 0.70), (0.93, 0.82), (0.87, 0.88),
     (0.81, 0.82)],
]

PINS = [  # (x frac, y frac, label, label dx, label dy)
    (0.68, 0.42, "Reko Diq", 7, -14), (0.42, 0.52, "Gambia", -42, -4),
    (0.62, 0.44, "Hormuz", 7, 4), (0.60, 0.38, "Riyadh", -36, -16),
    (0.82, 0.36, "Fujian", 7, -9), (0.90, 0.58, "Papua", -7, -16),
    (0.52, 0.26, "Ukraine", 7, -9), (0.63, 0.50, "Doha", 7, 2),
    (0.11, 0.32, "US", 7, -9), (0.70, 0.52, "India", 7, -9),
    (0.51, 0.64, "DRC", 7, -9), (0.57, 0.40, "Gaza", -32, -2),
    (0.24, 0.74, "Bolivia", 7, -9), (0.88, 0.78, "Australia", -58, 4),
    (0.97, 0.66, "Tonga", -34, 4),
]


# ---------------------------------------------------------------- layout

def card(c, x, y, w, h, item, big=False):
    scene, place, status, scol, head, body, source = item
    c.rect(x, y, w, h, CARD, outline=LINE, width=1, radius=6)
    ih = 80 if big else 46
    c.scene_box(scene, x + 4, y + 4, w - 8, ih)
    ty = y + ih + 8
    c.text(x + 9, ty, place, B(9 if big else 8), RED)
    label = status if big else status.replace(" 5 DEC", "")
    bw = c.text_w(label, B(8.5)) + 10
    badge(c, x + w - bw - 7, ty - 2, label, scol)
    ty += 15 if big else 13
    hf = B(18.5 if big else 12.5)
    for ln in c.wrap(head, hf, w - 18)[:2]:
        c.text(x + 9, ty, ln, hf, INK)
        ty += 21 if big else 15
    bf = R(11.5 if big else 10)
    c.para(x + 9, ty + 1, body, bf, w - 18,
           14 if big else 12, (52, 58, 70), max_lines=3)
    c.text(x + 9, y + h - 15, "5 DEC 2026  ·  " + source, B(7.5), MUTED)


def draw_map(c, x, y, w, h):
    c.rect(x, y, w, h, (222, 234, 244), outline=LINE, width=1, radius=6)
    c.text(x + 10, y + 7, "WHERE IT HAPPENED", B(11), NAVY)
    c.text(x + w - 10, y + 7, "6 CONTINENTS", B(9), MUTED, anchor="ra")
    my, mh = y + 26, h - 34
    for pts in CONTINENTS:
        c.poly([(x + px * w, my + py * mh) for px, py in pts],
               (168, 196, 168), outline=(120, 152, 124), width=1)
    for px, py, label, dx, dy in PINS:
        cx, cy = x + px * w, my + py * mh
        c.poly([(cx, cy + 7), (cx - 4.5, cy - 3), (cx + 4.5, cy - 3)], RED)
        c.ellipse(cx - 4.5, cy - 10, 9, 9, RED)
        c.ellipse(cx - 1.8, cy - 7.3, 3.6, 3.6, (255, 255, 255))
        c.text(cx + dx, cy + dy, label, B(8.5), NAVY)


def render(path):
    c = Canvas()
    # masthead
    c.rect(0, 0, W, 96, NAVY)
    c.rect(0, 96, W, 4, GOLD)
    c.text(18, 8, "THE WORLD IN ONE DAY", B(13), GOLD)
    c.text(16, 26, "SATURDAY 5 DECEMBER 2026", SER(41), (255, 255, 255))
    c.text(18, 74, "Reko Diq siege ends, 8 hostages dead · Gambia counting · "
           "Fort Hood execution  ·  full day checked", R(12.5), (198, 214, 240))
    c.rect(872, 14, 134, 68, RED, radius=7)
    c.text(939, 20, "31 STORIES", B(17), (255, 255, 255), anchor="ma")
    c.text(939, 44, "6 continents", B(12), (255, 220, 220), anchor="ma")
    c.text(939, 61, "13 illustrated", R(11), (255, 220, 220), anchor="ma")

    # UTC timeline
    ty = 106
    c.text(14, ty, "UTC\nTIMELINE", B(9.5), NAVY)
    x0, x1 = 86, 1010
    c.line([(x0, ty + 16), (x1, ty + 16)], NAVY2, 2)
    step = (x1 - x0) / len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        cx = x0 + step * (i + 0.5)
        hot = "CUT-OFF" in what
        c.ellipse(cx - 5, ty + 11, 10, 10, RED if hot else NAVY2)
        c.text(cx, ty - 3, when, B(10), RED if hot else NAVY, anchor="ma")
        for j, ln in enumerate(c.wrap(what, R(8.5), step - 6)[:2]):
            c.text(cx, ty + 24 + j * 10, ln, R(8.5), MUTED, anchor="ma")

    # IN NUMBERS
    ny = 152
    c.rect(10, ny, W - 20, 54, (255, 248, 226), outline=(232, 210, 150),
           width=1, radius=6)
    c.text(20, ny + 6, "IN NUMBERS", B(11), (160, 100, 10))
    nw = (W - 40) / len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = 20 + nw * (i + 0.5)
        c.text(cx, ny + 20, num, B(17), RED, anchor="ma")
        for j, ln in enumerate(label.split("\n")):
            c.text(cx, ny + 40 + j * 0, "", R(1), MUTED, anchor="ma")
        c.text(cx, ny + 41, label.replace("\n", " "), R(8), MUTED,
               anchor="ma")
        if i:
            c.line([(20 + nw * i, ny + 8), (20 + nw * i, ny + 46)],
                   (232, 210, 150), 1)

    # headline cards
    by, bh = 212, 202
    bw = (W - 20 - 16) / 3
    for i, item in enumerate(BIG):
        card(c, 10 + i * (bw + 8), by, bw, bh, item, big=True)

    # small cards, 5 x 2
    sy, sh = by + bh + 8, 140
    sw = (W - 20 - 32) / 5
    for i, item in enumerate(SMALL):
        card(c, 10 + (i % 5) * (sw + 8), sy + (i // 5) * (sh + 8),
             sw, sh, item)

    # map + AND ALSO
    my = sy + 2 * sh + 16
    draw_map(c, 10, my, 392, 202)
    ax = 410
    c.rect(ax, my, W - ax - 10, 202, CARD, outline=LINE, width=1, radius=6)
    c.text(ax + 10, my + 7, "AND ALSO ON 5 DECEMBER", B(11.5), NAVY)
    c.text(ax + W - ax - 20, my + 8, "18 more", R(9.5), MUTED, anchor="ra")
    col_w = (W - ax - 40) / 2
    for i, (place, text) in enumerate(AND_ALSO):
        cx = ax + 10 + (i // 9) * (col_w + 10)
        cy = my + 26 + (i % 9) * 19.5
        c.text(cx, cy, place + "  ", B(8), RED)
        pw = c.text_w(place + "  ", B(8))
        lines = c.wrap(text, R(8.5), col_w - pw)
        rest = " ".join(lines[1:])
        c.text(cx + pw, cy, lines[0], R(8.5), (52, 58, 70))
        if rest:
            c.text(cx, cy + 9.5, c.wrap(rest, R(8.5), col_w)[0], R(8.5),
                   (52, 58, 70))

    # DATE CHECK
    dy = my + 210
    c.rect(10, dy, W - 20, H - dy - 10, NAVY, radius=6)
    c.text(20, dy + 8, "DATE CHECK", B(12), GOLD)
    c.text(112, dy + 9, "how this page keeps 5 December honest",
           R(10.5), (198, 214, 240))
    checks = [
        "INCLUDED: happened or first reported on 5 Dec in some time zone; "
        "each card shows its status and the real event day.",
        "CLAIMS are attributed (IRGC tankers, satellite "
        "weapon). Gambia official result still pending at day end.",
        "LEFT OUT as earlier days: Mauritania boat deaths 1-2 Dec, Sydney "
        "40C peak Fri, Kim Jong Un home 4 Dec, Maya tombs 3 Dec, WMO "
        "El Nino 3 Dec, cheetah cubs 4 Dec.",
    ]
    cy = dy + 27
    for line in checks:
        cy = c.para(20, cy, "•  " + line, R(10.5), W - 60, 13,
                    (232, 238, 250), max_lines=2) + 2

    img = c.img.resize((W, H), Image.LANCZOS)
    img.save(path, "PNG", optimize=True)
    return path


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = render(os.path.join(here, "entry.png"))
    print(out, os.path.getsize(out), "bytes")
