#!/usr/bin/env python3
"""Generate entry.png: an original editorial infographic summing up the
world news of Friday 27 November 2026.

Deterministic: no randomness, no clock, no network, no external image assets.
Every icon is drawn from Pillow primitives. Text is exact and spelled out.

Run:  python3 generate_image.py
Writes ./entry.png (1024x1024 RGB PNG, < 1 MiB).
"""

from PIL import Image, ImageDraw, ImageFont
import os

W = H = 1024

# ---------------------------------------------------------------- palette
PAPER   = (245, 242, 234)
INK     = (20, 32, 46)
INK2    = (44, 58, 72)
SLATE   = (58, 70, 84)
MUTE    = (120, 128, 138)
CARD    = (255, 255, 255)
BORDER  = (216, 210, 196)
RED     = (200, 52, 43)
GOLD    = (217, 162, 27)
RULE    = (232, 226, 212)

# region colour (dark) + tint (light) + icon glyph colour
REGIONS = {
    "eu":     ((43, 76, 111),  (220, 228, 238)),
    "ship":   ((31, 122, 107), (215, 236, 231)),
    "ebola":  ((200, 52, 43),  (242, 218, 215)),
    "nz":     ((46, 125, 79),  (216, 234, 223)),
    "storm":  ((181, 101, 29), (243, 226, 207)),
    "measles":((122, 62, 142), (231, 218, 238)),
}

FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FD + name, size)

F_KICK   = font("DejaVuSans-Bold.ttf", 24)
F_DATE   = font("DejaVuSans-Bold.ttf", 58)
F_H1     = font("DejaVuSans-Bold.ttf", 42)
F_DECK   = font("DejaVuSansMono.ttf", 15)
F_HEAD   = font("DejaVuSans-Bold.ttf", 29)
F_BODY   = font("DejaVuSans.ttf", 19)
F_REGION = font("DejaVuSans-Bold.ttf", 14)
F_INDEX  = font("DejaVuSansMono-Bold.ttf", 20)
F_SRC    = font("DejaVuSansMono.ttf", 13)
F_TICK   = font("DejaVuSansMono-Bold.ttf", 19)
F_TICK2  = font("DejaVuSansMono.ttf", 14)
F_FOOT   = font("DejaVuSansMono.ttf", 13)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


# ---------------------------------------------------------------- helpers
def text_w(s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def wrap(s, f, maxw):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def star(cx, cy, r, fill):
    import math
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


# ---------------------------------------------------------------- icons
def icon_eu(cx, cy, r):
    import math
    # ring of twelve gold stars
    for i in range(12):
        ang = -math.pi / 2 + i * (2 * math.pi / 12)
        sx = cx + (r - 6) * math.cos(ang)
        sy = cy + (r - 6) * math.sin(ang)
        star(sx, sy, 4.6, GOLD)


def icon_ship(cx, cy, r):
    dark = REGIONS["ship"][0]
    # hull
    d.polygon([(cx - r + 4, cy + 2), (cx + r - 4, cy + 2),
               (cx + r - 12, cy + 14), (cx - r + 12, cy + 14)], fill=dark)
    # containers
    for i in range(3):
        bx = cx - 16 + i * 12
        d.rectangle([bx, cy - 8, bx + 9, cy + 1], fill=dark)
    # bridge
    d.rectangle([cx + 6, cy - 14, cx + 18, cy + 1], fill=dark)
    d.rectangle([cx + 9, cy - 18, cx + 15, cy - 14], fill=dark)
    # water line
    d.line([(cx - r + 2, cy + 18), (cx + r - 2, cy + 18)], fill=dark, width=2)


def icon_ebola(cx, cy, r):
    dark = REGIONS["ebola"][0]
    # bold medical cross
    a = 7
    d.rounded_rectangle([cx - a, cy - r + 6, cx + a, cy + r - 6], radius=3, fill=dark)
    d.rounded_rectangle([cx - r + 6, cy - a, cx + r - 6, cy + a], radius=3, fill=dark)


def icon_nz(cx, cy, r):
    dark = REGIONS["nz"][0]
    # ballot box
    d.rectangle([cx - r + 6, cy - 2, cx + r - 6, cy + r - 6], fill=dark)
    d.rectangle([cx - r + 10, cy - 6, cx + r - 10, cy - 2], fill=dark)  # slot lip
    # check mark above
    d.line([(cx - 8, cy - 12), (cx - 2, cy - 6)], fill=dark, width=4)
    d.line([(cx - 2, cy - 6), (cx + 10, cy - 20)], fill=dark, width=4)


def icon_storm(cx, cy, r):
    dark = REGIONS["storm"][0]
    # cloud
    for ox, oy, rr in [(-10, -4, 9), (2, -8, 11), (13, -3, 8), (1, 2, 10)]:
        d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], fill=dark)
    d.rectangle([cx - 18, cy - 2, cx + 18, cy + 6], fill=dark)
    # lightning bolt
    d.polygon([(cx + 2, cy + 4), (cx - 6, cy + 16), (cx + 1, cy + 16),
               (cx - 4, cy + 26), (cx + 9, cy + 12), (cx + 2, cy + 12)], fill=GOLD)
    # little plane
    d.line([(cx + 8, cy - 16), (cx + 20, cy - 20)], fill=dark, width=2)
    d.polygon([(cx + 18, cy - 22), (cx + 24, cy - 21), (cx + 20, cy - 17)], fill=dark)


def icon_measles(cx, cy, r):
    dark = REGIONS["measles"][0]
    # syringe (diagonal)
    d.line([(cx - 14, cy + 14), (cx + 12, cy - 12)], fill=dark, width=6)   # barrel
    d.line([(cx + 10, cy - 10), (cx + 18, cy - 18)], fill=dark, width=3)   # needle
    d.line([(cx - 14, cy + 14), (cx - 20, cy + 20)], fill=dark, width=3)   # plunger rod
    d.line([(cx - 22, cy + 16), (cx - 16, cy + 22)], fill=dark, width=3)   # plunger top
    # liquid window
    d.line([(cx - 6, cy + 6), (cx + 4, cy - 4)], fill=GOLD, width=4)


ICONS = {
    "eu": icon_eu, "ship": icon_ship, "ebola": icon_ebola,
    "nz": icon_nz, "storm": icon_storm, "measles": icon_measles,
}


# ---------------------------------------------------------------- header
d.rectangle([0, 0, W, 5], fill=RED)                     # top accent
d.rectangle([0, 5, W, 140], fill=INK)                   # masthead band

d.text((40, 22), "FRIDAY", font=F_KICK, fill=GOLD)
# letter-space the date a touch by drawing pieces
date = "27 NOVEMBER 2026"
d.text((40, 54), date, font=F_DATE, fill=(255, 255, 255))

# small hand-drawn globe, top-right of band
gcx, gcy, gr = 930, 72, 40
d.ellipse([gcx - gr, gcy - gr, gcx + gr, gcy + gr], outline=GOLD, width=3)
d.ellipse([gcx - gr * 0.45, gcy - gr, gcx + gr * 0.45, gcy + gr], outline=GOLD, width=2)
d.line([(gcx - gr, gcy), (gcx + gr, gcy)], fill=GOLD, width=2)
d.arc([gcx - gr, gcy - gr * 0.55, gcx + gr, gcy + gr * 1.6], 200, 340, fill=GOLD, width=2)

# ---------------------------------------------------------------- title row
d.rectangle([0, 140, W, 196], fill=PAPER)
d.text((40, 150), "THE WORLD, IN SIX STORIES", font=F_H1, fill=INK)
d.line([(40, 191), (W - 40, 191)], fill=RULE, width=2)

# ---------------------------------------------------------------- cards
MARGIN = 24
GAP = 14
CARD_W = (W - 2 * MARGIN - GAP) // 2          # 481
CARD_H = 234
TOP = 206

CARDS = [
    ("eu", "EUROPE · BRUSSELS", "01", ["EU budget: no deal"],
     "Leaders fail to agree 2028–2034 budget after 12 hours; Ukraine loan stalled.",
     "AP"),
    ("ship", "GULF OF OMAN · IRAN", "02", ["US disables ship", "leaving Iran"],
     "Friday report: US disabled M/V Pacific Archer breaching blockade; crew safe.",
     "REUTERS"),
    ("ebola", "DR CONGO · AFRICA", "03", ["Ebola cases pass 12,000"],
     "12,021 confirmed Bundibugyo Ebola cases, 5,904 deaths (data to 24 Nov).",
     "ANADOLU"),
    ("nz", "NEW ZEALAND · ASIA-PACIFIC", "04", ["NZ bloc one seat short"],
     "Final count: right bloc 65/130 seats, one short; Opportunity Party holds balance.",
     "AP"),
    ("storm", "UNITED STATES · AMERICAS", "05", ["Thanksgiving storms", "hit the US"],
     "Friday update: 2,200+ flights delayed; 900,000+ homes & businesses dark.",
     "AP"),
    ("measles", "GLOBAL HEALTH · WHO", "06", ["Measles deaths at", "historic low"],
     "WHO: ~72,000 deaths in 2025, down 91% since 2000; Bolivia, Mexico, US lose status.",
     "WHO"),
]

for i, (key, region, idx, head, body, src) in enumerate(CARDS):
    col = i % 2
    row = i // 2
    x0 = MARGIN + col * (CARD_W + GAP)
    y0 = TOP + row * (CARD_H + GAP)
    dark, tint = REGIONS[key]

    # card body
    d.rounded_rectangle([x0, y0, x0 + CARD_W, y0 + CARD_H], radius=14,
                        fill=CARD, outline=BORDER, width=2)

    # icon disc
    icx, icy, ir = x0 + 48, y0 + 46, 27
    d.ellipse([icx - ir, icy - ir, icx + ir, icy + ir], fill=tint)
    ICONS[key](icx, icy, ir)

    # region label + index
    d.text((x0 + 86, y0 + 22), region, font=F_REGION, fill=dark)
    iw = text_w(idx, F_INDEX)
    d.text((x0 + CARD_W - 20 - iw, y0 + 20), idx, font=F_INDEX, fill=MUTE)

    # headline (explicit lines, already balanced)
    hy = y0 + 76
    for ln in head[:2]:
        d.text((x0 + 20, hy), ln, font=F_HEAD, fill=INK)
        hy += 33

    # body
    bl = wrap(body, F_BODY, CARD_W - 40)
    by = y0 + 150
    for ln in bl[:3]:
        d.text((x0 + 20, by), ln, font=F_BODY, fill=SLATE)
        by += 21

    # source tag
    d.line([(x0 + 20, y0 + CARD_H - 26), (x0 + 20 + 26, y0 + CARD_H - 26)],
           fill=dark, width=3)
    d.text((x0 + 54, y0 + CARD_H - 34), "SOURCE · " + src, font=F_SRC, fill=MUTE)

# ---------------------------------------------------------------- footer
FY = 944
d.rectangle([0, FY, W, H], fill=INK)
d.rectangle([0, FY, W, FY + 4], fill=GOLD)

# markets ticker with rising line
tx, ty = 40, FY + 26
d.text((tx, ty), "MARKETS", font=F_TICK, fill=GOLD)
# sparkline
sx0, sy0 = tx + 132, ty + 16
pts = [(sx0, sy0), (sx0 + 22, sy0 - 6), (sx0 + 44, sy0 - 2),
       (sx0 + 66, sy0 - 14), (sx0 + 88, sy0 - 10), (sx0 + 110, sy0 - 22)]
d.line(pts, fill=(120, 220, 150), width=3)
d.text((sx0 + 122, ty - 2), "SHANGHAI CSI 300 +4.2%", font=F_TICK, fill=(255, 255, 255))
d.text((sx0 + 122, ty + 22), "global equities rally · tech under pressure",
       font=F_TICK2, fill=(190, 198, 208))

# source strip (right)
strip = "SOURCES  AP · REUTERS · ANADOLU · WHO"
d.text((W - 40 - text_w(strip, F_FOOT), FY + 40), strip, font=F_FOOT,
       fill=(190, 198, 208))

# ---------------------------------------------------------------- save
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, format="PNG", optimize=True, compress_level=9)
print("wrote", out, os.path.getsize(out), "bytes", img.size)