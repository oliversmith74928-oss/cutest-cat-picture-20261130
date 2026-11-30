"""Cutest Cat Picture Showdown -- one AI-generated picture of a cat.

A tiny wide-eyed cream kitten peeking out of a warm teacup, drawn
entirely with Pillow at run time. One clear idea, warm colours, soft
light, big eyes, simple readable composition at 1024x1024.

Deterministic: fixed coordinates, no clock, no randomness, no
network. Two runs produce byte-identical PNG bytes. Writes
$MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import os

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
S = 2  # supersample factor: draw at 2048, downscale for smooth edges

# Palette (warm, soft, cosy)
CREAM_TOP = (255, 244, 226)
CREAM_BOT = (255, 222, 172)
GLOW = (255, 238, 205)
FLOOR = (250, 205, 150)
CUP = (244, 158, 141)       # soft coral pink cup
CUP_LIGHT = (250, 183, 168)
CUP_DARK = (226, 128, 112)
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


def box(x0, y0, x1, y1):
    """Scale a 1024-space box to the supersampled canvas."""
    return (x0 * S, y0 * S, x1 * S, y1 * S)


def pt(x, y):
    return (x * S, y * S)


def vertical_gradient(size, top, bottom):
    img = Image.new("RGB", size)
    px = img.load()
    h = size[1]
    for y in range(h):
        t = y / max(h - 1, 1)
        px[0, y] = 0  # touch the loader; per-pixel loop below fills rows
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(size[0]):
            px[x, y] = col
    return img


def soft_ellipse_layer(size, bbox, color, blur):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(*bbox), fill=color + (255,))
    return layer.filter(ImageFilter.GaussianBlur(blur * S))


def draw_background(canvas):
    d = ImageDraw.Draw(canvas, "RGBA")
    # warm floor band at the bottom
    d.rectangle(box(0, 830, W, H), fill=FLOOR + (255,))
    d.ellipse(box(-60, 800, W + 60, 900), fill=(255, 232, 196, 255))
    # soft glow behind the kitten
    glow = soft_ellipse_layer(canvas.size, (140, 110, 884, 854), GLOW, 90)
    canvas.alpha_composite(glow)
    # faint polka dots, low alpha, for a gentle wallpaper feel
    dots = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    for cx, cy in [(150, 180), (880, 150), (120, 420), (905, 430),
                   (210, 640), (830, 660), (512, 120), (90, 760),
                   (940, 760), (300, 90), (720, 95)]:
        dd.ellipse(box(cx - 14, cy - 14, cx + 14, cy + 14),
                   fill=(255, 255, 255, 46))
    canvas.alpha_composite(dots.filter(ImageFilter.GaussianBlur(6 * S)))


def draw_saucer(d):
    # soft shadow under the saucer
    d.ellipse(box(272, 872, 752, 932), fill=(214, 158, 104, 255))
    # saucer: dusty-rose rim, cream inner
    d.ellipse(box(252, 830, 772, 916), fill=(238, 178, 168, 255))
    d.ellipse(box(272, 838, 752, 906), fill=(255, 246, 232, 255))
    d.ellipse(box(300, 846, 724, 898), fill=(250, 228, 205, 255))


def draw_cup(d):
    # handle first (body drawn over its inner edge)
    d.ellipse(box(688, 600, 812, 736), outline=CUP + (255,), width=30 * S)
    # body: rounded rectangle, coral pink
    d.rounded_rectangle(box(300, 560, 724, 856), radius=70 * S,
                        fill=CUP + (255,))
    # cream band around the cup
    d.rectangle(box(300, 690, 724, 748), fill=(255, 246, 232, 255))
    # small heart on the band
    hx, hy = 512, 719
    d.ellipse(box(hx - 26, hy - 20, hx - 2, hy + 6), fill=HEART + (255,))
    d.ellipse(box(hx + 2, hy - 20, hx + 26, hy + 6), fill=HEART + (255,))
    d.polygon([pt(hx - 26, hy - 2), pt(hx + 26, hy - 2), pt(hx, hy + 28)],
              fill=HEART + (255,))
    # rim highlight and tea surface
    d.ellipse(box(300, 540, 724, 606), fill=CUP_LIGHT + (255,))
    d.ellipse(box(322, 548, 702, 598), fill=TEA + (255,))
    d.ellipse(box(340, 554, 684, 590), fill=TEA_LIGHT + (255,))


def draw_kitten(d):
    # --- ears (behind the head) ---
    # left ear
    d.polygon([pt(392, 420), pt(352, 268), pt(498, 348)],
              fill=FUR + (255,))
    d.polygon([pt(404, 392), pt(382, 302), pt(470, 352)],
              fill=EAR_PINK + (255,))
    # right ear
    d.polygon([pt(632, 420), pt(672, 268), pt(526, 348)],
              fill=FUR + (255,))
    d.polygon([pt(620, 392), pt(642, 302), pt(554, 352)],
              fill=EAR_PINK + (255,))
    # --- head ---
    d.ellipse(box(362, 330, 662, 640), fill=FUR + (255,))
    # --- big eyes ---
    for cx in (442, 582):
        d.ellipse(box(cx - 42, 448 - 46, cx + 42, 448 + 46),
                  fill=EYE + (255,))
        d.ellipse(box(cx - 16, 448 - 30, cx + 12, 448 - 2),
                  fill=(255, 255, 255, 255))
        d.ellipse(box(cx + 16, 448 + 14, cx + 28, 448 + 26),
                  fill=(255, 255, 255, 255))
    # --- nose and mouth ---
    d.polygon([pt(496, 556), pt(528, 556), pt(512, 574)],
              fill=NOSE + (255,))
    d.arc(box(484, 566, 512, 596), start=10, end=170,
          fill=(150, 100, 80, 255), width=4 * S)
    d.arc(box(512, 566, 540, 596), start=10, end=170,
          fill=(150, 100, 80, 255), width=4 * S)
    # --- blush cheeks ---
    d.ellipse(box(372, 540, 420, 570), fill=BLUSH + (255,))
    d.ellipse(box(604, 540, 652, 570), fill=BLUSH + (255,))
    # --- whiskers ---
    for y0, y1 in [(540, 528), (556, 556), (572, 584)]:
        d.line([pt(392, y0), pt(312, y1)], fill=(120, 90, 70, 255),
               width=3 * S)
        d.line([pt(632, y0), pt(712, y1)], fill=(120, 90, 70, 255),
               width=3 * S)
    # --- little paws gripping the cup rim ---
    for cx in (408, 616):
        d.rounded_rectangle(box(cx - 34, 566, cx + 34, 640), radius=30 * S,
                            fill=FUR + (255,))
        d.line([pt(cx - 12, 600), pt(cx - 12, 632)],
               fill=FUR_SHADE + (255,), width=3 * S)
        d.line([pt(cx + 12, 600), pt(cx + 12, 632)],
               fill=FUR_SHADE + (255,), width=3 * S)
    # --- red bow on the right ear ---
    bx, by = 640, 316
    d.polygon([pt(bx, by), pt(bx - 52, by - 26), pt(bx - 52, by + 26)],
              fill=BOW + (255,))
    d.polygon([pt(bx, by), pt(bx + 52, by - 26), pt(bx + 52, by + 26)],
              fill=BOW + (255,))
    d.ellipse(box(bx - 14, by - 14, bx + 14, by + 14),
              fill=(206, 62, 62, 255))


def draw_steam(canvas):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x0 in (372, 652):
        pts = []
        for i in range(41):
            t = i / 40.0
            x = x0 + 26 * ((t * 3.0) % 2.0 - 1.0) * (1 if i % 2 == 0 else -1)
            # gentle S-curve rising from the tea
            import math
            x = x0 + 22 * math.sin(t * 6.28318 * 1.5)
            y = 540 - t * 150
            pts.append(pt(x, y))
        d.line(pts, fill=(255, 255, 255, 150), width=8 * S, joint="curve")
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(4 * S)))


def draw_yarn(d):
    # one small ball of yarn at the foot of the cup, with a loose thread
    d.ellipse(box(742, 812, 830, 900), fill=YARN + (255,))
    d.arc(box(748, 818, 824, 894), start=200, end=340,
          fill=(206, 110, 96, 255), width=5 * S)
    d.arc(box(748, 818, 824, 894), start=20, end=160,
          fill=(206, 110, 96, 255), width=5 * S)
    d.arc(box(758, 830, 814, 882), start=250, end=20,
          fill=(255, 205, 195, 255), width=5 * S)
    d.line([pt(742, 868), pt(700, 900), pt(660, 884)],
           fill=(206, 110, 96, 255), width=5 * S, joint="curve")


def build_image():
    base = vertical_gradient((W * S, H * S), CREAM_TOP, CREAM_BOT)
    canvas = base.convert("RGBA")
    draw_background(canvas)
    d = ImageDraw.Draw(canvas, "RGBA")
    draw_saucer(d)
    draw_cup(d)
    draw_steam(canvas)
    draw_kitten(d)
    draw_yarn(d)
    return canvas.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = build_image()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    size = os.path.getsize(path)
    print(f"wrote {path} ({img.size[0]}x{img.size[1]}, {size} bytes)")


if __name__ == "__main__":
    main()
