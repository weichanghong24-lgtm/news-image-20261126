#!/usr/bin/env python3
"""news-image-20261126: one-image summary of 26 November 2026 world news.

Newspaper front-page layout, drawn entirely with Pillow shapes.
Deterministic: no randomness, no timestamps, no network.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

INK = (18, 18, 18)
PAPER = (248, 245, 238)
RULE = (18, 18, 18)
RED = (178, 34, 34)
BLUE = (28, 68, 128)
TEAL = (18, 110, 105)
GOLD = (176, 128, 20)
GREY = (90, 88, 82)
LIGHT = (232, 228, 218)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill=INK, leading=None):
    if leading is None:
        leading = fnt.size + 4
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- lead art
def draw_lead_art(draw, x, y, w, h):
    """Hand-drawn globe with tariff arrows and cargo containers."""
    draw.rectangle([x, y, x + w, y + h], outline=RULE, width=2)
    # sky
    draw.rectangle([x + 2, y + 2, x + w - 2, y + h - 2], fill=(214, 230, 242))
    cx, cy = x + w // 2, y + h // 2 - 30
    r = 105
    # globe
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(126, 178, 214),
                 outline=BLUE, width=3)
    # land blobs
    draw.ellipse([cx - 78, cy - 62, cx - 8, cy - 6], fill=(92, 158, 96))
    draw.ellipse([cx + 6, cy + 8, cx + 82, cy + 66], fill=(92, 158, 96))
    draw.ellipse([cx - 30, cy + 30, cx + 34, cy + 84], fill=(110, 170, 100))
    # latitude / longitude lines
    draw.ellipse([cx - r, cy - 38, cx + r, cy + 38], outline=(255, 255, 255),
                 width=2)
    draw.ellipse([cx - 40, cy - r, cx + 40, cy + r], outline=(255, 255, 255),
                 width=2)
    draw.line([cx - r, cy, cx + r, cy], fill=(255, 255, 255), width=2)
    # tariff arrows pointing at the globe
    for ax, ay, dx in [(x + 18, y + 46, 1), (x + w - 18, y + 46, -1)]:
        ex = cx - dx * (r + 8)
        draw.line([ax, ay, ex, cy - 40], fill=RED, width=5)
        # arrowhead
        draw.polygon([(ex, cy - 40), (ex + dx * 16, cy - 52),
                      (ex + dx * 4, cy - 28)], fill=RED)
        draw.text((ax - 14 if dx == 1 else ax - 26, ay - 26), "%",
                  font=font(SANS_B, 26), fill=RED)
    # cargo containers at the bottom
    cy0 = y + h - 82
    cols = [(BLUE, "20%"), (RED, "TAX"), (TEAL, "20%")]
    bw = (w - 40) // 3
    for i, (c, lab) in enumerate(cols):
        bx = x + 20 + i * bw
        draw.rectangle([bx, cy0, bx + bw - 8, cy0 + 46], fill=c,
                       outline=INK, width=2)
        for k in range(1, 4):
            draw.line([bx + k * (bw - 8) // 4, cy0,
                       bx + k * (bw - 8) // 4, cy0 + 46],
                      fill=(255, 255, 255), width=1)
        tw = draw.textlength(lab, font=font(SANS_B, 18))
        draw.text((bx + (bw - 8 - tw) / 2, cy0 + 12), lab,
                  font=font(SANS_B, 18), fill=(255, 255, 255))
    # caption
    cap = "Washington proposes new tariffs on 14 economies."
    cw = draw.textlength(cap, font=font(SANS, 13))
    draw.text((x + (w - cw) / 2, y + h - 26), cap, font=font(SANS, 13),
              fill=GREY)


# ------------------------------------------------------------- small icons
def icon_nuke(draw, x, y, s):
    draw.ellipse([x + s * 0.30, y, x + s * 0.70, y + s * 0.42], fill=RED)
    draw.ellipse([x + s * 0.18, y + s * 0.30, x + s * 0.82, y + s * 0.62],
                 fill=RED)
    draw.rectangle([x + s * 0.42, y + s * 0.55, x + s * 0.58, y + s * 0.95],
                   fill=RED)
    draw.rectangle([x + s * 0.28, y + s * 0.88, x + s * 0.72, y + s],
                   fill=RED)


def icon_eu(draw, x, y, s):
    draw.ellipse([x + 4, y + 4, x + s - 4, y + s - 4], fill=BLUE)
    for k in range(12):
        import math
        a = math.pi * 2 * k / 12 - math.pi / 2
        sx = x + s / 2 + math.cos(a) * s * 0.32
        sy = y + s / 2 + math.sin(a) * s * 0.32
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD)


def icon_ship(draw, x, y, s):
    draw.polygon([(x, y + s * 0.55), (x + s, y + s * 0.55),
                  (x + s * 0.82, y + s * 0.88), (x + s * 0.18, y + s * 0.88)],
                 fill=TEAL)
    draw.rectangle([x + s * 0.30, y + s * 0.20, x + s * 0.62, y + s * 0.55],
                   fill=BLUE)
    draw.line([x + s * 0.46, y + s * 0.05, x + s * 0.46, y + s * 0.20],
              fill=INK, width=3)
    draw.ellipse([x + s * 0.60, y + s * 0.62, x + s * 0.78, y + s * 0.80],
                 fill=RED)


def icon_shield(draw, x, y, s):
    draw.polygon([(x + s * 0.5, y), (x + s, y + s * 0.25),
                  (x + s * 0.85, y + s * 0.85), (x + s * 0.5, y + s),
                  (x + s * 0.15, y + s * 0.85), (x, y + s * 0.25)],
                 fill=BLUE)
    draw.text((x + s * 0.32, y + s * 0.30), "UA", font=font(SANS_B, 15),
              fill=(255, 255, 255))


def icon_city(draw, x, y, s):
    draw.rectangle([x + s * 0.08, y + s * 0.35, x + s * 0.38, y + s * 0.95],
                   fill=GREY)
    draw.rectangle([x + s * 0.46, y + s * 0.15, x + s * 0.78, y + s * 0.95],
                   fill=(70, 70, 70))
    draw.rectangle([x + s * 0.82, y + s * 0.55, x + s, y + s * 0.95],
                   fill=GREY)
    for wx in (0.16, 0.54):
        for wy in (0.45, 0.65):
            draw.rectangle([x + s * wx, y + s * wy, x + s * wx + 6,
                            y + s * wy + 6], fill=GOLD)


def icon_flame(draw, x, y, s):
    draw.polygon([(x + s * 0.5, y), (x + s * 0.78, y + s * 0.45),
                  (x + s * 0.95, y + s * 0.70), (x + s * 0.72, y + s),
                  (x + s * 0.28, y + s), (x + s * 0.05, y + s * 0.70),
                  (x + s * 0.22, y + s * 0.45)], fill=RED)
    draw.ellipse([x + s * 0.35, y + s * 0.55, x + s * 0.65, y + s * 0.85],
                 fill=GOLD)


# ------------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36            # margin
    R = W - M         # right edge

    # ---- masthead
    rule(d, M, 30, R, 4)
    f_title = font(SERIF_B, 72)
    t = "THE WORLD"
    tw = d.textlength(t, font=f_title)
    d.text(((W - tw) / 2, 38), t, font=f_title, fill=INK)
    f_date = font(SANS_B, 22)
    dtxt = "THURSDAY 26 NOVEMBER 2026"
    dw = d.textlength(dtxt, font=f_date)
    d.text(((W - dw) / 2, 122), dtxt, font=f_date, fill=RED)
    rule(d, M, 156, R, 2)
    rule(d, M, 161, R, 1)

    # ---- lead story: text left, art right
    ly = 178
    lx, lw = M, 540
    f_kick = font(SANS_B, 18)
    d.text((lx, ly), "TRADE  •  LEAD STORY", font=f_kick, fill=RED)
    f_head = font(SERIF_B, 37)
    head = "US proposes new\ntariffs on 14\neconomies"
    y = draw_lines(d, head.split("\n"), lx, ly + 28, f_head, leading=43)
    f_deck = font(SERIF, 20)
    deck = wrap(d, "China faces a cap of 20%. A public hearing is set "
                   "for 25 January 2027.", f_deck, lw)
    y = draw_lines(d, deck, lx, y + 8, f_deck, fill=(40, 40, 40), leading=26)
    f_body = font(SANS, 17)
    body = wrap(d, "President Trump says he will keep pressing Beijing "
                   "even where trade deals exist, in a move that could "
                   "reshape global trade.", f_body, lw)
    draw_lines(d, body, lx, y + 10, f_body, fill=(60, 60, 60), leading=23)

    ax, ay, aw, ah = 612, ly, R - 612, 300
    draw_lead_art(d, ax, ay, aw, ah)

    # ---- divider with section label
    rule(d, M, 506, R, 2)
    f_sec = font(SANS_B, 16)
    d.text((M, 516), "MORE WORLD NEWS", font=f_sec, fill=RED)
    rule(d, M, 540, R, 1)

    # ---- three columns, two stories each
    stories = [
        ("NORTH KOREA", "Kim orders wider nuclear deployment",
         "Pyongyang vows to expand its arsenal and put tactical "
         "nuclear weapons in more fields.", icon_nuke),
        ("EUROPE", "EU leaders split over Ukraine loan",
         "Brussels debates the 2028–2034 budget and a €45bn loan "
         "to Kyiv for 2027. Who pays is disputed.", icon_eu),
        ("UKRAINE", "Trump and Rutte urge Russia to stop",
         "A missile hits a Kyiv mall, injuring 7; 113 drones fly "
         "overnight and a grain ship is damaged.", icon_shield),
        ("HORMUZ", "Tanker blast rattles oil route",
         "Iran says a supertanker carrying 2m+ barrels hit a mine "
         "near Khasab; a blast is reported off Dubai.", icon_ship),
        ("GAZA", "Nine killed as strikes hit third night",
         "An airstrike in Deir al-Balah kills nine, a year into "
         "the ceasefire, as Israel threatens new expulsions.",
         icon_city),
        ("HEALTH", "Ebola toll tops 12,000 in east Congo",
         "Nearly half of cases are fatal, and fighting keeps "
         "health workers from reaching the outbreak.", icon_flame),
    ]
    col_w = (R - M - 2 * 24) // 3
    col_y = 552
    row_h = 148
    for i, (kick, head, body, icon) in enumerate(stories):
        col = i % 3
        row = i // 3
        x = M + col * (col_w + 24)
        y = col_y + row * row_h
        if col:
            d.line([(x - 12, y), (x - 12, y + row_h - 16)], fill=LIGHT,
                   width=1)
        icon(d, x, y + 2, 44)
        f_k = font(SANS_B, 13)
        d.text((x + 54, y), kick, font=f_k, fill=RED)
        f_h = font(SANS_B, 19)
        hl = wrap(d, head, f_h, col_w - 54)
        y2 = draw_lines(d, hl, x + 54, y + 18, f_h, leading=23)
        f_b = font(SANS, 14)
        bl = wrap(d, body, f_b, col_w)
        draw_lines(d, bl, x, y2 + 6, f_b, fill=(60, 60, 60), leading=19)

    # ---- briefs strip
    by = 862
    rule(d, M, by, R, 2)
    d.text((M, by + 8), "ALSO TODAY", font=font(SANS_B, 16), fill=RED)
    briefs = [
        "Macy's Thanksgiving parade delayed to Saturday by a coastal "
        "storm — a first in a century.",
        "Cairo: tanker truck blast on Giza ring road kills 31, burns "
        "27 vehicles.",
        "UK net migration falls to 77,000, the lowest since 1997 "
        "outside the pandemic.",
        "Bangkok oil depot blast injures 7, four critically; "
        "residents evacuated.",
        "Nvidia pauses server shipments to four Southeast Asian "
        "nations, reports say.",
    ]
    f_br = font(SANS, 14)
    y = by + 30
    for b in briefs:
        d.text((M, y), "▪", font=f_br, fill=RED)
        bl = wrap(d, b, f_br, R - M - 18)
        y = draw_lines(d, bl, M + 18, y, f_br, fill=(50, 50, 50),
                       leading=17)
        y += 2

    # ---- footer
    rule(d, M, 996, R, 1)
    f_f = font(SANS, 12)
    foot = "THE WORLD — one image, 26 November 2026. Sources: wire reports."
    fw = d.textlength(foot, font=f_f)
    d.text(((W - fw) / 2, 1004), foot, font=f_f, fill=GREY)

    img.save(OUT, optimize=True)


if __name__ == "__main__":
    main()
