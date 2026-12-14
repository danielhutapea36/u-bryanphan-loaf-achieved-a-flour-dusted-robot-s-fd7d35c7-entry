#!/usr/bin/env python3
"""Draw the entry image for make.fun's "Loaf Achieved" bounty, 1024x1024.

Original procedural illustration, drawn with Pillow only: a tiny, earnest
kitchen robot, dusted in flour, proudly hoisting a hilariously lopsided
sourdough loaf in a warm kitchen. No photo, no copied art, no network.

The scene is composed at 2x supersampling (2048) and downscaled to 1024
with LANCZOS so every edge is smooth. Deterministic: same script, same
bytes (PNG written with fixed settings, no timestamps in the file).

Usage:
    python3 draw.py            # writes entry.png next to this script
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

SS = 2                      # supersampling factor
W = H = 1024                # final size
CW, CH = W * SS, H * SS     # working canvas size

# ---- palette (warm, film-like kitchen) ------------------------------------
WALL_TOP = (251, 242, 220)
WALL_BOT = (242, 221, 180)
GLOW = (255, 214, 130)
WOOD_TOP = (198, 142, 90)
WOOD_BOT = (146, 100, 58)
BOARD = (217, 168, 108)
BOARD_RIM = (176, 128, 74)
METAL = (242, 237, 224)     # robot body
METAL_SHADE = (222, 214, 196)
METAL_DARK = (203, 194, 176)
TEAL = (74, 140, 132)
APRON = (201, 111, 74)
APRON_DARK = (172, 88, 56)
SCREEN = (46, 58, 69)
AMBER = (255, 181, 46)
AMBER_GLOW = (255, 196, 92)
CRUST = (217, 154, 69)
CRUST_DARK = (168, 106, 40)
CRUST_LIGHT = (243, 217, 160)
FLOUR = (255, 255, 255)
BROWN_INK = (122, 74, 33)
CREAM_TEXT = (255, 243, 214)
BLUSH = (232, 130, 110)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def s(v):
    """Scale a 1024-space coordinate to the working canvas."""
    return v * SS


def box(x0, y0, x1, y1):
    return (s(x0), s(y0), s(x1), s(y1))


def pt(x, y):
    return (s(x), s(y))


def rrect(draw, x0, y0, x1, y1, radius, **kw):
    draw.rounded_rectangle(box(x0, y0, x1, y1), radius=s(radius), **kw)


def ell(draw, x0, y0, x1, y1, **kw):
    draw.ellipse(box(x0, y0, x1, y1), **kw)


def line(draw, points, width, **kw):
    draw.line([pt(x, y) for x, y in points], width=s(width), **kw)


def soft_disc(layer_draw, cx, cy, r, color):
    """A translucent white-ish disc (flour puff / glow) on an RGBA layer."""
    ell(layer_draw, cx - r, cy - r, cx + r, cy + r, fill=color)


def flour_puff(layer, cx, cy, scale=1.0, alpha=150):
    """Cluster of overlapping soft discs: one flour cloud."""
    d = ImageDraw.Draw(layer)
    blobs = [
        (0, 0, 46), (-38, 10, 32), (38, 12, 34),
        (-16, -26, 30), (20, -24, 28), (52, -8, 22), (-52, -6, 20),
    ]
    for dx, dy, r in blobs:
        soft_disc(d, cx + dx * scale, cy + dy * scale, r * scale,
                  (255, 255, 255, alpha))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    img = Image.new("RGB", (CW, CH), WALL_TOP)
    draw = ImageDraw.Draw(img)

    # ---- wall: vertical gradient + warm glow top-left ---------------------
    for y in range(CH):
        t = y / CH
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        draw.line([(0, y), (CW, y)], fill=col)
    glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r, a in ((420, 26), (330, 34), (240, 44), (150, 56)):
        soft_disc(gd, 180, 150, r, (255, 214, 130, a))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)

    # ---- counter (wood) ----------------------------------------------------
    for y in range(s(800), CH):
        t = (y - s(800)) / (CH - s(800))
        col = tuple(int(WOOD_TOP[i] + (WOOD_BOT[i] - WOOD_TOP[i]) * t)
                    for i in range(3))
        draw.line([(0, y), (CW, y)], fill=col)
    line(draw, [(0, 800), (1024, 800)], 6, fill=(232, 178, 120))
    for y in (872, 944):
        line(draw, [(0, y), (1024, y)], 3, fill=(128, 86, 48))

    # ---- cutting board + robot shadow --------------------------------------
    ell(draw, 252, 806, 772, 872, fill=BOARD)
    ell(draw, 252, 806, 772, 872, outline=BOARD_RIM, width=s(4))
    ell(draw, 400, 838, 624, 868, fill=(120, 80, 44))

    # ---- counter props: flour bag (left), rolling pin (right) -------------
    bag = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bag)
    rrect(bd, 150, 700, 258, 806, 18, fill=(238, 228, 205, 255))
    rrect(bd, 150, 700, 258, 806, 18, outline=(190, 170, 135, 255),
          width=s(4))
    rrect(bd, 168, 688, 240, 712, 10, fill=(226, 214, 186, 255))
    line(bd, [(168, 748), (240, 748)], 4, fill=(160, 110, 60))
    line(bd, [(168, 762), (228, 762)], 4, fill=(160, 110, 60))
    bag = bag.rotate(6, resample=Image.BICUBIC, center=pt(204, 750))
    img.paste(Image.alpha_composite(img.convert("RGBA"), bag).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)
    flour = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    flour_puff(flour, 204, 694, scale=0.55, alpha=170)
    img.paste(Image.alpha_composite(img.convert("RGBA"), flour).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)
    # rolling pin
    rrect(draw, 786, 782, 918, 806, 12, fill=(196, 144, 92))
    rrect(draw, 786, 782, 918, 806, 12, outline=(150, 104, 60), width=s(3))
    ell(draw, 776, 788, 792, 802, fill=(150, 104, 60))
    ell(draw, 912, 788, 928, 802, fill=(150, 104, 60))
    line(draw, [(800, 790), (904, 790)], 3, fill=(150, 104, 60))

    # ---- robot: feet, body, apron -----------------------------------------
    rrect(draw, 428, 796, 478, 830, 14, fill=METAL_DARK)
    rrect(draw, 546, 796, 596, 830, 14, fill=METAL_DARK)
    rrect(draw, 400, 590, 624, 824, 60, fill=METAL)
    rrect(draw, 400, 590, 624, 824, 60, outline=METAL_DARK, width=s(4))
    # belly panel
    rrect(draw, 436, 640, 588, 800, 34, fill=METAL_SHADE)
    # chest buttons
    ell(draw, 496, 656, 528, 688, fill=TEAL)
    ell(draw, 496, 700, 528, 732, fill=(201, 111, 74))
    # apron: straps + bib + skirt, terracotta
    line(draw, [(452, 600), (462, 668)], 12, fill=APRON)
    line(draw, [(572, 600), (562, 668)], 12, fill=APRON)
    rrect(draw, 432, 664, 592, 824, 26, fill=APRON)
    rrect(draw, 462, 748, 562, 800, 12, fill=APRON_DARK)
    ell(draw, 506, 690, 518, 702, fill=(255, 220, 180))

    # ---- robot: arms raised, mitten hands ----------------------------------
    # back arms (behind body edge) then hands on top of the loaf later
    line(draw, [(414, 648), (356, 412)], 34, fill=METAL)
    line(draw, [(610, 648), (672, 408)], 34, fill=METAL)
    ell(draw, 396, 630, 432, 666, fill=METAL_DARK)
    ell(draw, 592, 630, 628, 666, fill=METAL_DARK)

    # ---- robot: head, face --------------------------------------------------
    rrect(draw, 428, 400, 596, 606, 72, fill=METAL)
    rrect(draw, 428, 400, 596, 606, 72, outline=METAL_DARK, width=s(4))
    # face screen
    rrect(draw, 452, 438, 572, 566, 30, fill=SCREEN)
    # glowing amber eye (left, squinting with pride)
    glow_l = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_l)
    soft_disc(gd, 500, 500, 46, (255, 196, 92, 70))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow_l).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)
    ell(draw, 470, 482, 532, 520, fill=AMBER)
    ell(draw, 488, 490, 514, 516, fill=(60, 32, 8))       # pupil
    ell(draw, 494, 492, 504, 502, fill=(255, 255, 255))   # highlight
    draw.arc(box(468, 478, 534, 516), start=200, end=340, fill=(60, 32, 8),
             width=s(5))                                   # proud squint lid
    # right eye: happy closed wink
    draw.arc(box(540, 486, 566, 514), start=200, end=340, fill=(255, 240, 200),
             width=s(5))
    # smile
    draw.arc(box(488, 524, 540, 556), start=15, end=165, fill=(255, 240, 200),
             width=s(5))
    # blush + flour smudge on the face
    blush = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    soft_disc(bd, 462, 540, 14, (232, 130, 110, 110))
    soft_disc(bd, 566, 536, 12, (232, 130, 110, 90))
    soft_disc(bd, 566, 452, 22, (255, 255, 255, 150))
    soft_disc(bd, 448, 470, 12, (255, 255, 255, 130))
    img.paste(Image.alpha_composite(img.convert("RGBA"), blush).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)

    # ---- chef hat, tilted, flour-dusted -------------------------------------
    hat = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    rrect(hd, 452, 372, 572, 406, 12, fill=(250, 248, 242, 255))
    ell(hd, 440, 316, 520, 386, fill=(255, 255, 255, 255))
    ell(hd, 500, 308, 580, 382, fill=(255, 255, 255, 255))
    ell(hd, 470, 292, 554, 372, fill=(255, 255, 255, 255))
    for cx, cy, r in ((470, 326, 9), (540, 318, 8), (512, 302, 7),
                      (452, 358, 7), (560, 346, 6)):
        soft_disc(hd, cx, cy, r, (255, 255, 255, 200))
    hat = hat.rotate(-9, resample=Image.BICUBIC, center=pt(512, 366))
    img.paste(Image.alpha_composite(img.convert("RGBA"), hat).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)

    # ---- the lopsided loaf, leaning right, sagging ---------------------------
    # Kept small enough that the robot's face stays visible below it: the
    # loaf is the punchline, the face is the charm.
    loaf = Image.new("RGBA", (440 * SS, 280 * SS), (0, 0, 0, 0))
    ld = ImageDraw.Draw(loaf)
    # main golden body: wide ellipse + a drooping sag on the right
    ld.ellipse((20 * SS, 45 * SS, 420 * SS, 215 * SS), fill=CRUST + (255,))
    ld.ellipse((290 * SS, 140 * SS, 435 * SS, 255 * SS), fill=CRUST + (255,))
    # darker crust edge (bottom shade)
    ld.ellipse((40 * SS, 140 * SS, 400 * SS, 225 * SS), fill=CRUST_DARK + (255,))
    ld.ellipse((40 * SS, 128 * SS, 400 * SS, 212 * SS), fill=CRUST + (255,))
    # top highlight
    ld.ellipse((85 * SS, 58 * SS, 320 * SS, 130 * SS),
               fill=(232, 176, 96, 255))
    # scoring slashes: short pale cuts with a dark under-line
    for x0, y0, x1, y1 in ((105, 95, 160, 118), (195, 82, 250, 102),
                           (285, 95, 335, 118)):
        ld.line([(x0 * SS, y0 * SS), (x1 * SS, y1 * SS)],
                fill=(120, 70, 24, 255), width=8 * SS)
        ld.line([(x0 * SS, (y0 - 6) * SS), (x1 * SS, (y1 - 6) * SS)],
                fill=CRUST_LIGHT + (255,), width=9 * SS)
    # flour dust on top of the loaf: flat, irregular patches, not pearls
    for cx, cy, rx, ry in ((130, 84, 34, 14), (185, 72, 26, 11),
                           (250, 76, 22, 10), (112, 106, 18, 8),
                           (310, 84, 20, 9)):
        ld.ellipse(((cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS,
                    (cy + ry) * SS), fill=(255, 255, 255, 120))
    loaf = loaf.rotate(-16, resample=Image.BICUBIC, expand=True)
    # paste so the loaf's bottom sits just above the raised hands (~y 380)
    img.paste(Image.alpha_composite(
        img.convert("RGBA"),
        Image.new("RGBA", (CW, CH), (0, 0, 0, 0))),
        (0, 0))
    base = img.convert("RGBA")
    lx = s(512) - loaf.width // 2 + s(24)   # lean right of centre
    ly = s(96)
    base.alpha_composite(loaf, (lx, ly))
    img = base.convert("RGB")
    draw = ImageDraw.Draw(img)

    # ---- mitten hands gripping the loaf's underside --------------------------
    ell(draw, 330, 388, 376, 434, fill=METAL)
    ell(draw, 330, 388, 376, 434, outline=METAL_DARK, width=s(3))
    ell(draw, 650, 382, 696, 428, fill=METAL)
    ell(draw, 650, 382, 696, 428, outline=METAL_DARK, width=s(3))
    # flour on the hands
    fl = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    soft_disc(fd, 353, 406, 11, (255, 255, 255, 160))
    soft_disc(fd, 673, 400, 11, (255, 255, 255, 160))
    img.paste(Image.alpha_composite(img.convert("RGBA"), fl).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)

    # ---- flour clouds + drifting specks --------------------------------------
    clouds = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    flour_puff(clouds, 250, 130, scale=0.7, alpha=140)
    flour_puff(clouds, 770, 160, scale=0.6, alpha=130)
    flour_puff(clouds, 512, 96, scale=0.4, alpha=100)
    cd = ImageDraw.Draw(clouds)
    for cx, cy, r, a in ((240, 320, 7, 150), (790, 330, 8, 140),
                         (180, 470, 6, 130), (850, 470, 7, 130),
                         (660, 150, 6, 120), (380, 120, 5, 120),
                         (920, 600, 6, 110), (110, 620, 6, 110),
                         (600, 620, 5, 100), (430, 300, 5, 110)):
        soft_disc(cd, cx, cy, r, (255, 255, 255, a))
    img.paste(Image.alpha_composite(img.convert("RGBA"), clouds).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)

    # ---- flour smudges on the apron ------------------------------------------
    sm = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sm)
    soft_disc(sd, 470, 700, 20, (255, 255, 255, 140))
    soft_disc(sd, 552, 720, 16, (255, 255, 255, 130))
    soft_disc(sd, 512, 780, 24, (255, 255, 255, 120))
    soft_disc(sd, 440, 790, 12, (255, 255, 255, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sm).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)

    # ---- caption --------------------------------------------------------------
    font = ImageFont.truetype(SANS_B, s(58))
    text = "LOAF ACHIEVED!"
    tw = draw.textlength(text, font=font)
    tx = (CW - tw) / 2
    ty = s(924)
    draw.text((tx + s(3), ty + s(4)), text, font=font, fill=(90, 52, 20))
    draw.text((tx, ty), text, font=font, fill=CREAM_TEXT)

    # ---- downscale, save -------------------------------------------------------
    out = img.resize((W, H), Image.LANCZOS)
    path = os.path.join(here, "entry.png")
    out.save(path, format="PNG", optimize=True)
    size = os.path.getsize(path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))
    assert size <= 1048576, "entry.png over the 1 MiB gate"


if __name__ == "__main__":
    main()
