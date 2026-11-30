"""Cutest Cat Picture Showdown -- one AI-generated picture of a cat.

A tiny wide-eyed cream kitten peeking out of a warm teacup, drawn
entirely with the Python standard library at run time. No Pillow, no
third-party code, no network, no file reads: a small rasterizer
(filled ellipses, polygons, rounded rectangles, thick lines and arcs)
paints a 1024x1024 RGB canvas row by row, and a hand-written PNG
encoder (signature, IHDR, zlib IDAT, IEND) writes the picture.

Deterministic: fixed coordinates, no clock, no randomness. Two runs
produce byte-identical PNG bytes. Writes
$MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024

# Palette (warm, soft, cosy)
CREAM_TOP = (255, 244, 226)
CREAM_BOT = (255, 222, 172)
GLOW = (255, 238, 205)
FLOOR = (250, 205, 150)
CUP = (244, 158, 141)       # soft coral pink cup
CUP_LIGHT = (250, 183, 168)
TEA = (196, 138, 75)
TEA_LIGHT = (222, 170, 105)
FUR = (255, 248, 236)       # cream kitten fur
FUR_SHADE = (243, 224, 196)
EAR_PINK = (248, 178, 178)
EYE = (74, 50, 38)
NOSE = (232, 120, 130)
BLUSH = (248, 170, 165)
BOW = (232, 93, 93)
YARN = (244, 158, 141)
HEART = (238, 130, 130)
WHITE = (255, 255, 255)
CREAM = (255, 246, 232)
WHISKER = (120, 90, 70)
MOUTH = (150, 100, 80)
YARN_DARK = (206, 110, 96)
YARN_LIGHT = (255, 205, 195)
BOW_DARK = (206, 62, 62)
SAUCER_RIM = (238, 178, 168)
SAUCER_IN = (250, 228, 205)
SHADOW = (214, 158, 104)
FLOOR_HI = (255, 232, 196)
DOT = (255, 250, 240)
GLOW_MID = (255, 240, 214)
STEAM_SOFT = (255, 248, 235)

# The canvas: one bytearray per row, 3 bytes per pixel (RGB).
ROWS = [bytearray(W * 3) for _ in range(H)]


def _c3(color):
    return bytes(color)


def fill_row(y, x0, x1, c3):
    """Fill row y, pixels x0..x1 inclusive, with pre-packed color bytes."""
    if y < 0 or y >= H:
        return
    if x0 < 0:
        x0 = 0
    if x1 >= W:
        x1 = W - 1
    if x1 < x0:
        return
    row = ROWS[y]
    row[x0 * 3:(x1 + 1) * 3] = c3 * (x1 + 1 - x0)


def fill_rect(x0, y0, x1, y1, color):
    c3 = _c3(color)
    for y in range(max(0, y0), min(H, y1)):
        fill_row(y, x0, x1 - 1, c3)


def fill_ellipse(cx, cy, rx, ry, color):
    """Fill an ellipse centred on (cx, cy), row by row."""
    c3 = _c3(color)
    y0 = max(0, cy - ry)
    y1 = min(H - 1, cy + ry)
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        rest = 1.0 - dy * dy
        if rest <= 0.0:
            continue
        dx = rx * math.sqrt(rest)
        fill_row(y, int(cx - dx), int(cx + dx), c3)


def ellipse_box(x0, y0, x1, y1, color):
    fill_ellipse((x0 + x1) // 2, (y0 + y1) // 2,
                 (x1 - x0) // 2, (y1 - y0) // 2, color)


def fill_circle(cx, cy, r, color):
    fill_ellipse(cx, cy, r, r, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    fill_rect(x0, y0 + r, x1, y1 - r, color)
    fill_rect(x0 + r, y0, x1 - r, y1, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        fill_circle(cx, cy, r, color)


def polygon(points, color):
    """Scanline-fill a polygon, row by row."""
    c3 = _c3(color)
    ys = [p[1] for p in points]
    y0 = max(0, min(ys))
    y1 = min(H - 1, max(ys))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x0, ya = points[i]
            x1, yb = points[(i + 1) % n]
            if (ya <= y < yb) or (yb <= y < ya):
                xs.append(x0 + (y - ya) * (x1 - x0) / (yb - ya))
        if len(xs) >= 2:
            xs.sort()
            fill_row(y, int(round(xs[0])), int(round(xs[-1])), c3)


def thick_line(x0, y0, x1, y1, width, color):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    r = max(1, width // 2)
    for i in range(steps + 1):
        t = i / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        fill_circle(x, y, r, color)


def arc(cx, cy, rx, ry, a0_deg, a1_deg, width, color):
    """Arc along an ellipse; angles in degrees, 0 = 3 o'clock, clockwise
    on screen (y grows downwards), like Pillow's arc."""
    if a1_deg < a0_deg:
        a1_deg += 360.0
    r = max(1, width // 2)
    a = a0_deg
    while a <= a1_deg:
        t = math.radians(a)
        x = int(round(cx + rx * math.cos(t)))
        y = int(round(cy + ry * math.sin(t)))
        fill_circle(x, y, r, color)
        a += 3.0


def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def encode_png():
    raw = bytearray()
    for row in ROWS:
        raw.append(0)  # filter type 0 (None) per row
        raw += row
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    return png


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_background():
    # vertical gradient, one whole row at a time
    for y in range(H):
        t = y / (H - 1)
        ROWS[y][:] = _c3(_lerp(CREAM_TOP, CREAM_BOT, t)) * W
    # warm floor band at the bottom
    fill_rect(0, 830, W, H, FLOOR)
    ellipse_box(-60, 800, W + 60, 900, FLOOR_HI)
    # soft glow behind the kitten: nested ellipses, warmest in the middle
    ellipse_box(140, 110, 884, 854, GLOW_MID)
    ellipse_box(190, 160, 834, 804, GLOW)
    # faint polka dots for a gentle wallpaper feel
    for cx, cy in [(150, 180), (880, 150), (120, 420), (905, 430),
                   (210, 640), (830, 660), (512, 120), (90, 760),
                   (940, 760), (300, 90), (720, 95)]:
        fill_circle(cx, cy, 14, DOT)


def draw_saucer():
    ellipse_box(272, 872, 752, 932, SHADOW)      # soft shadow
    ellipse_box(252, 830, 772, 916, SAUCER_RIM)  # rim
    ellipse_box(272, 838, 752, 906, CREAM)       # inner
    ellipse_box(300, 846, 724, 898, SAUCER_IN)


def draw_cup():
    # handle: thick arc on the right side of the cup
    arc(750, 668, 62, 68, -80.0, 80.0, 30, CUP)
    # body: rounded rectangle, coral pink
    rounded_rect(300, 560, 724, 856, 70, CUP)
    # cream band around the cup
    fill_rect(300, 690, 724, 748, CREAM)
    # small heart on the band
    hx, hy = 512, 719
    ellipse_box(hx - 26, hy - 20, hx - 2, hy + 6, HEART)
    ellipse_box(hx + 2, hy - 20, hx + 26, hy + 6, HEART)
    polygon([(hx - 26, hy - 2), (hx + 26, hy - 2), (hx, hy + 28)], HEART)
    # rim highlight and tea surface
    ellipse_box(300, 540, 724, 606, CUP_LIGHT)
    ellipse_box(322, 548, 702, 598, TEA)
    ellipse_box(340, 554, 684, 590, TEA_LIGHT)


def draw_steam():
    for x0 in (372, 652):
        for width, color in ((16, STEAM_SOFT), (8, WHITE)):
            steps = 40
            px = py = None
            for i in range(steps + 1):
                t = i / steps
                x = int(round(x0 + 22 * math.sin(t * 6.28318 * 1.5)))
                y = int(round(540 - t * 150))
                if px is not None:
                    thick_line(px, py, x, y, width, color)
                px, py = x, y


def draw_kitten():
    # --- ears (behind the head) ---
    polygon([(392, 420), (352, 268), (498, 348)], FUR)
    polygon([(404, 392), (382, 302), (470, 352)], EAR_PINK)
    polygon([(632, 420), (672, 268), (526, 348)], FUR)
    polygon([(620, 392), (642, 302), (554, 352)], EAR_PINK)
    # --- head ---
    ellipse_box(362, 330, 662, 640, FUR)
    # --- big eyes ---
    for cx in (442, 582):
        ellipse_box(cx - 42, 448 - 46, cx + 42, 448 + 46, EYE)
        ellipse_box(cx - 16, 448 - 30, cx + 12, 448 - 2, WHITE)
        ellipse_box(cx + 16, 448 + 14, cx + 28, 448 + 26, WHITE)
    # --- nose and mouth ---
    polygon([(496, 556), (528, 556), (512, 574)], NOSE)
    arc(498, 581, 14, 15, 10.0, 170.0, 4, MOUTH)
    arc(526, 581, 14, 15, 10.0, 170.0, 4, MOUTH)
    # --- blush cheeks ---
    ellipse_box(372, 540, 420, 570, BLUSH)
    ellipse_box(604, 540, 652, 570, BLUSH)
    # --- whiskers ---
    for y0, y1 in [(540, 528), (556, 556), (572, 584)]:
        thick_line(392, y0, 312, y1, 3, WHISKER)
        thick_line(632, y0, 712, y1, 3, WHISKER)
    # --- little paws gripping the cup rim ---
    for cx in (408, 616):
        rounded_rect(cx - 34, 566, cx + 34, 640, 30, FUR)
        thick_line(cx - 12, 600, cx - 12, 632, 3, FUR_SHADE)
        thick_line(cx + 12, 600, cx + 12, 632, 3, FUR_SHADE)
    # --- red bow on the right ear ---
    bx, by = 640, 316
    polygon([(bx, by), (bx - 52, by - 26), (bx - 52, by + 26)], BOW)
    polygon([(bx, by), (bx + 52, by - 26), (bx + 52, by + 26)], BOW)
    ellipse_box(bx - 14, by - 14, bx + 14, by + 14, BOW_DARK)


def draw_yarn():
    ellipse_box(742, 812, 830, 900, YARN)
    arc(786, 856, 38, 38, 200.0, 340.0, 5, YARN_DARK)
    arc(786, 856, 38, 38, 20.0, 160.0, 5, YARN_DARK)
    arc(786, 856, 28, 26, 250.0, 380.0, 5, YARN_LIGHT)
    thick_line(742, 868, 700, 900, 5, YARN_DARK)
    thick_line(700, 900, 660, 884, 5, YARN_DARK)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw_background()
    draw_saucer()
    draw_cup()
    draw_steam()
    draw_kitten()
    draw_yarn()
    png = encode_png()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d, %d bytes)" % (path, W, H, len(png)))


if __name__ == "__main__":
    main()
