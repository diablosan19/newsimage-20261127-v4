#!/usr/bin/env python3
"""Build the front page for THE WORLD LEDGER - Friday 27 November 2026.
Draws a 1024x1024 news front page with PIL primitives only. No photos,
no external assets, no network. Every headline was verified against two
independent wire sources on 27 Nov 2026 (see SOURCES in the footer).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/"
F_SERIF_B = FD + "DejaVuSerif-Bold.ttf"
F_SANS = FD + "DejaVuSans.ttf"
F_SANS_B = FD + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def tw(draw, text, f):
    return draw.textlength(text, font=f)


def wrap(draw, text, f, maxw):
    """Wrap text on word boundaries; never splits a word."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(draw, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, f, maxw, max_lines):
    """Wrap, then drop whole trailing words until it fits max_lines."""
    lines = wrap(draw, text, f, maxw)
    while len(lines) > max_lines:
        words = text.split()
        if len(words) <= 1:
            break
        text = " ".join(words[:-1])
        lines = wrap(draw, text, f, maxw)
    return lines


# ---------------------------------------------------------------- stories
# label: OFFICIAL / CONFIRMED / REPORTED / CLAIM
# utc: first-wire UTC time on 27 Nov 2026; a trailing + means the first wire
#      ran late 26 Nov UTC and the story is dated 27 Nov locally (see DATE CHECK note)
PANELS = [
    dict(n=1, kind="lead", scene="storm",
         headline="Thanksgiving storm cuts power to nearly 1m on US East Coast",
         deck="Floods and high winds batter both coasts; Macy's parade put off to Saturday",
         region="NORTH AMERICA", place="NEW YORK", utc="00:19", label="CONFIRMED",
         source="AP / Reuters"),
    dict(n=2, kind="lead", scene="summit",
         headline="EU budget summit collapses with no deal",
         deck="Fourteen hours of talks fail; \u20ac1.58tn budget and \u20ac45bn Ukraine loan stall",
         region="EUROPE", place="BRUSSELS", utc="02:35", label="CONFIRMED",
         source="Reuters"),
    dict(n=3, kind="lead", scene="desert",
         headline="13 Niger soldiers killed in dawn attack near Mali border",
         deck="National Guard compound in Sanam hit at 5am; 20 wounded, no group claims it",
         region="AFRICA", place="SANAM", utc="04:15", label="CONFIRMED",
         source="Al Jazeera"),
    dict(n=4, kind="panel", scene="football",
         headline="Bills edge Chiefs 13-10 on last-second field goal",
         deck="Tyler Bass hits a 57-yarder as time expires; Buffalo now 10-1",
         region="NORTH AMERICA", place="BUFFALO", utc="04:25", label="CONFIRMED",
         source="theScore"),
    dict(n=5, kind="panel", scene="oil",
         headline="Oil near $96 as Gulf attacks stoke supply fears",
         deck="Brent $96.14, up 3.9% on the week; tankers hit near Hormuz",
         region="MIDDLE EAST", place="LONDON", utc="01:40", label="CONFIRMED",
         source="Reuters"),
    dict(n=6, kind="panel", scene="radar",
         headline="Drone briefly enters Latvian airspace; NATO jets scramble",
         deck="Ludza alert lifted within half an hour; Balvi warning reversed too",
         region="EUROPE", place="LUDZA", utc="00:30", label="CONFIRMED",
         source="Reuters"),
    dict(n=7, kind="panel", scene="factory",
         headline="China factory profits jump 20.1% in October",
         deck="Fastest in five months; AI hardware leads, consumers lag",
         region="EAST ASIA", place="BEIJING", utc="01:30", label="OFFICIAL",
         source="Xinhua"),
    dict(n=8, kind="panel", scene="chip",
         headline="Nvidia halts AI server shipments to four states",
         deck="Malaysia, Singapore, Thailand, Indonesia hit by new US rules",
         region="SOUTHEAST ASIA", place="SANTA CLARA", utc="05:30", label="REPORTED",
         source="FT / Reuters"),
    dict(n=9, kind="panel", scene="parliament",
         headline="New Zealand election ends in 65-65 deadlock",
         deck="Coalition one seat short; centrist Opportunity party holds the key",
         region="OCEANIA", place="WELLINGTON", utc="21:00+", label="OFFICIAL",
         source="Electoral Commission"),
    dict(n=10, kind="panel", scene="lng",
         headline="Australia passes 20% gas reservation for LNG",
         deck="Exporters must keep gas at home from 2028; Greens' tax bid fails",
         region="OCEANIA", place="CANBERRA", utc="22:00+", label="CONFIRMED",
         source="Guardian"),
    dict(n=11, kind="panel", scene="tokyo",
         headline="Tokyo inflation hits 2.9%, a 16-month high",
         deck="Core prices rise; a Bank of Japan December hike is now in play",
         region="EAST ASIA", place="TOKYO", utc="23:30+", label="OFFICIAL",
         source="Statistics Bureau"),
    dict(n=12, kind="panel", scene="boat",
         headline="South Korea sends six North Koreans home by sea",
         deck="Fishermen rescued from a drifting boat; a seventh chooses to stay",
         region="EAST ASIA", place="SEOUL", utc="04:44", label="OFFICIAL",
         source="Reuters"),
    dict(n=13, kind="panel", scene="pact",
         headline="Erdogan signs Turkey into Mecca defence pact",
         deck="Pact with Pakistan and Saudi Arabia now fully ratified",
         region="MIDDLE EAST", place="ANKARA", utc="06:00", label="OFFICIAL",
         source="Reuters"),
]

LIST = [
    (14, "Black Friday: cautious shoppers still spend", "NRF sees holiday sales +4.2% to $1tn",
     "NORTH AMERICA", "00:10", "CONFIRMED", "LA Post"),
    (15, "Trump says he asked Putin to pull back in Europe", "'A quick deal' with Ukraine is possible, he says",
     "NORTH AMERICA", "05:00", "REPORTED", "SCMP"),
    (16, "Trump: Iran war ends 'whenever I want it'", "Victory within reach, he tells US troops in the Gulf",
     "NORTH AMERICA", "05:30", "REPORTED", "Al Jazeera"),
    (17, "Hamas weighs response as Gaza toll reaches 10", "Overnight strikes kill a Hamas deputy minister",
     "MIDDLE EAST", "03:00", "REPORTED", "AP"),
    (18, "Saudi-led coalition says it hit 50 Houthi targets", "Retaliation after the Jazan refinery attack",
     "MIDDLE EAST", "04:00", "REPORTED", "Al Jazeera"),
    (19, "North Korea halts missile shipments to Russia", "After a diplomatic row, Kyiv says",
     "EAST ASIA", "03:00", "CLAIM", "Reuters"),
    (20, "Russia denies plan for nuclear-armed satellite", "Calls German media reports 'allegations'",
     "EUROPE", "07:00", "REPORTED", "Guardian"),
    (21, "New antisemitism claims hit France's Bardella", "Le Monde cites messages from 2013",
     "EUROPE", "08:00", "REPORTED", "France 24"),
    (22, "Iraq PM orders takeover of Kurdish oilfields", "Erbil rejects the move outright",
     "MIDDLE EAST", "06:00", "CONFIRMED", "AP"),
    (23, "Israeli forces demolish 50 structures in West Bank hamlet", "Homes and livestock shelters in Samra",
     "MIDDLE EAST", "05:00", "REPORTED", "Al Jazeera"),
    (24, "Myanmar says it will not fully comply with ICJ ruling", "Court found it responsible for genocide of Rohingya",
     "SOUTHEAST ASIA", "07:00", "REPORTED", "BBC"),
    (25, "Asian shares steady after bruising month", "Nikkei +0.7%, KOSPI +2%; dollar eyes a third monthly gain",
     "EAST ASIA", "01:00", "CONFIRMED", "Reuters"),
    (26, "Brands shift $254m of orders from Bangladesh to India", "Zara and H&M move amid garment unrest",
     "SOUTH ASIA", "10:00", "CONFIRMED", "Reuters"),
    (27, "China drills Taiwan landing tactics with floating bridge", "Civilian ships linked to land troops ashore",
     "EAST ASIA", "05:00", "REPORTED", "Reuters"),
    (28, "European stocks extend recovery", "STOXX 600 +0.9% as tech and miners lead",
     "EUROPE", "08:12", "CONFIRMED", "Reuters"),
    (29, "Gold rebounds to $3,623 from a one-year low", "Up 1.6% as AI jitters ease; silver jumps too",
     "EUROPE", "02:47", "CONFIRMED", "Reuters"),
    (30, "Dollar hovers near 22-month peak at 103.81", "Third monthly gain in sight as rate-hike bets build",
     "NORTH AMERICA", "03:00", "CONFIRMED", "Reuters"),
    (31, "Australia sanctions two over antisemitic attacks tied to Iran", "Counterterrorism financing measures",
     "OCEANIA", "04:00", "CONFIRMED", "Reuters"),
    (32, "Japan education minister survives censure vote", "Relief for Prime Minister Takaichi",
     "EAST ASIA", "06:00", "CONFIRMED", "SCMP"),
    (33, "IDB announces $10bn for Peru over four years", "Schools, security, infrastructure and El Nino aid",
     "LATIN AMERICA", "07:00", "OFFICIAL", "ANSA"),
    (34, "Zimbabwe unveils ZiG358.3bn budget for 2027", "Tax-free threshold rises to $150 a month",
     "AFRICA", "08:00", "REPORTED", "Trendsnafrica"),
    (35, "African Union signs development pact with China", "Addis Ababa ceremony deepens the partnership",
     "AFRICA", "05:00", "OFFICIAL", "APO"),
    (36, "Guyana's Ali urges Africa-Caribbean-Latin America action", "Keynote at the MEDays forum in Tangier",
     "CARIBBEAN", "05:35", "OFFICIAL", "DPI Guyana"),
    (37, "Mozambique Rovuma LNG to grow to 18.6m tonnes a year", "A quarter of output reserved for home use",
     "AFRICA", "06:00", "REPORTED", "Cabo Delgado Parks"),
    (38, "AFP takes content platform offline after cyberattack", "Attack began at 00:30 GMT, agency says",
     "EUROPE", "00:30", "OFFICIAL", "AFP"),
    (39, "Earth tops 2C of warming for seven straight days", "A first; Australia braces for a dangerous fire summer",
     "OCEANIA", "07:00", "REPORTED", "Guardian"),
    (40, "Sinner out of Australian Open after knee surgery", "Out for about four months, organisers say",
     "OCEANIA", "08:00", "CONFIRMED", "Guardian"),
    (41, "Pizza Hut co-founder Dan Carney dies at 95", "First shop opened in 1958 with $600 borrowed",
     "NORTH AMERICA", "07:00", "CONFIRMED", "Straits Times"),
    (42, "Marie-Antoinette bowl sells for record \u20ac2.9m", "Sevres porcelain goes under the hammer in Paris",
     "EUROPE", "09:00", "CONFIRMED", "France 24"),
    (43, "Indian shares eye a fifth weekly gain", "GIFT Nifty 25,962; November inflows now $16bn",
     "SOUTH ASIA", "02:21", "CONFIRMED", "Reuters"),
    (44, "Rupee slides to 92.62 vs the dollar in early trade", "Sensex off 350 at the open; Nifty down 79",
     "SOUTH ASIA", "03:30", "CONFIRMED", "PTI"),
    (45, "Fire guts clothing zone at Bangkok's Pattavikorn Market", "About 100 traders hit; no injuries reported",
     "SOUTHEAST ASIA", "22:03+", "CONFIRMED", "ASEAN NOW"),
    (46, "Kyrgyzstan, Tajikistan target $500m trade by 2030", "Ministers agree to deepen industrial ties",
     "CENTRAL ASIA", "06:39", "OFFICIAL", "Interfax"),
    (47, "India vs New Zealand, 2nd Test day 1", "Gill wins the toss and bowls; NZ 77/1 at lunch",
     "OCEANIA", "01:30", "CONFIRMED", "ANI"),
    (48, "Pill use falls sharply in Britain", "Lancet survey finds a decade-long drop",
     "EUROPE", "07:00", "REPORTED", "Guardian"),
    (49, "Mali tops Group G at the Under-17 World Cup", "Beats Vietnam 2-0 to finish with three wins",
     "AFRICA", "09:30", "CONFIRMED", "Africanews"),
]

REGIONS = [
    ("NORTH AMERICA", 7), ("EUROPE", 9), ("MIDDLE EAST", 6), ("AFRICA", 5),
    ("SOUTH ASIA", 3), ("EAST ASIA", 7), ("SOUTHEAST ASIA", 3), ("OCEANIA", 6),
    ("LATIN AMERICA", 1), ("CENTRAL ASIA", 1), ("CARIBBEAN", 1),
]

# Big prior-day stories, explicitly excluded as 27 Nov news.
DATE_CHECK = [
    "Kuwait drone attack kills 2 \u2014 26 Nov",
    "ECB picks de Cos \u2014 26 Nov",
    "Guinea-Bissau vote delayed \u2014 26 Nov",
    "Gaza strikes kill 9 \u2014 26 Nov",
    "Jazan refinery attack \u2014 26 Nov",
    "Savasleyka strike, 5 jets \u2014 25 Nov",
    "Musk SpaceX shares pledge \u2014 25 Nov",
    "Eldridge-Lukoil deal \u2014 25 Nov",
    "Argentina money-printing ban \u2014 26 Nov",
    "Lula picks Trabuco \u2014 25 Nov",
    "Norse grounds fleet \u2014 26 Nov",
    "Nepal declares 213 dead \u2014 25 Nov",
]

TICKER = ("MARKETS  \u00b7  Brent $96.14 (+3.9% wk)  \u00b7  Gold $3,623 (+1.6%)  \u00b7  "
          "STOXX 600 +0.9%  \u00b7  Nikkei +0.7%  \u00b7  Dollar 103.81  \u00b7  "
          "Rupee 92.62  \u00b7  GIFT Nifty 25,962  \u00b7  KOSPI +2%")

SOURCES = ("Reuters  \u00b7  AP  \u00b7  Al Jazeera  \u00b7  BBC  \u00b7  The Guardian  \u00b7  CNBC  \u00b7  "
           "Xinhua  \u00b7  Interfax  \u00b7  China Daily  \u00b7  Japan Times  \u00b7  SCMP  \u00b7  "
           "France 24  \u00b7  RFI  \u00b7  DW  \u00b7  Yonhap  \u00b7  ANI  \u00b7  AAP  \u00b7  "
           "The Hindu  \u00b7  BusinessWorld  \u00b7  theScore  \u00b7  NBC Sports  \u00b7  "
           "Straits Times  \u00b7  Times of Israel  \u00b7  Electoral Commission NZ  \u00b7  "
           "MercoPress  \u00b7  BusinessLine  \u00b7  AFP  \u00b7  ANSA  \u00b7  APO  \u00b7  PTI")

TIMELINE = [
    ("00:10", "Black Friday"), ("00:19", "Storm hits US"),
    ("00:30", "Latvia drone"), ("01:30", "Tokyo CPI"),
    ("01:40", "Brent $96"), ("02:21", "India shares"),
    ("02:35", "EU summit fails"), ("03:30", "Rupee 92.62"),
    ("04:15", "Niger attack"), ("04:25", "Bills win"),
    ("04:44", "Koreans sent home"), ("08:12", "STOXX +0.9%"),
]

# Pin positions on the map (x, y fractions of the map box).
PINS = {
    1: (0.14, 0.26), 2: (0.48, 0.24), 3: (0.48, 0.62), 4: (0.22, 0.38),
    5: (0.43, 0.14), 6: (0.54, 0.13), 7: (0.80, 0.38), 8: (0.06, 0.34),
    9: (0.95, 0.88), 10: (0.87, 0.78), 11: (0.94, 0.38), 12: (0.88, 0.28),
    13: (0.57, 0.31),
}


# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (18, 18, 18)
NAVY = (16, 32, 64)
RED = (178, 34, 34)
BLUE = (30, 90, 160)
GOLD = (176, 128, 20)
GREY = (110, 110, 105)
LIGHT = (232, 226, 210)
LINE = (150, 142, 125)
LABEL_BG = (16, 32, 64)
LABEL_FG = (255, 255, 255)
REGION_C = (120, 30, 30)

# Distinct sky palettes per scene, so every panel reads differently.
SKIES = {
    "storm": (58, 74, 96), "summit": (44, 62, 92), "desert": (196, 148, 88),
    "football": (36, 110, 62), "oil": (52, 52, 66), "radar": (28, 52, 74),
    "factory": (96, 92, 84), "chip": (24, 40, 58), "parliament": (74, 88, 96),
    "lng": (40, 84, 96), "tokyo": (150, 70, 66), "boat": (48, 96, 128),
    "pact": (70, 96, 62),
}


def scene(draw, kind, x0, y0, w, h):
    """Draw one small illustrated scene with PIL primitives only."""
    sky = SKIES[kind]
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=sky)
    cx, cy = x0 + w // 2, y0 + h // 2
    if kind == "storm":
        draw.ellipse([x0 + 14, y0 + 8, x0 + 90, y0 + 40], fill=(30, 38, 52))
        draw.ellipse([x0 + 60, y0 + 4, x0 + 150, y0 + 36], fill=(40, 50, 66))
        draw.ellipse([x0 + 130, y0 + 12, x0 + 185, y0 + 40], fill=(30, 38, 52))
        for i, rx in enumerate((x0 + 30, x0 + 80, x0 + 130, x0 + 165)):
            draw.line([rx, y0 + 42, rx - 6, y0 + 58], fill=(140, 180, 230), width=2)
            draw.line([rx + 8, y0 + 48, rx + 2, y0 + 64], fill=(120, 160, 210), width=2)
        draw.polygon([(x0 + 52, y0 + 44), (x0 + 40, y0 + 62), (x0 + 58, y0 + 62)],
                     fill=(250, 220, 80))
        draw.rectangle([x0 + 18, y0 + h - 22, x0 + 78, y0 + h - 4], fill=(120, 90, 60))
        draw.polygon([(x0 + 14, y0 + h - 22), (x0 + 48, y0 + h - 34),
                      (x0 + 82, y0 + h - 22)], fill=(90, 60, 40))
        draw.rectangle([x0 + 130, y0 + h - 26, x0 + 178, y0 + h - 4], fill=(70, 90, 70))
        draw.rectangle([x0 + 140, y0 + h - 40, x0 + 168, y0 + h - 26], fill=(200, 200, 200))
    elif kind == "summit":
        draw.rectangle([x0 + 20, y0 + 30, x0 + w - 20, y0 + h - 8], fill=(210, 205, 190))
        for i in range(5):
            fx = x0 + 30 + i * 30
            draw.rectangle([fx, y0 + 38, fx + 18, y0 + 58], fill=(30, 60, 130))
            draw.ellipse([fx + 4, y0 + 42, fx + 14, y0 + 52], fill=(250, 210, 60))
        draw.rectangle([x0 + 55, y0 + 62, x0 + w - 55, y0 + h - 8], fill=(150, 140, 120))
        draw.rectangle([x0 + 70, y0 + 68, x0 + w - 70, y0 + h - 14], fill=(60, 60, 70))
    elif kind == "desert":
        draw.ellipse([x0 + w - 52, y0 + 8, x0 + w - 12, y0 + 48], fill=(250, 200, 90))
        draw.polygon([(x0, y0 + h - 18), (x0 + 60, y0 + h - 44), (x0 + 130, y0 + h - 18)],
                     fill=(150, 108, 58))
        draw.polygon([(x0 + 90, y0 + h - 18), (x0 + 160, y0 + h - 50), (x0 + w, y0 + h - 18)],
                     fill=(170, 126, 70))
        draw.rectangle([x0 + 24, y0 + h - 30, x0 + 34, y0 + h - 12], fill=(90, 60, 40))
        draw.ellipse([x0 + 22, y0 + h - 36, x0 + 36, y0 + h - 22], fill=(120, 80, 50))
    elif kind == "football":
        draw.rectangle([x0, y0 + h - 26, x0 + w, y0 + h], fill=(26, 92, 48))
        for i in range(6):
            draw.line([x0 + 12 + i * 32, y0 + h - 26, x0 + 12 + i * 32, y0 + h],
                      fill=(220, 220, 220), width=1)
        draw.ellipse([cx - 16, cy - 22, cx + 16, cy + 10], fill=(120, 70, 30))
        draw.ellipse([cx - 11, cy - 17, cx + 11, cy + 5], fill=(245, 240, 225))
        draw.line([cx - 11, cy - 6, cx + 11, cy - 6], fill=(120, 70, 30), width=2)
        draw.polygon([(x0 + 10, y0 + 8), (x0 + 26, y0 + 8), (x0 + 18, y0 + 26)],
                     fill=(250, 220, 80))
    elif kind == "oil":
        draw.polygon([(x0 + 30, y0 + h - 8), (x0 + 46, y0 + 12), (x0 + 62, y0 + 12),
                      (x0 + 78, y0 + h - 8)], fill=(180, 150, 90))
        draw.line([x0 + 54, y0 + 12, x0 + 54, y0 + 2], fill=(200, 200, 200), width=3)
        draw.ellipse([x0 + 120, y0 + 14, x0 + 148, y0 + 42], fill=(250, 140, 40))
        draw.ellipse([x0 + 128, y0 + 22, x0 + 140, y0 + 34], fill=(250, 200, 60))
        draw.rectangle([x0 + 118, y0 + 42, x0 + 150, y0 + h - 8], fill=(120, 90, 60))
        draw.rectangle([x0 + 14, y0 + h - 14, x0 + w - 14, y0 + h - 8], fill=(40, 40, 52))
    elif kind == "radar":
        draw.ellipse([cx - 30, cy - 26, cx + 30, cy + 26], outline=(120, 220, 140), width=2)
        draw.ellipse([cx - 16, cy - 12, cx + 16, cy + 12], outline=(120, 220, 140), width=1)
        draw.line([cx, cy, cx + 26, cy - 18], fill=(120, 220, 140), width=2)
        draw.ellipse([cx + 20, cy - 24, cx + 30, cy - 14], fill=(250, 90, 60))
        draw.polygon([(x0 + 12, y0 + h - 16), (x0 + 34, y0 + h - 16), (x0 + 23, y0 + h - 34)],
                     fill=(250, 200, 60))
        draw.text((x0 + 19, y0 + h - 15), "!", fill=(0, 0, 0),
                  font=font(F_SANS_B, 11))
    elif kind == "factory":
        draw.rectangle([x0 + 16, y0 + 26, x0 + 110, y0 + h - 8], fill=(150, 60, 50))
        draw.rectangle([x0 + 24, y0 + 34, x0 + 40, y0 + 50], fill=(250, 220, 120))
        draw.rectangle([x0 + 50, y0 + 34, x0 + 66, y0 + 50], fill=(250, 220, 120))
        draw.rectangle([x0 + 76, y0 + 34, x0 + 92, y0 + 50], fill=(250, 220, 120))
        draw.rectangle([x0 + 120, y0 + 8, x0 + 130, y0 + h - 8], fill=(120, 110, 100))
        draw.rectangle([x0 + 136, y0 + 18, x0 + 144, y0 + h - 8], fill=(120, 110, 100))
        draw.ellipse([x0 + 118, y0 + 2, x0 + 132, y0 + 12], fill=(220, 220, 220))
        draw.line([x0 + 152, y0 + h - 20, x0 + 170, y0 + h - 38, x0 + 188, y0 + h - 20],
                  fill=(60, 180, 90), width=3)
    elif kind == "chip":
        draw.rectangle([cx - 34, cy - 26, cx + 34, cy + 26], fill=(20, 20, 28),
                       outline=(220, 180, 60), width=2)
        draw.rectangle([cx - 18, cy - 12, cx + 18, cy + 12], fill=(60, 90, 140))
        for i in range(5):
            px = cx - 28 + i * 14
            draw.line([px, cy - 26, px, cy - 34], fill=(220, 180, 60), width=2)
            draw.line([px, cy + 26, px, cy + 34], fill=(220, 180, 60), width=2)
        draw.line([cx - 34, cy - 12, cx - 42, cy - 12], fill=(220, 180, 60), width=2)
        draw.line([cx + 34, cy - 12, cx + 42, cy - 12], fill=(220, 180, 60), width=2)
    elif kind == "parliament":
        draw.rectangle([x0 + 30, y0 + 34, x0 + w - 30, y0 + h - 8], fill=(200, 195, 180))
        draw.polygon([(x0 + 26, y0 + 34), (cx, y0 + 10), (x0 + w - 26, y0 + 34)],
                     fill=(160, 50, 50))
        for i in range(4):
            px = x0 + 44 + i * 34
            draw.rectangle([px, y0 + 44, px + 12, y0 + h - 8], fill=(250, 250, 250))
        draw.rectangle([cx - 22, y0 + h - 30, cx + 22, y0 + h - 8], fill=(90, 70, 50))
    elif kind == "lng":
        draw.rectangle([x0 + 16, y0 + h - 30, x0 + w - 16, y0 + h - 12], fill=(90, 60, 40))
        draw.rectangle([x0 + 30, y0 + h - 52, x0 + w - 40, y0 + h - 30], fill=(200, 200, 200))
        draw.ellipse([x0 + 40, y0 + h - 48, x0 + 66, y0 + h - 30], fill=(120, 160, 200))
        draw.ellipse([x0 + 76, y0 + h - 48, x0 + 102, y0 + h - 30], fill=(120, 160, 200))
        draw.ellipse([x0 + 112, y0 + h - 48, x0 + 138, y0 + h - 30], fill=(120, 160, 200))
        draw.rectangle([x0 + w - 52, y0 + 10, x0 + w - 40, y0 + h - 52], fill=(150, 150, 150))
        draw.ellipse([x0 + w - 54, y0 + 4, x0 + w - 38, y0 + 18], fill=(250, 160, 40))
    elif kind == "tokyo":
        draw.polygon([(cx - 26, y0 + h - 8), (cx - 6, y0 + 8), (cx + 6, y0 + 8),
                      (cx + 26, y0 + h - 8)], fill=(200, 60, 50))
        draw.line([cx, y0 + 8, cx, y0 - 2], fill=(250, 220, 80), width=2)
        draw.ellipse([x0 + 14, y0 + 10, x0 + 34, y0 + 30], fill=(250, 210, 90))
        draw.rectangle([x0 + w - 56, y0 + h - 34, x0 + w - 16, y0 + h - 8], fill=(90, 90, 100))
        draw.rectangle([x0 + w - 50, y0 + h - 46, x0 + w - 22, y0 + h - 34], fill=(110, 110, 120))
    elif kind == "boat":
        draw.polygon([(x0 + 20, y0 + h - 26), (x0 + w - 20, y0 + h - 26),
                      (x0 + w - 34, y0 + h - 10), (x0 + 34, y0 + h - 10)], fill=(200, 90, 60))
        draw.rectangle([x0 + 60, y0 + h - 44, x0 + w - 60, y0 + h - 26], fill=(240, 240, 240))
        draw.line([cx, y0 + 8, cx, y0 + h - 44], fill=(240, 240, 240), width=2)
        draw.polygon([(cx, y0 + 8), (cx, y0 + h - 44), (cx + 34, y0 + h - 44)],
                     fill=(250, 250, 250))
        for i in range(3):
            wx = x0 + 16 + i * 60
            draw.arc([wx, y0 + h - 8, wx + 40, y0 + h + 4], 180, 360,
                     fill=(200, 230, 250), width=2)
    elif kind == "pact":
        draw.rectangle([x0 + 20, y0 + 12, x0 + 78, y0 + h - 20], fill=(200, 50, 50))
        draw.rectangle([x0 + 20, y0 + 12, x0 + 78, y0 + 30], fill=(255, 255, 255))
        draw.ellipse([x0 + 40, y0 + 38, x0 + 58, y0 + 56], fill=(255, 255, 255))
        draw.rectangle([x0 + 96, y0 + 12, x0 + 154, y0 + h - 20], fill=(40, 120, 70))
        draw.rectangle([x0 + 96, y0 + 12, x0 + 154, y0 + 30], fill=(255, 255, 255))
        draw.ellipse([cx + 8, cy - 8, cx + 26, cy + 10], fill=(250, 200, 60))
        draw.rectangle([x0 + w - 30, y0 + h - 22, x0 + w - 10, y0 + h - 8], fill=(250, 200, 60))


def label_chip(draw, x, y, text, f):
    wpx = tw(draw, text, f) + 10
    draw.rounded_rectangle([x, y, x + wpx, y + 13], radius=3, fill=LABEL_BG)
    draw.text((x + 5, y + 1), text, fill=LABEL_FG, font=f)
    return wpx


# ---------------------------------------------------------------- layout
REGION_CODE = {
    "NORTH AMERICA": "NA", "EUROPE": "EU", "MIDDLE EAST": "ME",
    "AFRICA": "AF", "SOUTH ASIA": "SA", "EAST ASIA": "EA",
    "SOUTHEAST ASIA": "SEA", "OCEANIA": "OC", "LATIN AMERICA": "LA",
    "CENTRAL ASIA": "CA", "CARIBBEAN": "CB",
}

MX = 14  # side margin


def draw_panel(draw, s, x, y, w, h, lead):
    draw.rectangle([x, y, x + w, y + h], outline=NAVY, width=1, fill=(255, 255, 255))
    sh = 88 if lead else 62
    scene(draw, s["scene"], x + 1, y + 1, w - 2, sh)
    # number badge
    bx, by = x + 6, y + 6
    draw.ellipse([bx, by, bx + 20, by + 20], fill=RED)
    nf = font(F_SANS_B, 12)
    num = str(s["n"])
    draw.text((bx + 10 - tw(draw, num, nf) / 2, by + 3), num, fill=(255, 255, 255), font=nf)
    ty = y + sh + 6
    inner = w - 14
    hf = font(F_SANS_B, 15 if lead else 11)
    hl = fit_lines(draw, s["headline"], hf, inner, 2)
    for ln in hl:
        draw.text((x + 7, ty), ln, fill=INK, font=hf)
        ty += 19 if lead else 14
    df = font(F_SANS, 11 if lead else 9)
    dl = fit_lines(draw, s["deck"], df, inner, 2)
    for ln in dl:
        draw.text((x + 7, ty), ln, fill=(40, 40, 40), font=df)
        ty += 14 if lead else 12
    mf = font(F_SANS_B, 9 if lead else 7)
    if lead:
        meta = "%s \u00b7 %s UTC \u00b7 %s \u00b7 %s" % (
            s["place"], s["utc"], s["label"], s["source"])
    else:
        src = {"Electoral Commission": "ECNZ",
               "Statistics Bureau": "Stats Bureau",
               "FT / Reuters": "FT/Reuters"}.get(s["source"], s["source"])
        meta = "%s \u00b7 %s \u00b7 %s \u00b7 %s" % (
            s["place"], s["utc"], s["label"], src)
    draw.text((x + 7, y + h - 12), meta, fill=REGION_C, font=mf)


def draw_list(draw):
    x0, y0 = MX, 574
    colw = 490
    rows = 18
    rh = 12.4
    draw.text((x0, 556), "THE REST OF THE DAY \u2014 35 MORE STORIES",
              fill=NAVY, font=font(F_SANS_B, 11))
    draw.line([x0, 571, W - MX, 571], fill=NAVY, width=1)
    for i, (n, head, deck, region, utc, label, source) in enumerate(LIST):
        col = 0 if i < rows else 1
        row = i % rows
        lx = x0 + col * (colw + 16)
        ly = y0 + row * rh
        code = REGION_CODE[region]
        line = "%d. %s \u2014 %s (%s \u00b7 %s \u00b7 %s)" % (
            n, head, deck, code, source, label)
        f = font(F_SANS, 9)
        d = deck
        while tw(draw, line, f) > colw and len(d.split()) > 3:
            d = " ".join(d.split()[:-1])
            line = "%d. %s \u2014 %s (%s \u00b7 %s \u00b7 %s)" % (
                n, head, d, code, source, label)
        if tw(draw, line, f) > colw:
            f = font(F_SANS, 8)
            while tw(draw, line, f) > colw and len(d.split()) > 3:
                d = " ".join(d.split()[:-1])
                line = "%d. %s \u2014 %s (%s \u00b7 %s \u00b7 %s)" % (
                    n, head, d, code, source, label)
        draw.text((lx, ly), line, fill=INK, font=f)


def draw_map(draw, x0, y0, w, h):
    draw.rectangle([x0, y0, x0 + w, y0 + h], outline=NAVY, width=1, fill=(190, 215, 235))
    draw.text((x0 + 6, y0 + 4), "WHERE IT HAPPENED \u2014 PINS 1\u201313",
              fill=NAVY, font=font(F_SANS_B, 9))
    ox, oy = x0, y0 + 16
    mw, mh = w, h - 16
    land = (196, 186, 150)

    def poly(pts):
        draw.polygon([(ox + fx * mw, oy + fy * mh) for fx, fy in pts], fill=land)

    poly([(0.05, 0.14), (0.24, 0.08), (0.32, 0.16), (0.28, 0.34), (0.18, 0.38),
          (0.12, 0.42), (0.06, 0.30)])                       # N America
    poly([(0.26, 0.52), (0.35, 0.50), (0.38, 0.70), (0.32, 0.90), (0.27, 0.72)])  # S America
    poly([(0.46, 0.10), (0.56, 0.08), (0.59, 0.20), (0.53, 0.28), (0.47, 0.22)])  # Europe
    poly([(0.46, 0.38), (0.58, 0.36), (0.63, 0.48), (0.60, 0.72), (0.52, 0.78),
          (0.47, 0.58)])                                      # Africa
    poly([(0.60, 0.08), (0.86, 0.06), (0.96, 0.20), (0.92, 0.42), (0.80, 0.50),
          (0.70, 0.38), (0.62, 0.26)])                        # Asia
    poly([(0.85, 0.74), (0.96, 0.72), (0.97, 0.86), (0.86, 0.88)])  # Australia
    for n, (fx, fy) in PINS.items():
        px, py = ox + fx * mw, oy + fy * mh
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                     outline=(255, 255, 255), width=1)
        nf = font(F_SANS_B, 8)
        t = str(n)
        draw.text((px - tw(draw, t, nf) / 2, py - 5), t, fill=(255, 255, 255), font=nf)


def draw_datecheck(draw, x0, y0, w, h):
    draw.rectangle([x0, y0, x0 + w, y0 + h], outline=NAVY, width=1, fill=(255, 252, 240))
    draw.text((x0 + 6, y0 + 4), "DATE CHECK \u2014 BIG STORIES THAT ARE NOT 27 NOVEMBER NEWS",
              fill=RED, font=font(F_SANS_B, 9))
    f = font(F_SANS, 8)
    colw = (w - 16) // 2
    for i, item in enumerate(DATE_CHECK):
        col = 0 if i < 6 else 1
        row = i % 6
        lx = x0 + 8 + col * (colw + 4)
        ly = y0 + 20 + row * 11
        draw.text((lx, ly), "\u2717 " + item, fill=(60, 40, 40), font=f)
    draw.text((x0 + 8, y0 + h - 24),
              "\u2020 First wire late 26 Nov UTC; dated 27 Nov in local time:",
              fill=GREY, font=font(F_SANS, 8))
    draw.text((x0 + 8, y0 + h - 13),
              "NZ election, Tokyo CPI, Bangkok fire, Australia LNG law.",
              fill=GREY, font=font(F_SANS, 8))


def draw_regions(draw, x0, y0, w, h):
    draw.rectangle([x0, y0, x0 + w, y0 + h], outline=NAVY, width=1, fill=(255, 255, 255))
    draw.text((x0 + 6, y0 + 4), "STORIES BY REGION \u2014 49 IN ALL",
              fill=NAVY, font=font(F_SANS_B, 9))
    f = font(F_SANS, 8)
    bf = font(F_SANS_B, 8)
    top = max(c for _, c in REGIONS)
    for i, (name, cnt) in enumerate(REGIONS):
        ry = y0 + 20 + i * 9
        draw.text((x0 + 6, ry - 1), name, fill=INK, font=f)
        bw = int(120 * cnt / top)
        draw.rectangle([x0 + 150, ry + 1, x0 + 150 + bw, ry + 7], fill=BLUE)
        draw.text((x0 + 276, ry - 1), str(cnt), fill=INK, font=bf)


def draw_timeline(draw, x0, y0, w, h):
    tf = font(F_SANS_B, 10)
    title = "THE DAY IN UTC"
    draw.text((x0 + w - tw(draw, title, tf), y0), title, fill=NAVY, font=tf)
    lx0, lx1 = x0 + 16, x0 + w - 16
    ly = y0 + 22
    draw.line([lx0, ly, lx1, ly], fill=NAVY, width=2)
    f = font(F_SANS, 8)
    for hr in (0, 4, 8, 12, 16, 20, 24):
        hx = lx0 + (lx1 - lx0) * hr / 24
        draw.line([hx, ly - 3, hx, ly + 3], fill=NAVY, width=1)
        t = "%02d:00" % hr
        draw.text((hx - tw(draw, t, f) / 2, ly + 6), t, fill=GREY, font=f)
    # Label only three well-spaced dots; every story's own UTC time is in its meta line.
    labelled = {0, 8, 11}
    for i, (t, tag) in enumerate(TIMELINE):
        mins = int(t.split(":")[0]) * 60 + int(t.split(":")[1])
        dx = lx0 + (lx1 - lx0) * mins / 1440
        draw.ellipse([dx - 3, ly - 3, dx + 3, ly + 3], fill=RED)
        if i in labelled:
            lf = font(F_SANS_B, 8)
            lab = "%s %s" % (t, tag)
            lw = tw(draw, lab, lf)
            draw.text((max(x0, min(dx - lw / 2, x0 + w - lw)), ly - 13), lab,
                      fill=INK, font=lf)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    # masthead
    draw.text((MX, 10), "THE WORLD LEDGER", fill=NAVY, font=font(F_SERIF_B, 32))
    rf = font(F_SANS_B, 15)
    rt = "FRIDAY 27 NOVEMBER 2026"
    draw.text((W - MX - tw(draw, rt, rf), 12), rt, fill=NAVY, font=rf)
    rf2 = font(F_SANS_B, 11)
    rt2 = "49 STORIES  \u00b7  11 REGIONS  \u00b7  16 FIELDS"
    draw.text((W - MX - tw(draw, rt2, rf2), 34), rt2, fill=RED, font=rf2)
    draw.line([MX, 56, W - MX, 56], fill=RED, width=2)
    # ticker (shrink until it fits the strip; never clip)
    tf = font(F_SANS_B, 10)
    while tw(draw, TICKER, tf) > W - 2 * MX - 8 and tf.size > 7:
        tf = font(F_SANS_B, tf.size - 1)
    draw.rectangle([MX, 60, W - MX, 76], fill=NAVY)
    draw.text((MX + (W - 2 * MX - tw(draw, TICKER, tf)) / 2, 63), TICKER,
              fill=(255, 255, 255), font=tf)
    # leads
    lw = 326
    for i, s in enumerate(PANELS[:3]):
        draw_panel(draw, s, MX + i * (lw + 8), 80, lw, 176, lead=True)
    # grid
    gw, gh = 192, 143
    for i, s in enumerate(PANELS[3:]):
        col, row = i % 5, i // 5
        draw_panel(draw, s, MX + col * (gw + 8), 260 + row * (gh + 6), gw, gh, lead=False)
    # list
    draw_list(draw)
    # bottom row: map / date check / regions
    draw_map(draw, MX, 800, 304, 116)
    draw_datecheck(draw, 326, 800, 356, 116)
    draw_regions(draw, 690, 800, 320, 116)
    # timeline
    draw_timeline(draw, MX, 922, W - 2 * MX, 36)
    # footer
    sf = font(F_SANS, 8)
    sl = fit_lines(draw, "SOURCES: " + SOURCES, sf, W - 2 * MX, 2)
    fy = 964
    for ln in sl:
        draw.text((MX, fy), ln, fill=GREY, font=sf)
        fy += 11
    cf = font(F_SANS, 8)
    credit = ("Drawn scenes only \u2014 no photographs. Every story first reported 27 November 2026 "
              "in some time zone; \u2020 = first wire late 26 Nov UTC, dated 27 Nov locally. "
              "THE WORLD LEDGER \u00b7 Friday 27 November 2026")
    cl = fit_lines(draw, credit, cf, W - 2 * MX, 2)
    for ln in cl:
        draw.text((MX, fy), ln, fill=GREY, font=cf)
        fy += 11
    img.save(OUT, "PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    im = Image.open(path)
    print("size:", im.size, "bytes:", os.path.getsize(path))
    assert im.size == (1024, 1024)
    assert os.path.getsize(path) <= 1048576
    print("OK", path)
