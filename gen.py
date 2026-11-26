"""Render entry.png for news-image-20261125 (b103, NUMBERS angle).

Build-time renderer (Pillow). Run: python3 gen.py
Output: entry.png, 1024x1024, one-page newspaper, 50 stories / 10 regions.
Checks (programmatic, exit 1 on any failure):
  * 3 heroes + 10 cards + 37 ALSO = 50 stories, 10 regions summing to 50
  * no headline/deck text truncated or overflowing its box (no "...")
  * every big-number badge sits fully inside its scene (inset >= 6 px)
  * every numbers-strip label fits its cell without touching the number
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
MUTED = (90, 84, 70)
RED = (185, 28, 28)
BLUE = (29, 78, 216)
GOLD = (180, 130, 20)
DARK = (31, 41, 55)
LINE = (26, 26, 26)
CARD_BG = (255, 255, 255)
STRIP_BG = (255, 243, 205)
MAP_BG = (214, 232, 240)
LAND = (196, 214, 170)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


ISSUES = []


def wrap(draw, text, fnt, max_w):
    """Greedy wrap; records an issue if a single word cannot fit."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(word, font=fnt) > max_w:
                ISSUES.append("word too wide: %r" % word)
                lines.append(word)
            else:
                cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_block(draw, text, fnt, max_w, max_lines, label):
    """Wrap text; fail if it needs more lines than the box allows."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        ISSUES.append("%s needs %d lines, box allows %d: %r"
                     % (label, len(lines), max_lines, text))
    return lines


def fit_line(draw, text, fnt, max_w, label):
    if draw.textlength(text, font=fnt) > max_w:
        ISSUES.append("%s too wide (%d > %d px): %r"
                     % (label, int(draw.textlength(text, font=fnt)),
                        max_w, text))
    return text


def draw_badge(draw, scene, text, fnt):
    """Big-number badge fully inside its scene rect (inset >= 7 px)."""
    sx, sy, sw, sh = scene
    tw = draw.textlength(text, font=fnt)
    bw, bh = int(tw) + 16, fnt.size + 12
    bx, by = sx + 7, sy + 7
    if bx + bw > sx + sw - 6 or by + bh > sy + sh - 6:
        ISSUES.append("badge %r overflows its scene" % text)
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=5,
                           fill=(255, 255, 255), outline=INK, width=2)
    draw.text((bx + 8, by + 6), text, font=fnt, fill=RED)
    return (bx, by, bw, bh)


def draw_chip(draw, x, y, letter):
    """Certainty chip: C confirmed, R reported, CL claim."""
    fnt = font(SANS_B, 10)
    tw = draw.textlength(letter, font=fnt)
    bw = int(tw) + 10
    fill = (22, 101, 52) if letter == "C" else (
        (180, 130, 20) if letter == "R" else (185, 28, 28))
    draw.rounded_rectangle([x, y, x + bw, y + 16], radius=3, fill=fill)
    draw.text((x + 5, y + 3), letter, font=fnt, fill=(255, 255, 255))
    return bw

# ---------------------------------------------------------------- data
# NUMBERS strip: the 6 biggest numbers of the day (label never overlaps).
NUMBERS = [
    ("-6.16%", "KOSPI, SEOUL"),
    ("20%", "CHINA TARIFF RATE"),
    ("76", "HOSTAGES FREED, CARTAGENA"),
    ("31", "KILLED, CAIRO TANKER FIRE"),
    ("9,500", "LBS LEAD AZIDE, IOWA"),
    ("$740M", "SOLOMONS PACT, 10 YRS"),
]

HEROES = [
    dict(badge="20%", cert="C", tag="TARIFFS",
         headline="TRUMP HITS 14 PARTNERS WITH NEW TARIFFS",
         deck="China faces 20%, EU 15% after an 8-month probe. "
              "Duties may start in January.",
         why="WHY IT MATTERS: Widest US tariff wall since February.",
         scene="tariffs", region="North America"),
    dict(badge="-6.16%", cert="C", tag="MARKETS",
         headline="KOSPI CRASHES 6.16% AS AI FEARS SPREAD",
         deck="Samsung -9.87%, SK Hynix -11.05%. "
              "Foreign investors sold 1.95 trillion won in a day.",
         why="WHY IT MATTERS: One day erases Monday's 6% rebound.",
         scene="kospi", region="East Asia"),
    dict(badge="08:18", cert="C", tag="SPACE",
         headline="FIRST FOREIGN ASTRONAUT BOARDS TIANGONG",
         deck="Pakistan's Muhammad Zeeshan Ali joins Tang Hongbo "
              "and Wu Yi on Shenzhou-24.",
         why="WHY IT MATTERS: Tiangong opens to foreign astronauts.",
         scene="space", region="Space"),
]

# 10 cards: (badge, cert, headline, deck, scene colour, region)
CARDS = [
    ("4", "C", "HAMAS SECURITY CHIEF KILLED IN GAZA",
     "Abuelouf, his wife and two daughters die in Shati camp strike.",
     (120, 60, 50), "Middle East"),
    ("31", "C", "CAIRO TANKER FIRE KILLS 31",
     "Fuel tanker overturns on Ring Road; fire spreads to 27 vehicles.",
     (200, 90, 20), "Africa"),
    ("76", "C", "76 HOSTAGES FREED IN CARTAGENA",
     "Police storm Exito store after 17-hour siege; 1 captor killed.",
     (30, 110, 90), "South America"),
    ("9", "R", "9 DEAD IN FLOODED BOGOR GOLD MINE",
     "17 still trapped in a 100-m shaft after floods near Pongkor.",
     (90, 70, 40), "Southeast Asia"),
    ("$740M", "C", "AUSTRALIA SIGNS $740M SOLOMONS PACT",
     "Canberra becomes primary security partner; no foreign base.",
     (20, 90, 160), "Oceania"),
    ("9,500", "C", "ARMY BLOWS UP 9,500 LBS OF LEAD AZIDE",
     "Entire US stockpile detonated in Iowa; EPA finds no lead.",
     (150, 100, 10), "North America"),
    ("90", "C", "ABREGO GARCIA LANDS IN MADRID",
     "Salvadoran arrives on a tourist visa: 'I leave with my freedom.'",
     (110, 40, 120), "Europe"),
    ("100TH", "C", "MACY'S PARADE DELAYED BY STORM",
     "100th parade moves to Saturday; first weather delay in its history.",
     (190, 60, 110), "North America"),
    ("4.3%", "C", "US GDP REVISED UP TO 4.3%",
     "Q3 growth jumps; consumer confidence hits a near 2-year high.",
     (20, 120, 80), "North America"),
    ("19", "R", "19 KILLED IN BLUE NILE DRONE STRIKES",
     "Reported 25 Nov; strikes hit Damazin and Roseires on 24 Nov night.",
     (140, 40, 40), "Africa"),
]

# 37 ALSO items: (text, cert, region). One line each, <= 50 chars.
ALSO = [
    ("Taiex falls 4.8% in Taipei sell-off", "R", "East Asia"),
    ("Nikkei drops 2.8% in Tokyo", "R", "East Asia"),
    ("Kospi hits lowest since 13 January", "C", "East Asia"),
    ("Foreigners sell 1.95 trillion won", "C", "East Asia"),
    ("Samsung closes at 170,700 won", "C", "East Asia"),
    ("SK Hynix closes at 1,030,000 won", "C", "East Asia"),
    ("S&P 500 closes down 0.25%", "C", "North America"),
    ("Court struck down earlier tariffs in Feb", "C", "North America"),
    ("62% of voters say tariffs hurt economy", "R", "North America"),
    ("Tariff hearing set for 25 January", "C", "North America"),
    ("Iowa blast used 68 barrels of explosive", "C", "North America"),
    ("EPA reads 0.0 lead after Iowa blast", "C", "North America"),
    ("Parade winds hit 30-40 mph, gusts 65", "C", "North America"),
    ("Core inflation runs at 3.3%", "C", "North America"),
    ("Vietnam faces 20%, or 35% if talks fail", "C", "Southeast Asia"),
    ("Indonesia, Malaysia, Thailand face 18%", "C", "Southeast Asia"),
    ("11 miners escape the flooded Bogor shaft", "C", "Southeast Asia"),
    ("Bogor shaft is 100 metres deep", "C", "Southeast Asia"),
    ("Bogor mine is illegal, not Antam-run", "R", "Southeast Asia"),
    ("Brazil Embraer jets face a 10% tariff", "C", "South America"),
    ("Cartagena siege lasted 17-18 hours", "C", "South America"),
    ("10 hostages freed in Cartagena on Tuesday", "C", "South America"),
    ("Cartagena flights diverted to Barranquilla", "C", "South America"),
    ("Cairo fire injures 21; 39 ambulances sent", "C", "Africa"),
    ("Cairo fire spreads to 27 vehicles", "C", "Africa"),
    ("6 women among 19 killed in Blue Nile", "R", "Africa"),
    ("Second Hamas security chief killed in 24 hours", "C", "Middle East"),
    ("1 killed in Karama strike, Gaza City", "C", "Middle East"),
    ("EU tariff capped at 15%", "C", "Europe"),
    ("Solomons gets $670m grants, $70m loans", "C", "Oceania"),
    ("China pact 'will not be renewed'", "R", "Oceania"),
    ("Shenzhou-24 docks at 11:56 Beijing time", "C", "Space"),
    ("Crew enters Tiangong at 06:35 GMT", "C", "Space"),
    ("Ali, 40, is a Pakistan Air Force pilot", "C", "Space"),
    ("China's 18th crewed spaceflight", "C", "Space"),
    ("Ali returns home aboard Shenzhou-23", "C", "Space"),
    ("India faces 17%, or 25% if talks fail", "C", "South Asia"),
]

# World-map pins 1-13: (lon, lat, label)
PINS = [
    (-77, 39, "Washington - Tariffs"),
    (127, 37.5, "Seoul - Kospi"),
    (98, 40, "Jiuquan - Shenzhou-24"),
    (31, 30, "Cairo - Tanker fire"),
    (-75, 10, "Cartagena - Hostages"),
    (107, -6.6, "Bogor - Gold mine"),
    (34, 31.5, "Gaza City - Strike"),
    (160, -9, "Honiara - Solomons pact"),
    (-91.5, 40.8, "Middletown, Iowa - Blast"),
    (-3.7, 40.4, "Madrid - Abrego Garcia"),
    (-74, 40.7, "New York - Macy's parade"),
    (34, 11.8, "Damazin - Blue Nile"),
    (139, 35, "Tokyo - Nikkei"),
]

# UTC timeline: 6 milestones.
TIMELINE = [
    ("00:08", "KOSPI SIDECAR TRIPS"),
    ("00:18", "SHENZHOU-24 LIFTS OFF"),
    ("06:30", "CARTAGENA RESCUE"),
    ("15:00", "IOWA BLAST GOES OFF"),
    ("17:00", "CAIRO FIRE ERUPTS"),
    ("20:00", "TARIFF PLAN UNVEILED"),
]

REGION_ORDER = ["North America", "South America", "Europe", "Middle East",
                "Africa", "East Asia", "Southeast Asia", "South Asia",
                "Oceania", "Space"]
REGION_SHORT = {"North America": "N. AMERICA", "South America": "S. AMERICA",
                "Europe": "EUROPE", "Middle East": "M. EAST",
                "Africa": "AFRICA", "East Asia": "E. ASIA",
                "Southeast Asia": "SE ASIA", "South Asia": "S. ASIA",
                "Oceania": "OCEANIA", "Space": "SPACE"}

# ---------------------------------------------------------------- scenes
def draw_hero_scene(draw, box, kind):
    x, y, w, h = box
    if kind == "tariffs":
        draw.rectangle([x, y, x + w, y + h], fill=(30, 58, 95))
        draw.rectangle([x, y + h - 26, x + w, y + h], fill=(20, 40, 70))
        cols = [(185, 28, 28), (217, 160, 20), (30, 120, 90), (220, 120, 30)]
        for i, c in enumerate(cols):
            cx = x + 14 + i * 74
            draw.rectangle([cx, y + h - 66, cx + 62, y + h - 26], fill=c,
                           outline=(255, 255, 255), width=1)
            draw.line([cx + 8, y + h - 66, cx + 54, y + h - 66],
                      fill=(255, 255, 255), width=2)
        draw.line([x + 20, y + 14, x + w - 20, y + 14], fill=(255, 255, 255),
                  width=2)
    elif kind == "kospi":
        draw.rectangle([x, y, x + w, y + h], fill=(40, 20, 22))
        pts = [(x + 12, y + 18), (x + 70, y + 30), (x + 130, y + 26),
               (x + 190, y + 52), (x + 250, y + 66), (x + w - 12, y + h - 16)]
        draw.line(pts, fill=(220, 60, 60), width=4, joint="curve")
        for px, py, ph in [(x + 40, y + 22, 26), (x + 110, y + 30, 34),
                           (x + 180, y + 48, 30), (x + 250, y + 62, 34)]:
            draw.rectangle([px, py, px + 16, py + ph], fill=(220, 60, 60))
    else:  # space
        draw.rectangle([x, y, x + w, y + h], fill=(12, 18, 48))
        for sx, sy in [(x + 20, y + 14), (x + 60, y + 30), (x + 120, y + 12),
                       (x + 180, y + 26), (x + 240, y + 14), (x + 280, y + 34),
                       (x + 90, y + 44), (x + 210, y + 48)]:
            draw.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
        draw.ellipse([x + w - 70, y + h - 34, x + w - 6, y + h + 22],
                     fill=(150, 120, 80))
        rx, ry = x + 40, y + h - 62
        draw.polygon([(rx + 14, ry), (rx + 26, ry + 26), (rx + 2, ry + 26)],
                     fill=(255, 255, 255))
        draw.rectangle([rx + 6, ry + 26, rx + 22, ry + 40], fill=(220, 220, 220))
        draw.polygon([(rx + 6, ry + 40), (rx + 22, ry + 40), (rx + 14, ry + 56)],
                     fill=(240, 160, 40))


def draw_card_scene(draw, box, colour, motif):
    x, y, w, h = box
    draw.rectangle([x, y, x + w, y + h], fill=colour)
    if motif == 0:  # blast lines
        for i in range(5):
            draw.line([x + w // 2, y + h - 6, x + 12 + i * 36, y + 6],
                      fill=(255, 220, 120), width=3)
    elif motif == 1:  # flame
        draw.polygon([(x + w // 2, y + 6), (x + w // 2 + 16, y + h - 8),
                      (x + w // 2 - 16, y + h - 8)], fill=(240, 180, 40))
    elif motif == 2:  # bars
        for i, bh in enumerate([14, 24, 18, 28]):
            draw.rectangle([x + 14 + i * 40, y + h - 8 - bh,
                            x + 40 + i * 40, y + h - 8], fill=(255, 255, 255))
    else:  # dots / stars
        for dx, dy in [(16, 10), (52, 22), (96, 12), (140, 24), (170, 10)]:
            draw.ellipse([x + dx, y + dy, x + dx + 6, y + dy + 6],
                         fill=(255, 255, 255))


# ---------------------------------------------------------------- layout
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 14  # margin

    # Masthead
    d.text((mx, 6), "THE WORLD IN NUMBERS", font=font(SERIF_B, 33), fill=INK)
    d.text((W - mx - 268, 16), "50 STORIES  •  10 REGIONS",
           font=font(SANS_B, 13), fill=RED)
    d.text((mx, 46), "Wednesday 25 November 2026  —  One page. "
                     "Every number that moved the world.",
           font=font(SANS, 12), fill=MUTED)
    d.line([mx, 62, W - mx, 62], fill=INK, width=2)

    # NUMBERS strip: 6 cells, big number above its label, never touching.
    sy, sh = 68, 44
    cw = (W - 2 * mx - 5 * 6) // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = mx + i * (cw + 6)
        d.rectangle([x, sy, x + cw, sy + sh], fill=STRIP_BG,
                    outline=INK, width=1)
        nf = font(SANS_B, 19)
        d.text((x + cw // 2 - d.textlength(num, font=nf) // 2, sy + 3),
               num, font=nf, fill=RED)
        lab = fit_block(d, label, font(SANS_B, 8), cw - 10, 2,
                        "numbers label %r" % label)
        ly = sy + 27
        for ln in lab:
            d.text((x + cw // 2 - d.textlength(ln, font=font(SANS_B, 8)) // 2,
                    ly), ln, font=font(SANS_B, 8), fill=INK)
            ly += 9

    # DATE CHECK, 2 lines.
    dy = 118
    d.rectangle([mx, dy, W - mx, dy + 24], fill=(26, 26, 26))
    fit_line(d, "DATE CHECK  —  WEDNESDAY, NOVEMBER 25, 2026",
             font(SANS_B, 11), W - 2 * mx - 16, "date check line 1")
    d.text((mx + 8, dy + 1), "DATE CHECK  —  WEDNESDAY, NOVEMBER 25, 2026",
           font=font(SANS_B, 11), fill=(255, 220, 120))
    d.text((mx + 8, dy + 13),
           "LEFT OUT: Huawei verdict (24 Nov)  •  PIF Tower attack (24 Nov)  •  "
           "Sudan strikes (24 Nov night)  •  Nvidia CEO return (23 Nov)",
           font=font(SANS, 8), fill=(255, 255, 255))

    # Heroes: 3 columns.
    hy, hh = 150, 252
    hw = (W - 2 * mx - 2 * 10) // 3
    for i, hero in enumerate(HEROES):
        x = mx + i * (hw + 10)
        d.rectangle([x, hy, x + hw, hy + hh], fill=CARD_BG,
                    outline=INK, width=1)
        scene = (x + 6, hy + 6, hw - 12, 104)
        draw_hero_scene(d, scene, hero["scene"])
        draw_badge(d, scene, hero["badge"], font(SANS_B, 20))
        d.text((x + 10, hy + 116), hero["tag"], font=font(SANS_B, 9),
               fill=RED)
        draw_chip(d, x + hw - 34, hy + 114, hero["cert"])
        head = fit_block(d, hero["headline"], font(SANS_B, 16), hw - 20, 3,
                         "hero headline")
        ty = hy + 132
        for ln in head:
            d.text((x + 10, ty), ln, font=font(SANS_B, 16), fill=INK)
            ty += 19
        deck = fit_block(d, hero["deck"], font(SANS, 10), hw - 20, 2,
                         "hero deck")
        ty += 2
        for ln in deck:
            d.text((x + 10, ty), ln, font=font(SANS, 10), fill=MUTED)
            ty += 13
        fit_line(d, hero["why"], font(SANS_B, 9), hw - 20, "hero why")
        d.text((x + 10, hy + hh - 16), hero["why"], font=font(SANS_B, 9),
               fill=BLUE)
    return img, d

def draw_map(d):
    mx, my, mw, mh = 14, 408, 602, 88
    d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_BG, outline=INK, width=1)

    def xy(lon, lat):
        return (mx + (lon + 180) / 360.0 * mw,
                my + (75 - lat) / 130.0 * mh)

    def poly(coords, label=None, lx=0, ly=0):
        d.polygon([xy(lo, la) for lo, la in coords], fill=LAND,
                  outline=(140, 160, 120))
        if label:
            d.text((mx + lx, my + ly), label, font=font(SANS_B, 7),
                   fill=MUTED)

    poly([(-168, 66), (-140, 70), (-95, 72), (-60, 60), (-55, 45),
          (-75, 25), (-95, 16), (-110, 22), (-125, 40), (-150, 60)],
         "N. AMERICA", 60, 12)
    poly([(-80, 10), (-60, 5), (-35, -5), (-40, -25), (-55, -35),
          (-70, -50), (-75, -20)], "S. AMERICA", 105, 62)
    poly([(-10, 70), (10, 70), (30, 65), (40, 55), (30, 40), (10, 38),
          (-5, 45)], "EUROPE", 255, 8)
    poly([(-18, 35), (10, 35), (35, 30), (50, 10), (40, -20), (20, -35),
          (12, -20), (-10, 0)], "AFRICA", 270, 34)
    poly([(-60, 70), (40, 70), (60, 75), (100, 75), (140, 70), (180, 65),
          (170, 40), (140, 20), (120, 5), (100, 10), (80, 5), (60, 20),
          (40, 40)], "ASIA", 380, 10)
    poly([(113, -12), (130, -12), (154, -25), (150, -38), (130, -38),
          (114, -30)], "OCEANIA", 500, 66)

    # Pins; Gaza (7) and New York (11) get leader-line offsets (too close
    # to Cairo / Washington to sit on their true spot).
    offsets = {7: (-16, -14), 11: (18, -10)}
    for i, (lon, lat, _label) in enumerate(PINS, start=1):
        px, py = xy(lon, lat)
        ox, oy = offsets.get(i, (0, 0))
        if (ox, oy) != (0, 0):
            d.line([px, py, px + ox, py + oy], fill=RED, width=1)
        cx, cy = px + ox, py + oy
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        num = str(i)
        d.text((cx - d.textlength(num, font=font(SANS_B, 9)) / 2, cy - 6),
               num, font=font(SANS_B, 9), fill=(255, 255, 255))

    d.text((628, 408), "WHERE IT HAPPENED — 13 PINS",
           font=font(SANS_B, 10), fill=INK)
    for j, (_lon, _lat, label) in enumerate(PINS):
        col = 0 if j < 7 else 1
        row = j if j < 7 else j - 7
        lx = 628 + col * 192
        ly = 426 + row * 11
        d.text((lx, ly), "%d. %s" % (j + 1, label), font=font(SANS, 9),
               fill=INK)


def draw_rest(img, d):
    mx = 14
    # 10 cards: 5 x 2.
    cy0, chh = 502, 110
    cw = (W - 2 * mx - 4 * 8) // 5
    for i, (badge, cert, head, deck, colour, _reg) in enumerate(CARDS):
        row, col = divmod(i, 5)
        x = mx + col * (cw + 8)
        y = cy0 + row * (chh + 4)
        d.rectangle([x, y, x + cw, y + chh], fill=CARD_BG,
                    outline=INK, width=1)
        scene = (x + 5, y + 5, cw - 10, 44)
        draw_card_scene(d, scene, colour, i % 4)
        draw_badge(d, scene, badge, font(SANS_B, 17))
        draw_chip(d, scene[0] + scene[2] - 30, scene[1] + 6, cert)
        hl = fit_block(d, head, font(SANS_B, 11), cw - 16, 2,
                       "card headline %d" % (i + 1))
        ty = y + 53
        for ln in hl:
            d.text((x + 8, ty), ln, font=font(SANS_B, 11), fill=INK)
            ty += 13
        dk = fit_block(d, deck, font(SANS, 9), cw - 16, 2,
                       "card deck %d" % (i + 1))
        ty += 1
        for ln in dk:
            d.text((x + 8, ty), ln, font=font(SANS, 9), fill=MUTED)
            ty += 11

    # UTC timeline strip.
    ty0, th = 732, 38
    d.rectangle([mx, ty0, mx + 64, ty0 + th], fill=DARK)
    d.text((mx + 6, ty0 + 5), "TIME-\nLINE", font=font(SANS_B, 9),
           fill=(255, 255, 255))
    d.text((mx + 6, ty0 + 24), "UTC", font=font(SANS_B, 9),
           fill=(255, 220, 120))
    tx = mx + 68
    tw = (W - mx - tx - 5 * 5) // 6
    for i, (t, ev) in enumerate(TIMELINE):
        x = tx + i * (tw + 5)
        d.rectangle([x, ty0, x + tw, ty0 + th], fill=(255, 255, 255),
                    outline=INK, width=1)
        d.text((x + 6, ty0 + 3), t, font=font(SANS_B, 11), fill=RED)
        evl = fit_block(d, ev, font(SANS_B, 8), tw - 12, 2,
                        "timeline %r" % ev)
        ey = ty0 + 18
        for ln in evl:
            d.text((x + 6, ey), ln, font=font(SANS_B, 8), fill=INK)
            ey += 9

    # ALSO grid: 37 items, 3 columns.
    ay = 776
    d.text((mx, ay), "ALSO IN THE NEWS — 37 MORE",
           font=font(SANS_B, 12), fill=INK)
    d.text((W - mx - 268, ay + 1), "C CONFIRMED  •  R REPORTED  •  CL CLAIM",
           font=font(SANS_B, 9), fill=MUTED)
    d.line([mx, ay + 16, W - mx, ay + 16], fill=INK, width=1)
    colw = (W - 2 * mx - 2 * 10) // 3
    for j, (text, cert, _reg) in enumerate(ALSO):
        col, row = divmod(j, 13)
        x = mx + col * (colw + 10)
        y = ay + 20 + row * 14
        item = "%d. %s" % (j + 1, text)
        fit_line(d, item, font(SANS, 9), colw - 34, "also %d" % (j + 1))
        d.text((x, y), item, font=font(SANS, 9), fill=INK)
        draw_chip(d, x + colw - 26, y, cert)

    # Region bar (computed from the data; must total 50).
    counts = {r: 0 for r in REGION_ORDER}
    for h in HEROES:
        counts[h["region"]] += 1
    for _b, _c, _h, _d, _col, reg in CARDS:
        counts[reg] += 1
    for _t, _c, reg in ALSO:
        counts[reg] += 1
    total = sum(counts.values())
    parts = ["%s %d" % (REGION_SHORT[r], counts[r]) for r in REGION_ORDER]
    bar = "REGIONS:  " + "  •  ".join(parts) + "   =   50 STORIES"
    by = 986
    d.rectangle([mx, by, W - mx, by + 16], fill=(232, 226, 208))
    fit_line(d, bar, font(SANS_B, 10), W - 2 * mx - 8, "region bar")
    d.text((mx + 4, by + 3), bar, font=font(SANS_B, 10), fill=INK)
    d.text((mx, 1006),
           "Sources: Reuters, AP, BBC, CNN, Xinhua, Korea Exchange, "
           "pm.gov.au. All stories dated 25 Nov 2026; R items were "
           "reported that day. HOW SURE: C confirmed  •  R reported  •  "
           "CL claim (unverified).",
           font=font(SANS, 8), fill=MUTED)
    return counts, total


def main():
    assert len(HEROES) == 3 and len(CARDS) == 10 and len(ALSO) == 37, \
        "story counts must be 3/10/37"
    assert len(PINS) == 13 and len(TIMELINE) == 6 and len(NUMBERS) == 6
    img, d = build()
    draw_map(d)
    counts, total = draw_rest(img, d)
    assert total == 50, "region total %d != 50: %s" % (total, counts)
    if ISSUES:
        print("OVERFLOW / LAYOUT ISSUES (%d):" % len(ISSUES))
        for it in ISSUES:
            print(" -", it)
        sys.exit(1)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    sha = hashlib.sha256(open(out, "rb").read()).hexdigest()
    assert size < 1024 * 1024, "entry.png %d bytes exceeds 1 MiB" % size
    print("stories: 3 heroes + 10 cards + 37 also = 50")
    print("regions:", counts, "total", total)
    print("entry.png: %d bytes, sha256 %s" % (size, sha))
    print("overflow issues: 0")


if __name__ == "__main__":
    main()
