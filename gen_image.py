#!/usr/bin/env python3
"""Render the 6 December 2026 world-news image: an airmail postcards wall.

44 numbered postcards pinned on a wall, one per verified story, grouped by
continent colour. 1024x1024 PNG, deterministic (fixed seed, no timestamps).
"""
import math
import random
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FONT_DIR + "DejaVuSerif-Bold.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"

# (place, continent, headline) -- all facts verified in research.md, 6 Dec 2026.
CARDS = [
    ("OMAN", "AS", "F-16 down near Strait of Hormuz - pilot rescued"),
    ("BANJUL", "AF", "Gambia votes with marbles - Barrow leads 49.04%"),
    ("JERUSALEM", "AS", "Eisenkot deadline: form a govt by tonight, 48/61"),
    ("ABU DHABI", "AS", "Hadjar takes maiden F1 pole - 1:23.956"),
    ("DOHA", "AS", "Iran hints at nuclear doctrine shift at Doha Forum"),
    ("PAKISTAN", "AS", "Reko Diq mine attack kills 8, incl. 2 South Africans"),
    ("FUJIAN", "AS", "Tunnel fire kills 26 in China"),
    ("BEIRUT", "AS", "80+ security staff hurt in Hezbollah protests"),
    ("GAZA", "AS", "IDF kills two Hamas operatives in Gaza"),
    ("GAZA CITY", "AS", "Floods swamp Gaza tent camps"),
    ("DOHA", "AS", "Al-Sharaa describes a new Syria at Doha Forum"),
    ("DOHA", "AS", "UK spy chief warns of a new era of 'unpeace'"),
    ("DOHA", "AS", "Iran and Saudi foreign ministers meet"),
    ("KYIV", "EU", "EU: Russian strikes could be war crimes; 8 killed"),
    ("MADRID", "EU", "Spain: PP wins election; Sanchez resigns"),
    ("ATHENS", "EU", "Greece tax site offline after cyber-attack"),
    ("PARIS", "EU", "France to halve Russian tourist visas in 2027"),
    ("STOCKHOLM", "EU", "Nobel Week Lights: 19 installations"),
    ("PRAGUE", "EU", "Czech devils join St Nicholas tradition"),
    ("TIRANA", "EU", "Albania probes ex-defence minister"),
    ("JOS", "AF", "Dozens killed in Plateau state raids, Nigeria"),
    ("UVIRA", "AF", "DR Congo: fighting nears Uvira, rebel fears grow"),
    ("KAMPALA", "AF", "Uganda hands EASF chairmanship to Sudan"),
    ("PRETORIA", "AF", "South Africa confirms 2 dead in Reko Diq attack"),
    ("BEIJING", "AS", "China tests satellite missile interception"),
    ("PHOENIX", "NA", "TSMC breaks ground on 5th Arizona fab"),
    ("SANTA CLARA", "NA", "Nvidia delays 10-Q filing"),
    ("TAIPEI", "AS", "Taiwan Premier refuses countersignature, 11th time"),
    ("MUMBAI", "AS", "India's central bank raises rate 50bp to 6%"),
    ("NEW DELHI", "AS", "India's mehndi joins UNESCO heritage list"),
    ("BEIJING", "AS", "Kim Jong Un on state visit to China"),
    ("TOKYO", "AS", "Japan leads day one of Tokyo Grand Slam"),
    ("SEOUL", "AS", "SK hynix drops $45bn New York NAND plant"),
    ("SYDNEY", "OC", "Surfer dies in shark attack in east Australia"),
    ("INDIA", "AS", "Tiger escapes zoo; drones, commandos, goats hunt"),
    ("AZORES", "EU", "Flash floods injure 5 in Portugal's Azores"),
    ("WELLINGTON", "OC", "NZ consortium eyes BBL investment"),
    ("MELBOURNE", "OC", "Melbourne rail loop in doubt; PM vows 2028 fight"),
    ("LIMA", "SA", "Gas workers uncover two pre-Hispanic tombs"),
    ("FORT HOOD", "NA", "US executes Fort Hood attacker - first since 1961"),
    ("WASHINGTON", "NA", "Trump names Waltz press secretary from January"),
    ("NEW YORK", "NA", "Bitcoin falls below $42,000, first time in 3 years"),
    ("WASHINGTON", "NA", "US payrolls fell 6,000 in November"),
    ("QUITO", "SA", "El Nino rains kill 34 in Ecuador"),
]

CONTINENTS = [
    ("N AMERICA", "NA", (31, 95, 168), 6),
    ("S AMERICA", "SA", (46, 125, 50), 2),
    ("EUROPE", "EU", (106, 76, 147), 8),
    ("AFRICA", "AF", (217, 123, 41), 5),
    ("ASIA", "AS", (192, 57, 43), 20),
    ("OCEANIA", "OC", (14, 124, 123), 3),
]
CCOLOR = {code: color for _, code, color, _ in CONTINENTS}

INK = (30, 42, 56)
WALL = (232, 220, 195)
CARD_BG = (255, 253, 246)
RED = (192, 57, 43)
BLUE = (31, 95, 168)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; at most 2 lines, ellipsis if needed."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        lines = lines[:2]
        while draw.textlength(lines[1] + "...", font=fnt) > max_w and len(lines[1]) > 1:
            lines[1] = lines[1][:-1]
        lines[1] = lines[1].rstrip() + "..."
    return lines


def airmail_border(base):
    """Red/blue diagonal stripes in the outer 14 px ring."""
    stripe = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(stripe)
    step = 28
    for i in range(-H, W + H, step):
        d.polygon([(i, 0), (i + 14, 0), (i + 14 - H, H), (i - H, H)],
                  fill=RED + (255,))
        d.polygon([(i + 14, 0), (i + 28, 0), (i + 28 - H, H), (i + 14 - H, H)],
                  fill=BLUE + (255,))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, 0, W - 1, 13], fill=255)
    md.rectangle([0, H - 14, W - 1, H - 1], fill=255)
    md.rectangle([0, 0, 13, H - 1], fill=255)
    md.rectangle([W - 14, 0, W - 1, H - 1], fill=255)
    base.paste(stripe, (0, 0), mask)


def postmark(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED, width=3)
    draw.ellipse([cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7],
                 outline=RED, width=1)
    f1 = font(SANS_B, 15)
    f2 = font(SANS_B, 13)
    for txt, fnt, dy in (("6 DEC", f1, -14), ("2026", f2, 4)):
        tw = draw.textlength(txt, font=fnt)
        draw.text((cx - tw / 2, cy + dy), txt, font=fnt, fill=RED)
    draw.text((cx - 8, cy + 20), "\u2708", font=font(SANS, 13), fill=RED)


def draw_card(base, x, y, cw, ch, num, place, continent, headline, tilt):
    card = Image.new("RGBA", (cw + 8, ch + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([4, 4, cw + 3, ch + 3], radius=3, fill=CARD_BG + (255,),
                        outline=(185, 169, 138, 255), width=1)
    # number badge
    color = CCOLOR[continent]
    d.ellipse([9, 9, 27, 27], fill=color + (255,))
    nf = font(SANS_B, 11)
    num_txt = str(num)
    tw = d.textlength(num_txt, font=nf)
    d.text((18 - tw / 2, 11), num_txt, font=nf, fill=(255, 255, 255, 255))
    # place stamp
    pf = font(SANS_B, 10)
    d.text((32, 11), place, font=pf, fill=color + (255,))
    # headline, two lines
    hf = font(SANS_B, 12)
    lines = wrap(d, headline, hf, cw - 12)
    ly = 29
    for line in lines:
        d.text((8, ly), line, font=hf, fill=INK + (255,))
        ly += 15
    # pushpin
    d.ellipse([cw - 8, 5, cw - 2, 11], fill=RED + (255,),
              outline=(140, 30, 20, 255))
    rot = card.rotate(tilt, resample=Image.BICUBIC, expand=False)
    base.paste(rot, (x - 4, y - 4), rot)


def main():
    random.seed(7)
    img = Image.new("RGB", (W, H), WALL)
    draw = ImageDraw.Draw(img)
    # wall speckles
    for _ in range(1600):
        px, py = random.randint(14, W - 15), random.randint(14, H - 15)
        shade = random.choice([(210, 196, 168), (244, 234, 210), (220, 208, 182)])
        draw.point((px, py), fill=shade)
    airmail_border(img)

    # ---- masthead ----
    draw.text((512 - draw.textlength("AIR MAIL  \u00b7  PAR AVION",
                                     font=font(SANS_B, 14)) / 2, 26),
              "AIR MAIL  \u00b7  PAR AVION", font=font(SANS_B, 14), fill=RED)
    title = "SUNDAY 6 DECEMBER 2026"
    tf = font(SERIF_B, 47)
    draw.text((470 - draw.textlength(title, font=tf) / 2, 44), title,
              font=tf, fill=INK)
    sub = "THE WORLD IN POSTCARDS  \u2014  44 STORIES FROM 6 CONTINENTS"
    sf = font(SANS_B, 16)
    draw.text((470 - draw.textlength(sub, font=sf) / 2, 100), sub,
              font=sf, fill=(90, 70, 50))
    postmark(draw, 948, 68, 40)

    # ---- lead strip: the three biggest stories up front ----
    leads = [
        ("LEAD 1", "F-16 DOWN NEAR HORMUZ \u2014 PILOT RESCUED"),
        ("LEAD 2", "GAMBIA VOTES WITH MARBLES \u2014 BARROW 49.04%"),
        ("LEAD 3", "HADJAR'S MAIDEN F1 POLE \u2014 1:23.956"),
    ]
    lx, ly, lw, lh = 28, 128, 304, 46
    for i, (tag, text) in enumerate(leads):
        x = lx + i * (lw + 8)
        draw.rounded_rectangle([x, ly, x + lw, ly + lh], radius=4,
                               fill=(255, 248, 232), outline=RED, width=2)
        draw.text((x + 10, ly + 4), tag, font=font(SANS_B, 9), fill=RED)
        tf2 = font(SANS_B, 12)
        lines = wrap(draw, text, tf2, lw - 20)
        yy = ly + 17
        for line in lines[:2]:
            draw.text((x + 10, yy), line, font=tf2, fill=INK)
            yy += 14

    # ---- postcard grid: 4 cols x 11 rows ----
    gx, gy = 28, 186
    cw, ch, gapx, gapy = 236, 64, 8, 6
    for i, (place, continent, headline) in enumerate(CARDS):
        row, col = divmod(i, 4)
        x = gx + col * (cw + gapx)
        y = gy + row * (ch + gapy)
        tilt = [-1.2, 0.9, -0.7, 1.1][(row + col) % 4]
        draw_card(img, x, y, cw, ch, i + 1, place, continent, headline, tilt)

    # ---- footer: region key + date check ----
    fy = 962
    kx = 28
    kf = font(SANS_B, 12)
    for name, code, color, count in CONTINENTS:
        draw.ellipse([kx, fy + 2, kx + 11, fy + 13], fill=color)
        label = "%s %d" % (name, count)
        draw.text((kx + 15, fy), label, font=kf, fill=INK)
        kx += 15 + draw.textlength(label, font=kf) + 18
    dc = ("DATE CHECK \u2014 SUNDAY 6 DECEMBER 2026 \u00b7 "
          "ALL 44 STORIES REPORTED 5\u20136 DEC 2026")
    df = font(SANS_B, 13)
    draw.text((512 - draw.textlength(dc, font=df) / 2, 984), dc,
              font=df, fill=INK)

    img.save(OUT, optimize=True)
    print("wrote %s %dx%d" % (OUT, W, H))


if __name__ == "__main__":
    main()
