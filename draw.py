#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news infographic (1024x1024 PNG).

Own layout: newspaper masthead + six story cards (2 columns x 3 rows),
each with a coloured tag, a small drawn icon, headline, one-paragraph
summary and a key number. All facts come from the 4 Dec 2026 morning
news roundups (Reuters, Straits Times, Euronews, Edex Live, Jagran Josh).
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (246, 241, 231)      # newsprint
INK = (26, 26, 26)
CARD = (255, 253, 247)
RULE = (26, 26, 26)
MUTED = (90, 84, 72)
FOOT = (110, 104, 90)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_icon(d, kind, cx, cy, s, color):
    """Small pictogram drawn from primitives, centred at (cx, cy), size s."""
    if kind == "blast":  # explosion starburst
        pts = []
        import math
        for i in range(16):
            r = s if i % 2 == 0 else s * 0.45
            a = math.pi * i / 8 - math.pi / 2
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=color)
        d.ellipse([cx - s * 0.32, cy - s * 0.32, cx + s * 0.32, cy + s * 0.32], fill=BG)
    elif kind == "chip":  # AI chip
        d.rounded_rectangle([cx - s * 0.55, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55],
                            radius=6, fill=color)
        d.rectangle([cx - s * 0.28, cy - s * 0.28, cx + s * 0.28, cy + s * 0.28],
                    outline=BG, width=3)
        for dx in (-1, 0, 1):
            d.line([cx + dx * s * 0.35, cy - s * 0.55, cx + dx * s * 0.35, cy - s * 0.78],
                   fill=color, width=4)
            d.line([cx + dx * s * 0.35, cy + s * 0.55, cx + dx * s * 0.35, cy + s * 0.78],
                   fill=color, width=4)
    elif kind == "dome":  # parliament dome
        d.pieslice([cx - s * 0.6, cy - s * 0.9, cx + s * 0.6, cy + s * 0.1], 180, 360, fill=color)
        d.rectangle([cx - s * 0.62, cy - s * 0.05, cx + s * 0.62, cy + s * 0.1], fill=color)
        for dx in (-0.45, -0.15, 0.15, 0.45):
            d.rectangle([cx + dx * s - 4, cy + s * 0.1, cx + dx * s + 4, cy + s * 0.6], fill=color)
        d.rectangle([cx - s * 0.7, cy + s * 0.6, cx + s * 0.7, cy + s * 0.72], fill=color)
    elif kind == "globe":  # globe / aid
        d.ellipse([cx - s * 0.7, cy - s * 0.7, cx + s * 0.7, cy + s * 0.7], outline=color, width=5)
        d.ellipse([cx - s * 0.3, cy - s * 0.7, cx + s * 0.3, cy + s * 0.7], outline=color, width=3)
        d.line([cx - s * 0.7, cy, cx + s * 0.7, cy], fill=color, width=3)
        d.arc([cx - s * 0.7, cy - s * 0.35, cx + s * 0.7, cy + s * 0.35], 0, 360, fill=color, width=3)
    elif kind == "quake":  # seismic zigzag
        pts = [(cx - s * 0.8, cy), (cx - s * 0.45, cy - s * 0.25), (cx - s * 0.2, cy + s * 0.35),
               (cx + s * 0.05, cy - s * 0.55), (cx + s * 0.3, cy + s * 0.25),
               (cx + s * 0.55, cy - s * 0.2), (cx + s * 0.8, cy)]
        d.line(pts, fill=color, width=6, joint="curve")
        d.ellipse([cx - s * 0.8 - 5, cy - 5, cx - s * 0.8 + 5, cy + 5], fill=color)
        d.ellipse([cx + s * 0.8 - 5, cy - 5, cx + s * 0.8 + 5, cy + 5], fill=color)
    elif kind == "medal":  # Nobel medal
        d.ellipse([cx - s * 0.62, cy - s * 0.62, cx + s * 0.62, cy + s * 0.62], fill=color)
        d.ellipse([cx - s * 0.45, cy - s * 0.45, cx + s * 0.45, cy + s * 0.45],
                  outline=(255, 255, 255), width=3)
        d.text((cx, cy), "\u2605", font=font(SANS_B, int(s * 0.62)), fill=(255, 255, 255),
               anchor="mm")

STORIES = [
    dict(tag="UKRAINE  ·  WAR", color=(178, 34, 34), icon="blast",
         head="Missile hits Kyiv shopping mall",
         body="A Russian strike on a shopping centre in Kyiv's Obolon district killed 4 people and wounded at least 7, a day after strikes across Ukraine killed 24 and injured 90.",
         stat="4 killed  ·  7+ wounded"),
    dict(tag="TECH  ·  USA", color=(22, 120, 60), icon="chip",
         head="Nvidia chief grilled in the Senate",
         body="CEO Jensen Huang admitted computers with Nvidia AI chips were being smuggled into China, as senators accused him of lying.",
         stat="Shares fell 1.3%"),
    dict(tag="INDIA  ·  POLITICS", color=(30, 90, 160), icon="dome",
         head="Women's reservation bills pass",
         body="India's Rajya Sabha passed three bills on delimitation and women's reservation in legislatures, clearing the way for reserved seats for women.",
         stat="177–65 in the Rajya Sabha"),
    dict(tag="SUDAN  ·  AID", color=(30, 90, 160), icon="globe",
         head="UAE quits Sudan Quad",
         body="The UAE left the international group working on Sudan's war, as the UN appealed for $2.8bn to fight hunger in the Horn of Africa.",
         stat="$2.8bn UN appeal"),
    dict(tag="TURKEY  ·  DISASTER", color=(160, 90, 20), icon="quake",
         head="Quake shakes central Turkey",
         body="An earthquake struck Çorum province in central Turkey, rattling towns across the region, the country's disaster management authority said.",
         stat="Magnitude 5.5"),
]

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# ---- masthead ----
d.rectangle([0, 0, W, 10], fill=INK)
f_title = font(SERIF, 66)
f_date = font(SANS_B, 32)
f_sub = font(SERIF_R, 24)
d.text((W // 2, 52), "THE WORLD IN ONE DAY", font=f_title, fill=INK, anchor="ma")
d.text((W // 2, 128), "F R I D A Y ,   4   D E C E M B E R   2 0 2 6", font=f_date, fill=(150, 30, 30), anchor="ma")
d.line([32, 168, W - 32, 168], fill=RULE, width=3)
d.line([32, 173, W - 32, 173], fill=RULE, width=1)

# ---- story cards: hero (full width) + 2x2 grid ----
MX, GX, GY = 32, 24, 18
f_tag = font(SANS_B, 17)
f_tag_h = font(SANS_B, 19)

def draw_card(x, y, w, h, s, hero=False):
    f_head = font(SERIF, 42 if hero else 31)
    f_body = font(SANS, 22 if hero else 20)
    f_stat = font(SANS_B, 28 if hero else 21)
    lh_head = 50 if hero else 36
    lh_body = 30 if hero else 27
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=CARD, outline=(200, 192, 175), width=2)
    tag_f = f_tag_h if hero else f_tag
    tag_w = d.textlength(s["tag"], font=tag_f) + 20
    ty = y + 16 if hero else y + 14
    d.rounded_rectangle([x + 16, ty, x + 16 + tag_w, ty + 30], radius=6, fill=s["color"])
    d.text((x + 26, ty + 15), s["tag"], font=tag_f, fill=(255, 255, 255), anchor="lm")
    draw_icon(d, s["icon"], x + w - 48, ty + 16, 30 if hero else 26, s["color"])
    lines = wrap(d, s["head"], f_head, w - 32)
    hy = y + 58 if hero else y + 56
    for ln in lines[:2]:
        d.text((x + 16, hy), ln, font=f_head, fill=INK)
        hy += lh_head
    blines = wrap(d, s["body"], f_body, w - 32)
    by = hy + 8
    max_blines = max(1, (y + h - 56 - by) // lh_body)
    for ln in blines[:max_blines]:
        d.text((x + 16, by), ln, font=f_body, fill=(52, 48, 40))
        by += lh_body
    d.line([x + 16, y + h - 42, x + w - 16, y + h - 42], fill=(210, 202, 185), width=1)
    d.text((x + 16, y + h - 32), s["stat"], font=f_stat, fill=s["color"])

CW = (W - 2 * MX - GX) // 2
CH = 244
HERO_H = 240
Y0 = 190
draw_card(MX, Y0, W - 2 * MX, HERO_H, STORIES[0], hero=True)
GY2 = Y0 + HERO_H + GY
for i, s in enumerate(STORIES[1:]):
    col, row = i % 2, i // 2
    draw_card(MX + col * (CW + GX), GY2 + row * (CH + GY), CW, CH, s)

# ---- footer ----
fy = GY2 + 2 * CH + GY + 12
d.line([32, fy, W - 32, fy], fill=RULE, width=1)
d.text((W // 2, fy + 16), "Sources: Reuters · The Straits Times · Euronews · Edex Live · Jagran Josh — reported 4 December 2026",
       font=font(SANS, 17), fill=FOOT, anchor="ma")

img.save("entry.png", optimize=True)
print("saved entry.png")
