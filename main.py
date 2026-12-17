#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame gag, drawn procedurally with the Python standard library only:
an orange tabby sits squarely ON a keyboard, caught mid-crime. One paw is
still planted on the keys, the other is raised palm-out in denial, its tail
is pressing the spacebar, and the monitor behind it glows with the gibberish
it just typed. Huge pleading eyes, flattened guilty ears, a popped keycap.

Rendered at 2x and box-downsampled for antialiasing; deterministic output.
Writes /output/entry.png (falls back to ./entry.png when /output is absent).
"""

import math
import os
import struct
import zlib

W = 1024          # final size (gate: at most 1024x1024)
SS = 2            # supersampling factor
S = W * SS        # canvas size

# ---------------------------------------------------------------- palette
INK = (43, 30, 38)          # warm near-black outline
BG_TOP = (16, 34, 52)
BG_BOT = (10, 20, 34)
BEZEL = (24, 28, 38)
SCREEN_TOP = (196, 240, 244)
SCREEN_BOT = (120, 205, 224)
GLYPH = (18, 74, 96)
GLYPH_HI = (232, 96, 84)
DESK = (74, 48, 44)
DESK_D = (56, 36, 34)
KB_BODY = (38, 42, 58)
KEY = (226, 230, 238)
KEY_D = (178, 186, 202)
KEY_HOT = (255, 196, 92)
FUR = (244, 150, 62)        # orange tabby
FUR_D = (214, 112, 40)
FUR_DD = (176, 84, 30)
CREAM = (255, 238, 214)
PINK = (244, 138, 150)
PINK_D = (222, 104, 122)
EYE = (64, 160, 110)
WHITE = (255, 255, 255)
SWEAT = (140, 216, 240)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, size):
        self.n = size
        self.px = bytearray(size * size * 3)

    def set_row(self, y, color):
        n = self.n
        row = bytes(color) * n
        self.px[y * n * 3:(y + 1) * n * 3] = row

    def span(self, y, x0, x1, color):
        if y < 0 or y >= self.n:
            return
        x0 = max(0, x0)
        x1 = min(self.n - 1, x1)
        if x1 < x0:
            return
        i = (y * self.n + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def blend_span(self, y, x0, x1, color, a):
        if y < 0 or y >= self.n:
            return
        x0 = max(0, x0)
        x1 = min(self.n - 1, x1)
        r, g, b = color
        ia = 1.0 - a
        base = y * self.n * 3
        for x in range(x0, x1 + 1):
            i = base + x * 3
            self.px[i] = int(self.px[i] * ia + r * a)
            self.px[i + 1] = int(self.px[i + 1] * ia + g * a)
            self.px[i + 2] = int(self.px[i + 2] * ia + b * a)


CV = Canvas(S)


def X(v):
    return v * SS


# ---------------------------------------------------------------- shapes
def ellipse(cx, cy, rx, ry, color, outline=None, ow=5):
    cx, cy, rx, ry = X(cx), X(cy), X(rx), X(ry)
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        CV.span(y, int(cx - dx), int(cx + dx), color)
    if outline:
        arc(cx / SS, cy / SS, rx / SS, ry / SS, 0, 360, ow, outline)


def arc(cx, cy, rx, ry, a0, a1, width, color):
    """Elliptical arc stroke, angles in degrees (0 = +x, clockwise, y down)."""
    steps = max(16, int(abs(a1 - a0) * (rx + ry) / 850))
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, width, color)


def capsule(p, q, width, color):
    """Thick round-capped segment: stamped filled circles along the segment
    (row-span fills, far faster than per-pixel distance tests)."""
    dist = math.hypot(q[0] - p[0], q[1] - p[1])
    step = max(2.0, width * 0.32)
    n = max(1, int(dist / step))
    r = width / 2
    for i in range(n + 1):
        t = i / n
        ellipse(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
                r, r, color)


def polyline(pts, width, color):
    for a, b in zip(pts, pts[1:]):
        capsule(a, b, width, color)


def polygon(pts, color, outline=None, ow=5):
    sp = [(X(x), X(y)) for x, y in pts]
    ys = [p[1] for p in sp]
    y0, y1 = int(min(ys)), int(max(ys))
    m = len(sp)
    for y in range(max(0, y0), min(S - 1, y1) + 1):
        xs = []
        for i in range(m):
            x1, y1e = sp[i]
            x2, y2e = sp[(i + 1) % m]
            if (y1e <= y < y2e) or (y2e <= y < y1e):
                xs.append(x1 + (y - y1e) * (x2 - x1) / (y2e - y1e))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            CV.span(y, int(xs[i]), int(xs[i + 1]), color)
    if outline:
        polyline(pts + [pts[0]], ow, outline)


def rrect(x0, y0, x1, y1, r, color, outline=None, ow=5):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                       (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(9):
            a = math.radians(a0 + i * 11.25)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    polygon(pts, color, outline, ow)


def bezier(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] +
                    3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] +
                    3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return pts


def curve(p0, p1, p2, p3, width, color):
    polyline(bezier(p0, p1, p2, p3), width, color)


def star(cx, cy, r, color, width=7):
    for ang in (200, 245, 290, 335, 20):
        a = math.radians(ang)
        capsule((cx + r * 0.45 * math.cos(a), cy + r * 0.45 * math.sin(a)),
                (cx + r * math.cos(a), cy + r * math.sin(a)), width, color)


# ---------------------------------------------------------------- scene
def background():
    for y in range(S):
        t = y / S
        CV.set_row(y, tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t)
                            for i in range(3)))
    # screen glow halo: many concentric solid ellipses, largest first,
    # colour steps small enough that no rings show
    for i in range(40, 0, -1):
        f = i / 40
        col = tuple(int(BG_TOP[c] + ((64, 138, 162)[c] - BG_TOP[c]) *
                        (1 - f) ** 2.4) for c in range(3))
        ellipse(512, 300, 430 + i * 9, 300 + i * 7, col)


def monitor():
    # stand
    polygon([(452, 560), (572, 560), (596, 640), (428, 640)], BEZEL, INK, 5)
    ellipse(512, 648, 130, 20, BEZEL, INK, 5)
    # bezel + screen
    rrect(58, 44, 966, 572, 34, BEZEL, INK, 6)
    # screen gradient (clipped by rounded rect drawn row-wise)
    x0, y0, x1, y1, r = X(92), X(78), X(932), X(528), X(20)
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0)
        col = tuple(int(SCREEN_TOP[i] + (SCREEN_BOT[i] - SCREEN_TOP[i]) * t)
                    for i in range(3))
        inset = 0
        if y < y0 + r:
            d = (y0 + r - y) / r
            inset = int(r * (1 - math.sqrt(max(0, 1 - d * d))))
        elif y > y1 - r:
            d = (y - (y1 - r)) / r
            inset = int(r * (1 - math.sqrt(max(0, 1 - d * d))))
        CV.span(y, x0 + inset, x1 - inset, col)
    gibberish()
    # power dot
    ellipse(512, 550, 7, 7, (120, 230, 170))


def gibberish():
    """Rows of abstract typed glyphs: strokes, blocks, symbols. No words."""
    seed = 1234567

    def rnd(n):
        nonlocal seed
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        return seed % n

    rows = [(128, 150, 880), (128, 205, 905), (128, 260, 860),
            (128, 315, 900), (128, 370, 700), (128, 425, 895),
            (128, 480, 560)]
    for ri, (x, y, xend) in enumerate(rows):
        while x < xend:
            w = 16 + rnd(30)
            kind = rnd(5)
            col = GLYPH_HI if rnd(14) == 0 else GLYPH
            if kind == 0:      # solid block glyph
                rrect(x, y - 13, x + w * 0.62, y + 13, 5, col)
            elif kind == 1:    # two stacked strokes
                capsule((x, y - 9), (x + w * 0.7, y - 9), 8, col)
                capsule((x, y + 9), (x + w * 0.5, y + 9), 8, col)
            elif kind == 2:    # ring / loop glyph
                arc(x + 11, y, 11, 13, 0, 360, 7, col)
            elif kind == 3:    # zigzag
                polyline([(x, y + 10), (x + 9, y - 11), (x + 18, y + 10),
                          (x + 27, y - 11)], 7, col)
            else:              # slash pair
                capsule((x + 3, y + 12), (x + 13, y - 12), 7, col)
                capsule((x + 16, y + 12), (x + 26, y - 12), 7, col)
            x += w + 14 + rnd(16)
            if rnd(6) == 0:
                x += 34        # word gap
    # blinking cursor block after the last line
    rrect(600, 462, 628, 498, 4, GLYPH_HI)


def desk_and_keyboard():
    polygon([(0, 620), (1024, 620), (1024, 1024), (0, 1024)], DESK)
    capsule((0, 620), (1024, 620), 6, DESK_D)
    for i, y in enumerate((700, 800, 905)):
        capsule((0, y + i * 6), (1024, y - i * 4), 4, DESK_D)
    # keyboard body in perspective, wider than the cat so the keys read
    polygon([(104, 640), (920, 640), (1012, 1012), (12, 1012)],
             KB_BODY, INK, 7)
    # key rows: interpolate between back and front edges
    rows = 5
    for ri in range(rows):
        t0 = ri / rows
        t1 = (ri + 1) / rows
        # perspective easing: front rows taller
        e0, e1 = t0 ** 1.25, t1 ** 1.25
        y_top = 656 + e0 * 330
        y_bot = 656 + e1 * 330
        xl_top = 124 - e0 * 90
        xr_top = 900 + e0 * 90
        xl_bot = 124 - e1 * 90
        xr_bot = 900 + e1 * 90
        cols = 14
        for ci in range(cols):
            f0, f1 = ci / cols, (ci + 1) / cols
            gap = 5 + e0 * 5
            pts = [(xl_top + f0 * (xr_top - xl_top) + gap, y_top + 4),
                   (xl_top + f1 * (xr_top - xl_top) - gap, y_top + 4),
                   (xl_bot + f1 * (xr_bot - xl_bot) - gap, y_bot - 6),
                   (xl_bot + f0 * (xr_bot - xl_bot) + gap, y_bot - 6)]
            hot = (ri == 4 and ci in (2, 3)) or (ri == 3 and ci == 2)
            col = KEY_HOT if hot else (KEY if (ri + ci) % 2 else KEY_D)
            polygon(pts, col, INK, 3)
    # spacebar strip along the very front, below the belly
    polygon([(340, 950), (684, 950), (702, 994), (322, 994)],
             KEY, INK, 4)
    # soft shadow where the cat sits on the keys
    ellipse(512, 922, 320, 34, (30, 33, 50))


def tail():
    # thick striped tail curling in FRONT of the right haunch, across the
    # front keys, tip pressing the spacebar: the extra gag.
    pts = bezier((798, 826), (952, 884), (884, 982), (676, 970), 44)
    polyline(pts, 64, INK)
    polyline(pts, 50, FUR)
    for i in range(8, 40, 9):
        polyline(pts[i:i + 2], 52, FUR_D)
    ellipse(664, 969, 42, 31, FUR, INK, 5)


def cat_body():
    # haunches spread over the keyboard, body lifted so front keys show
    ellipse(512, 748, 288, 216, FUR, INK, 7)
    # side haunch bulges
    ellipse(258, 818, 122, 110, FUR, INK, 7)
    ellipse(766, 818, 122, 110, FUR, INK, 7)
    # belly / chest cream
    ellipse(512, 778, 182, 176, CREAM)
    arc(512, 778, 182, 176, 25, 155, 5, FUR_D)
    # haunch stripes
    for sx, sy, ex, ey in ((192, 776, 264, 798), (196, 834, 272, 848),
                           (832, 776, 760, 798), (828, 834, 752, 848)):
        capsule((sx, sy), (ex, ey), 17, FUR_D)
    # hind feet poking out at the front corners, toe beans up
    for fx in (142, 882):
        ellipse(fx, 966, 80, 44, FUR, INK, 6)
        for dx in (-40, 0, 40):
            ellipse(fx + dx, 950, 16, 12, PINK)
        ellipse(fx, 981, 28, 16, PINK)


def planted_paw():
    # left front leg reaching down-forward, paw flattened on the hot keys
    curve((384, 692), (306, 800), (266, 872), (252, 912), 96, INK)
    curve((384, 692), (306, 800), (266, 872), (252, 912), 80, FUR)
    ellipse(248, 930, 86, 49, FUR, INK, 7)
    for dx in (-48, -16, 16, 48):
        capsule((248 + dx, 900), (248 + dx, 928), 6, FUR_DD)
    star(138, 888, 42, KEY_HOT, 9)
    star(368, 906, 34, KEY_HOT, 8)


def raised_paw():
    # right front leg raised beside the cheek, palm out: "wasn't me!"
    curve((648, 690), (790, 640), (856, 540), (862, 448), 96, INK)
    curve((648, 690), (790, 640), (856, 540), (862, 448), 80, FUR)
    capsule((800, 596), (852, 560), 18, FUR_D)
    # paw pad facing the viewer
    ellipse(866, 402, 74, 84, FUR, INK, 7)
    ellipse(866, 430, 38, 34, PINK, PINK_D, 4)
    for dx, dy in ((-48, 356), (-17, 338), (17, 338), (48, 356)):
        ellipse(866 + dx, dy, 19, 24, PINK, PINK_D, 4)


def cat_head():
    # ears, flattened outward in guilt
    polygon([(300, 330), (196, 128), (404, 196)], FUR, INK, 7)
    polygon([(724, 330), (828, 128), (620, 196)], FUR, INK, 7)
    polygon([(302, 292), (244, 176), (372, 216)], PINK)
    polygon([(722, 292), (780, 176), (652, 216)], PINK)
    # head
    ellipse(512, 448, 272, 242, FUR, INK, 8)
    # cheek fluff tufts
    for sgn in (-1, 1):
        polygon([(512 + sgn * 248, 500), (512 + sgn * 322, 548),
                 (512 + sgn * 238, 576)], FUR, INK, 6)
        polygon([(512 + sgn * 232, 576), (512 + sgn * 300, 632),
                 (512 + sgn * 206, 640)], FUR, INK, 6)
    # forehead stripes
    for dx, ln in ((-96, 62), (-34, 84), (34, 84), (96, 62)):
        capsule((512 + dx, 232), (512 + dx * 0.92, 232 + ln), 19, FUR_D)
    # cheek stripes
    for sgn in (-1, 1):
        capsule((512 + sgn * 238, 452), (512 + sgn * 176, 470), 16, FUR_D)
        capsule((512 + sgn * 244, 512), (512 + sgn * 184, 524), 16, FUR_D)
    # muzzle
    ellipse(512, 580, 158, 104, CREAM)
    # nose: small pink triangle, slightly scrunched
    polygon([(486, 548), (538, 548), (512, 578)], PINK, PINK_D, 4)
    capsule((512, 578), (512, 596), 6, INK)
    # denial mouth: flat wobbly line, pressed shut
    polyline([(452, 612), (482, 602), (512, 612), (542, 602), (572, 612)],
             9, INK)
    # whiskers, drooping
    for sgn in (-1, 1):
        for dy, droop in ((-16, 6), (8, 26), (32, 48)):
            curve((512 + sgn * 120, 566 + dy),
                  (512 + sgn * 220, 556 + dy + droop * 0.4),
                  (512 + sgn * 300, 566 + dy + droop),
                  (512 + sgn * 352, 580 + dy + droop), 6, WHITE)
    eyes()
    # pleading brows, inner ends raised high
    curve((330, 330), (392, 296), (448, 300), (478, 330), 15, FUR_DD)
    curve((694, 330), (632, 296), (576, 300), (546, 330), 15, FUR_DD)
    # (the pleading brows and sideways pupils carry the "caught" reaction)


def eyes():
    # enormous round eyes, pupils slid up-and-sideways toward the viewer:
    # caught, pleading, denying everything.
    for cx in (402, 622):
        ellipse(cx, 438, 86, 96, WHITE, INK, 7)
        ellipse(cx - 16, 414, 58, 68, EYE)
        ellipse(cx - 20, 408, 34, 44, INK)
        ellipse(cx - 36, 380, 17, 22, WHITE)
        ellipse(cx + 6, 446, 9, 12, WHITE)
        # upper lid line, heavy with guilt
        arc(cx, 438, 86, 96, 195, 345, 10, INK)


def popped_key():
    # one keycap popped clean off, tumbling away over the desk corner:
    # a tilted square cap with a stem underneath and a dashed motion arc
    for a0 in (150, 185, 220):
        arc(118, 706, 96, 74, a0, a0 + 22, 7, WHITE)
    cx, cy, h, ang = 118, 694, 47, math.radians(-18)
    corners = []
    for dx, dy in ((-h, -h), (h, -h), (h, h), (-h, h)):
        corners.append((cx + dx * math.cos(ang) - dy * math.sin(ang),
                        cy + dx * math.sin(ang) + dy * math.cos(ang)))
    # side wall + stem below the cap
    polygon([corners[3], corners[2],
             (corners[2][0], corners[2][1] + 20),
             (corners[3][0], corners[3][1] + 20)], KEY_D, INK, 5)
    polygon([(cx - 13, cy + 52), (cx + 13, cy + 44),
             (cx + 13, cy + 66), (cx - 13, cy + 74)], KEY_D, INK, 4)
    polygon(corners, KEY, INK, 6)
    # glyph stamped on the cap: a paw print, the culprit's signature
    ellipse(cx, cy + 12, 17, 13, GLYPH_HI)
    for dx, dy in ((-24, -12), (-8, -20), (9, -20), (24, -11)):
        ellipse(cx + dx, cy + dy, 8, 10, GLYPH_HI)


def render():
    background()
    monitor()
    desk_and_keyboard()
    cat_body()
    tail()
    planted_paw()
    cat_head()
    raised_paw()
    popped_key()
    return downsample()


def downsample():
    n, out = S, bytearray(W * W * 3)
    px = CV.px
    for y in range(W):
        r0 = (2 * y) * n * 3
        r1 = (2 * y + 1) * n * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    prev = bytes(stride)
    for y in range(W):
        row = rgb[y * stride:(y + 1) * stride]
        # Up filter: vertical gradients and flat shapes compress well
        raw.append(2)
        raw += bytes((a - b) & 0xFF for a, b in zip(row, prev))
        prev = row

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    rgb = render()
    out = "/output/entry.png"
    if not os.path.isdir("/output"):
        out = "entry.png"
    size = write_png(out, rgb)
    print(f"wrote {out}: {W}x{W}, {size} bytes")


if __name__ == "__main__":
    main()
