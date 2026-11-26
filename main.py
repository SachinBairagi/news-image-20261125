#!/usr/bin/env python3
"""The World in One Day -- Wednesday 25 November 2026.

A pure-standard-library program that draws a newspaper front page summing
up the world news of Wednesday 25 November 2026 and writes it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Deterministic: no network, no clock, no randomness. Every run writes the
same bytes. The picture is drawn pixel by pixel with a small 5x7 bitmap
font defined below, and encoded as a PNG with zlib from the standard
library only.

Layout (1024 x 1024):
  masthead, lead story (Trump tariffs of up to 25% on 14 partners,
  drawn as a container ship under a big 25% badge), two middle stories
  (Huawei guilty of trade-secrets theft; CIA and ODNI breached), a
  sport strip (Sooryavanshi's 28-ball century; the World Chess
  Championship opens), and an ALSO TODAY footer strip.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# Palette.
CREAM = (247, 241, 222)
PAPER = (255, 253, 245)
INK = (20, 33, 61)
RED = (193, 39, 45)
GOLD = (232, 163, 23)
TEAL = (27, 122, 110)
GREEN = (46, 125, 50)
SKY = (29, 78, 137)
SEA = (15, 43, 70)
WHITE = (255, 255, 255)
GREY = (90, 98, 112)
LIGHTBLUE = (120, 170, 210)

# ---------------------------------------------------------------------------
# 5x7 bitmap font, drawn for this entry.
# Each glyph is 7 rows of 5 characters: '#' is ink, '.' is blank.
# ---------------------------------------------------------------------------

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "%": ("#...#", "....#", "...#.", "..#..", ".#...", "#....", "#...#"),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "&": (".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
}


class Canvas:
    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.px = bytearray(background * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def border(self, x, y, w, h, color, t=3):
        self.fill(x, y, w, t, color)
        self.fill(x, y + h - t, w, t, color)
        self.fill(x, y, t, h, color)
        self.fill(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for s in range(steps + 1):
            x = x0 + dx * s // steps
            y = y0 + dy * s // steps
            for a in range(t):
                self.set(x + a, y, color)
                self.set(x, y + a, color)

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, cy + dy, color)

    def ring(self, cx, cy, r, color, t=4):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d = (dx * dx + dy * dy) ** 0.5
                if r - t <= d <= r:
                    self.set(cx + dx, cy + dy, color)

    def triangle(self, pts, color):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            for xx in range(min(xs), max(xs) + 1):
                d0 = (pts[1][0] - pts[0][0]) * (yy - pts[0][1]) - (pts[1][1] - pts[0][1]) * (xx - pts[0][0])
                d1 = (pts[2][0] - pts[1][0]) * (yy - pts[1][1]) - (pts[2][1] - pts[1][1]) * (xx - pts[1][0])
                d2 = (pts[0][0] - pts[2][0]) * (yy - pts[2][1]) - (pts[0][1] - pts[2][1]) * (xx - pts[2][0])
                if (d0 >= 0 and d1 >= 0 and d2 >= 0) or (d0 <= 0 and d1 <= 0 and d2 <= 0):
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "#":
                        self.fill(cx + col * scale, y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text_centered(self, y, s, scale, color, x0=0, x1=None):
        if x1 is None:
            x1 = self.w
        w = self.text_width(s, scale)
        self.text(x0 + (x1 - x0 - w) // 2, y, s, scale, color)


def draw_masthead(c):
    c.text_centered(30, "THE WORLD IN ONE DAY", 6, INK)
    c.text_centered(88, "WEDNESDAY 25 NOVEMBER 2026", 3, RED)
    c.fill(24, 128, 976, 5, RED)
    c.fill(24, 138, 976, 2, INK)


def draw_ship(c, x, y):
    # Stacked containers on deck.
    rows = [
        (RED, TEAL, GOLD, GREEN),
        (GOLD, GREEN, RED, WHITE),
        (TEAL, WHITE, GREEN, RED),
    ]
    for ri, row in enumerate(rows):
        for ci, col in enumerate(row):
            c.fill(x + 8 + ci * 76, y + ri * 34, 70, 30, col)
            c.border(x + 8 + ci * 76, y + ri * 34, 70, 30, INK, 2)
    # Funnel rising from the deck, right of the containers.
    c.fill(x + 386, y + 62, 30, 42, RED)
    c.fill(x + 386, y + 62, 30, 10, INK)
    # Hull.
    c.triangle([(x, y + 104), (x + 400, y + 104), (x + 372, y + 150), (x + 28, y + 150)], INK)
    c.fill(x + 8, y + 104, 384, 10, RED)
    # Port holes.
    for i in range(5):
        c.circle(x + 60 + i * 64, y + 128, 7, GOLD)


def draw_dock_worker(c, x, y, shirt):
    c.circle(x, y, 5, (210, 170, 120))
    c.fill(x - 4, y + 6, 8, 16, shirt)
    c.line(x - 3, y + 22, x - 6, y + 38, INK, 3)
    c.line(x + 3, y + 22, x + 6, y + 38, INK, 3)
    c.line(x - 4, y + 10, x - 12, y + 18, shirt, 3)


def draw_lead(c):
    c.fill(24, 150, 976, 392, SKY)
    c.fill(24, 470, 976, 72, SEA)
    c.text_centered(168, "TARIFFS UP TO 25% ON 14 PARTNERS", 4, WHITE)
    c.text_centered(206, "TRUMP PLAN HITS INDIA AND CHINA FIRST", 3, GOLD)
    draw_ship(c, 60, 268)
    draw_dock_worker(c, 520, 462, RED)
    draw_dock_worker(c, 556, 462, GOLD)
    draw_dock_worker(c, 592, 462, TEAL)
    # Big 25% badge.
    c.circle(858, 372, 88, RED)
    c.ring(858, 372, 88, GOLD, 6)
    c.text(858 - 72, 351, "25%", 6, WHITE)
    c.text_centered(470, "NEW DUTIES", 3, WHITE, 770, 946)
    # Caption bar.
    c.fill(24, 508, 976, 34, PAPER)
    c.text_centered(516, "INDIA FACES 25% - CHINA 20% MORE - 14 PARTNERS IN ALL", 2, INK)


def draw_huawei(c):
    c.fill(24, 556, 476, 244, PAPER)
    c.border(24, 556, 476, 244, INK, 3)
    c.text_centered(572, "HUAWEI GUILTY", 4, RED, 24, 500)
    # Chip with pins.
    cx, cy = 110, 700
    for i in range(5):
        c.fill(cx - 52 + i * 24, cy - 66, 6, 12, INK)
        c.fill(cx - 52 + i * 24, cy + 54, 6, 12, INK)
        c.fill(cx - 66, cy - 52 + i * 24, 12, 6, INK)
        c.fill(cx + 54, cy - 52 + i * 24, 12, 6, INK)
    c.fill(cx - 54, cy - 54, 108, 108, INK)
    c.fill(cx - 44, cy - 44, 88, 88, TEAL)
    c.text(cx - 36, cy - 10, "CHIP", 3, WHITE)
    c.text(206, 640, "TRADE SECRETS", 3, INK)
    c.text(206, 672, "US JURY CONVICTS", 3, INK)
    c.text(206, 704, "BANK FRAUD TOO", 3, INK)
    c.text_centered(748, "VERDICT: 24 NOVEMBER", 2, RED, 200, 500)


def draw_breach(c):
    c.fill(524, 556, 476, 244, INK)
    c.border(524, 556, 476, 244, RED, 3)
    c.text_centered(572, "CIA AND ODNI", 4, WHITE, 524, 1000)
    c.text_centered(606, "BREACHED", 4, GOLD, 524, 1000)
    # Shield with a crack.
    sx, sy = 612, 700
    c.fill(sx - 42, sy - 42, 84, 70, RED)
    c.triangle([(sx - 42, sy + 28), (sx + 42, sy + 28), (sx, sy + 66)], RED)
    c.line(sx - 8, sy - 42, sx + 6, sy - 10, WHITE, 4)
    c.line(sx + 6, sy - 10, sx - 10, sy + 12, WHITE, 4)
    c.line(sx - 10, sy + 12, sx + 4, sy + 40, WHITE, 4)
    c.text_centered(648, "CYBER ATTACK", 3, WHITE, 690, 1000)
    c.text_centered(680, "US SPY AGENCIES", 3, WHITE, 690, 1000)
    c.text_centered(714, "UNCLASSIFIED DATA", 2, LIGHTBLUE, 690, 1000)
    c.text_centered(742, "TAKEN - NYT REPORT", 2, LIGHTBLUE, 690, 1000)


def draw_sport(c):
    c.fill(24, 816, 976, 140, GREEN)
    c.border(24, 816, 976, 140, INK, 3)
    # Batsman silhouette.
    c.circle(120, 852, 12, WHITE)
    c.line(120, 864, 118, 906, WHITE, 6)
    c.line(118, 906, 104, 940, WHITE, 5)
    c.line(118, 906, 134, 940, WHITE, 5)
    c.line(120, 876, 146, 892, WHITE, 5)
    c.line(146, 892, 168, 918, GOLD, 7)
    c.circle(196, 928, 7, RED)
    c.text(220, 836, "28-BALL CENTURY", 4, WHITE)
    c.text(220, 872, "22 SIXES - AGE 15", 3, GOLD)
    c.text(220, 904, "SOORYAVANSHI STARS", 3, WHITE)
    # Chess board.
    bx, by = 672, 832
    for r in range(8):
        for col in range(8):
            colr = WHITE if (r + col) % 2 == 0 else INK
            c.fill(bx + col * 14, by + r * 14, 14, 14, colr)
    c.border(bx, by, 112, 112, INK, 2)
    c.circle(bx + 21, by + 21, 5, RED)
    c.circle(bx + 91, by + 91, 5, GOLD)
    c.text(806, 836, "WORLD CHESS", 2, WHITE)
    c.text(806, 864, "BEGINS", 2, WHITE)
    c.text(806, 892, "GUKESH V", 2, GOLD)
    c.text(806, 920, "SINDAROV", 2, GOLD)


def draw_footer(c):
    c.fill(24, 968, 976, 40, INK)
    c.text_centered(978, "ALSO: CHINA PROBE - HUANG STAYS - PAKISTAN ASTRONAUT - SENEGAL WIN", 2, WHITE)


def draw():
    c = Canvas(W, H, CREAM)
    c.border(8, 8, W - 16, H - 16, INK, 4)
    draw_masthead(c)
    draw_lead(c)
    draw_huawei(c)
    draw_breach(c)
    draw_sport(c)
    draw_footer(c)
    return c


def chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def write_png(canvas, path):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        start = y * canvas.w * 3
        raw.extend(canvas.px[start:start + canvas.w * 3])
    png = bytearray(b"\x89PNG\r\n\x1a\n")
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(draw(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
