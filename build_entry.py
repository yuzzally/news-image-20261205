#!/usr/bin/env python3
"""Draw Saturday 5 December 2026 world news as one broadsheet image.

Deterministic, PIL only, no network, no timestamps. Run:
    python3 build_entry.py
Writes entry.png (1024x1024) next to this script.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (247, 242, 229)
INK = (22, 22, 22)
RED = (163, 22, 33)
NAVY = (29, 53, 87)
GOLD = (138, 109, 27)
GREEN = (45, 106, 79)
BROWN = (122, 74, 33)
SEA = (206, 223, 231)
LAND = (216, 200, 162)
LAND_LINE = (138, 122, 90)
RULE = (60, 60, 60)
GREY = (80, 80, 80)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap returning lines that fit max_w."""
    out, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def tw(d, text, fnt):
    return d.textlength(text, font=fnt)


# ------------------------------------------------------------------ data
# (place, status, headline, body, source) -- leads, with a pictogram key.
LEADS = [
    ("KYIV", "CONFIRMED", "skyline",
     "Russian missiles hit Kyiv and Kaniv dam; 12 killed",
     "Fifth straight day of strikes on the capital; 25 cruise missiles "
     "and 123 drones, most shot down.",
     "Reuters"),
    ("HORMUZ", "REPORTED", "tanker",
     "IRGC claims five tankers ablaze in the strait",
     "Agencies confirm three tankers struck off Fujairah in two days; "
     "Tehran's claim of five is unverified.",
     "UKMTO / Arab News"),
    ("REKO DIQ", "CONFIRMED", "mine",
     "Mine siege ends: 8 hostages executed",
     "BLF fighters storm Barrick's copper-gold camp; 950+ rescued, "
     "7 attackers killed.",
     "Govt of Pakistan / Al Jazeera"),
]

# (place, status, headline, body-with-source) -- stories 4..35.
GRID = [
    ("FUJIAN", "CONFIRMED",
     "Truck fire traps bus in tunnel; 26 killed",
     "Semi-trailer catches fire in Jikeng tunnel; 22 dead at the scene. (CCTV)"),
    ("FORT HOOD", "CONFIRMED",
     "Hasan executed by firing squad",
     "First US military execution since 1961; 2009 gunman killed 13. (US Army)"),
    ("SPACE", "CONFIRMED",
     "Tianwen-2 grabs first asteroid samples",
     "China's probe touches Kamo'oalewa, the smallest body ever sampled. (CNSA)"),
    ("GAZA", "CONFIRMED",
     "Storms flood 12 Gaza displacement camps",
     "Heavy rain swamps tents; Gaza toll reaches 74,812. (Xinhua / Petra)"),
    ("MARKETS", "CONFIRMED",
     "Bitcoin crashes to $45,000 in a day",
     "Down 14%, lowest since 2024; S&P -1.5%, Nvidia -8% on a late filing. (CoinDesk)"),
    ("BANJUL", "CONFIRMED",
     "Gambians vote as Barrow seeks a third term",
     "Marble ballots, 1.1m voters; incumbent faces six challengers. (AP)"),
    ("MUMBAI", "CONFIRMED",
     "India's central bank lifts rate to 6%",
     "Surprise 50-point hike, the second in two months, as inflation spreads. (RBI)"),
    ("DAVOS", "CONFIRMED",
     "Lagarde chosen to chair the World Economic Forum",
     "ECB chief takes the post from March 2027; board votes unanimously. (WEF)"),
    ("LUSAKA", "CONFIRMED",
     "HIV drug reaches Zambia, $40 a year",
     "Generic lenacapavir, near 100% effective, arrives for 190,000 people. (Global Fund)"),
    ("RIYADH", "CONFIRMED",
     "Houthi missile and drone at Riyadh intercepted",
     "Coalition then launches a decisive military response against the Houthis. (Arab News)"),
    ("TECH", "CONFIRMED",
     "Cognition raises $3bn at a $78bn value",
     "AI agent firm Devin scales up; Alibaba opens Qwen4, 1m-token window. (Companies)"),
    ("OMAN", "REPORTED",
     "F-16 down off Oman; pilot rescued",
     "REPORTED: Iran claims friendly fire; cause under investigation. (CENTCOM)"),
    ("DOHA", "CONFIRMED",
     "Mladenov: Morocco to police Gaza",
     "Kosovo and Albania teams to clear ordnance; force could enter in 30-60 days. (JPost)"),
    ("MOSCOW", "CONFIRMED",
     "Russia summons UK, French envoys",
     "Summons follow a purported call transcript both capitals call fake. (Reuters)"),
    ("BERLIN", "CONFIRMED",
     "Germany rushes IRIS-T missiles to Ukraine",
     "Emergency deliveries from military stockpiles as Russian strikes intensify. (Govt)"),
    ("LONDON", "CONFIRMED",
     "Allies tighten checks on Russian oil tankers",
     "Ukraine's allies step up inspections of the shadow fleet. (Contraste)"),
    ("WASHINGTON", "REPORTED",
     "Trump said to seek a $1.5tn defence budget",
     "REPORTED: president renews push for a huge rise in military spending. (Reports)"),
    ("ABU DHABI", "CONFIRMED",
     "Norris edges Verstappen by 0.141s in practice",
     "McLaren fastest in second Abu Dhabi Grand Prix practice. (Contraste)"),
    ("BRASILIA", "CONFIRMED",
     "Brazil opens own trade talks, splitting Mercosur",
     "Brasilia announces bilateral talks, opening a dispute in the bloc. (Contraste)"),
    ("OTTAWA", "CONFIRMED",
     "Canada adds jobs after three months of losses",
     "Employment rebounds; jobless picture steadies after a weak autumn. (Contraste)"),
    ("WASHINGTON", "CONFIRMED",
     "US measles cases near 7,000 in 2026",
     "Outbreaks push the year's tally close to seven thousand. (Xinhua)"),
    ("WASHINGTON", "CONFIRMED",
     "Waltz named White House press secretary",
     "Former UN ambassador takes the podium from 1 January. (News Observatory)"),
    ("BEIRUT", "CONFIRMED",
     "Hezbollah protests turn tense in Beirut",
     "Supporters block roads again as the weapons row deepens. (OneTurn)"),
    ("HAVANA", "CONFIRMED",
     "Plane drops 'independence' leaflets over Cuba",
     "Leaflets, and mashed potato, scattered from a light aircraft. (SCMP)"),
    ("JUBA", "CONFIRMED",
     "South Sudan voter registration closes",
     "Polling set for 11 February 2027 as parties ready for elections. (SSBC)"),
    ("PARIS", "CONFIRMED",
     "OECD sees world growth at 3.2% in 2026",
     "Global economy holds up despite trade tensions, the OECD says. (Xinhua)"),
    ("BERN", "CONFIRMED",
     "Swiss parliament rejects the 2027 budget",
     "National Council sends the spending plan back for rework. (Contraste)"),
    ("BUENOS AIRES", "CONFIRMED",
     "Argentina inflation seen at 1.8%",
     "Central bank survey puts the monthly rate below 2%. (Contraste)"),
    ("PERTH", "CONFIRMED",
     "Clayton to debut as Australia name NZ Test side",
     "Queensland batter gets Baggy Green No. 474 for the 9 Dec opener. (IANS)"),
    ("GULF OF OMAN", "CONFIRMED",
     "US destroys second Iranian sea drone",
     "CENTCOM says the drone was suspected of laying mines in Hormuz. (CENTCOM)"),
    ("DEIR AL-BALAH", "CONFIRMED",
     "Six Palestinians shot in central Gaza",
     "Israeli gunfire wounds six in Deir al-Balah on Saturday. (Petra)"),
    ("ISLAMABAD", "CONFIRMED",
     "Pakistan troops bolster Saudi defences",
     "Deployment follows the Houthi missile campaign against Riyadh. (Geo News)"),
]

KPIS = [
    ("12", "KILLED", "Ukraine strikes, Kyiv + Kaniv"),
    ("3", "TANKERS HIT", "off Fujairah in two days"),
    ("26", "KILLED", "Fujian tunnel fire"),
    ("8", "HOSTAGES EXECUTED", "Reko Diq siege"),
    ("$45k", "BITCOIN", "-14% in a day"),
]

# (label, count) -- grouped regions, must sum to 35. Asia-Pacific
# covers Asia (14) + Oceania (1) + the global tech story (1).
CONTINENTS_BAR = [
    ("EUROPE", 7, NAVY),
    ("ASIA-PAC", 16, RED),
    ("AFRICA", 3, BROWN),
    ("N AMER", 6, GOLD),
    ("S AMER", 3, GREEN),
]

TIMELINE = [
    ("01:45", "Kyiv explosions"),
    ("03:59", "Tianwen-2 samples"),
    ("10:17", "Tanker hit"),
    ("12:08", "2nd tanker hit"),
    ("17:47", "6 shot in Gaza"),
    ("19:17", "Hasan dead"),
]

# Rough continent outlines as (lon, lat) polygons, equirectangular.
LAND_POLYS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70), (-85, 66),
     (-75, 62), (-60, 55), (-55, 47), (-65, 45), (-75, 40), (-80, 32),
     (-85, 28), (-90, 21), (-95, 18), (-105, 20), (-110, 23), (-117, 32),
     (-125, 40), (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52),
     (-73, -50), (-73, -37), (-70, -20), (-80, -5), (-81, 3)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (30, 60), (28, 62), (24, 65),
     (18, 69), (12, 70), (5, 60), (5, 58), (8, 55), (10, 54), (0, 50),
     (-2, 43), (-9, 37)],
    [(-17, 15), (-17, 21), (-10, 31), (-5, 35), (10, 37), (11, 34),
     (20, 32), (30, 31), (32, 31), (35, 28), (37, 22), (40, 15), (43, 11),
     (48, 11), (51, 12), (46, 5), (40, -5), (40, -15), (36, -25), (32, -29),
     (28, -33), (20, -35), (17, -29), (14, -22), (12, -17), (13, -10),
     (9, 4), (-8, 5), (-13, 8), (-17, 12)],
    [(28, 62), (40, 68), (60, 69), (70, 72), (90, 75), (110, 74),
     (130, 72), (150, 70), (170, 67), (178, 65), (170, 60), (162, 56),
     (158, 52), (142, 50), (140, 40), (135, 35), (130, 33), (127, 35),
     (122, 38), (120, 32), (122, 28), (118, 25), (110, 20), (108, 10),
     (105, 9), (103, 2), (100, 8), (97, 15), (94, 17), (91, 22), (88, 22),
     (85, 19), (80, 13), (77, 8), (74, 20), (70, 23), (66, 25), (61, 25),
     (57, 26), (52, 27), (48, 30), (44, 29), (40, 31), (36, 36), (30, 36),
     (28, 41), (26, 45), (24, 50), (22, 55), (24, 60)],
    [(95, 5), (105, -2), (110, -6), (115, -8), (120, -10), (125, -9),
     (130, -4), (135, -3), (140, -8), (135, -2), (130, 0), (120, 1),
     (110, 2), (100, 4)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (146, -39), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -11), (137, -12), (132, -11), (126, -14),
     (122, -17), (118, -20)],
    [(-45, 60), (-40, 64), (-30, 68), (-22, 70), (-20, 74), (-30, 76),
     (-45, 76), (-55, 72), (-58, 66), (-52, 60)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (174, -41), (170, -43)],
    [(44, -16), (47, -15), (50, -17), (49, -22), (45, -25), (43, -21)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53)],
]

# (story number, lon, lat) pins, kept sparse to avoid collisions.
PINS = [
    (1, 30.5, 50.5), (2, 56.0, 26.5), (4, 119.0, 26.0),
    (5, -97.8, 31.1), (7, 34.5, 31.5), (9, -16.6, 13.5),
    (12, 28.3, -15.4), (32, 115.9, -32.0), (35, 73.0, 33.7),
]

DATE_CHECK = (
    "4 Dec: Kyiv evening strikes killed 2, hurt 12; US payrolls fell 6,000; "
    "Sarov blast killed 5; Papua unrest left 62 dead; Yoon's sentence cut "
    "to 23 years; Gonzalez returned to Venezuela. 3 Dec: Kyiv mall strike "
    "killed 5; WMO warned of the strongest El Nino on record; Kim ended his "
    "Beijing visit; Nepal declared 3,915 flood missing dead. 2 Dec: 24 "
    "killed across Ukraine."
)
DATE_TAIL = (
    "All 35 stories above happened, or were first reported, on "
    "Saturday 5 December 2026."
)


def tag(d, x, y, status):
    """Small CONFIRMED (navy) / REPORTED (red) tag; returns its width."""
    f = F(SANS_B, 10)
    w = int(tw(d, status, f)) + 12
    colour = NAVY if status == "CONFIRMED" else RED
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=colour)
    d.text((x + 6, y + 2), status, font=f, fill=(255, 255, 255))
    return w


def head(d, x, y, label, note=None):
    d.text((x, y), label, font=F(SANS_B, 13), fill=INK)
    if note:
        f = F(SANS, 11)
        d.text((W - 22 - tw(d, note, f), y + 1), note, font=f, fill=GREY)
    d.line([(x, y + 17), (W - 22, y + 17)], fill=RULE, width=1)
    return y + 22


def pictogram(d, x0, y0, x1, y1, kind):
    """Tiny flat scene drawn with rectangles and lines only."""
    if kind == "skyline":
        d.rectangle([x0, y0, x1, y1], fill=(30, 38, 58))
        base = y1
        for bx, bw, bh in ((8, 26, 16), (40, 20, 22), (66, 30, 13),
                           (102, 18, 19), (126, 26, 15), (158, 22, 21),
                           (186, 28, 14), (220, 20, 18), (246, 26, 12),
                           (278, 22, 17)):
            d.rectangle([x0 + bx, base - bh, x0 + bx + bw, base],
                        fill=(70, 80, 105))
        d.line([(x0 + 250, y0 + 4), (x0 + 300, y0 + 16)], fill=(255, 190, 80),
               width=2)
        d.ellipse([x0 + 296, y0 + 12, x0 + 304, y0 + 20], fill=(255, 120, 60))
        d.text((x0 + 8, y0 + 2), "KYIV  03:45", font=F(SANS_B, 9),
               fill=(255, 255, 255))
    elif kind == "tanker":
        d.rectangle([x0, y0, x1, y1], fill=(24, 64, 92))
        for wy in (y1 - 8, y1 - 4):
            d.line([(x0, wy), (x1, wy)], fill=(140, 190, 215), width=1)
        d.polygon([(x0 + 60, y1 - 12), (x0 + 260, y1 - 12),
                   (x0 + 245, y1 - 2), (x0 + 75, y1 - 2)], fill=(40, 40, 40))
        d.rectangle([x0 + 200, y1 - 24, x0 + 225, y1 - 12], fill=(200, 60, 40))
        d.polygon([(x0 + 90, y1 - 24), (x0 + 100, y1 - 36), (x0 + 110, y1 - 24)],
                  fill=(255, 170, 40))
        d.polygon([(x0 + 100, y1 - 30), (x0 + 108, y1 - 40), (x0 + 116, y1 - 30)],
                  fill=(255, 90, 30))
        d.text((x0 + 8, y0 + 2), "FUJAIRAH  18 NM OFFSHORE",
               font=F(SANS_B, 9), fill=(255, 255, 255))
    else:  # mine
        d.rectangle([x0, y0, x1, y1], fill=(196, 148, 92))
        d.rectangle([x0, y1 - 8, x1, y1], fill=(150, 100, 55))
        d.ellipse([x0 + 268, y0 + 3, x0 + 284, y0 + 19], fill=(255, 220, 120))
        d.polygon([(x0 + 130, y0 + 6), (x0 + 150, y0 + 6), (x0 + 140, y1 - 8)],
                  fill=(60, 45, 30))
        d.line([(x0 + 130, y0 + 6), (x0 + 118, y1 - 8)], fill=(60, 45, 30),
               width=2)
        d.line([(x0 + 150, y0 + 6), (x0 + 162, y1 - 8)], fill=(60, 45, 30),
               width=2)
        d.rectangle([x0 + 40, y1 - 16, x0 + 100, y1 - 8], fill=(90, 70, 50))
        d.rectangle([x0 + 190, y1 - 14, x0 + 250, y1 - 8], fill=(90, 70, 50))
        d.text((x0 + 8, y0 + 2), "REKO DIQ  CAMP",
               font=F(SANS_B, 9), fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    L, R = 22, 1002
    CW = R - L

    # ---- masthead
    f_mast = F(SERIF, 50)
    t = "THE WORLD IN ONE DAY"
    d.text(((W - tw(d, t, f_mast)) / 2, 4), t, font=f_mast, fill=INK)
    d.line([(L, 60), (R, 60)], fill=INK, width=2)
    d.line([(L, 64), (R, 64)], fill=INK, width=1)
    f_date = F(SERIF, 34)
    t = "SATURDAY 5 DECEMBER 2026"
    d.text(((W - tw(d, t, f_date)) / 2, 70), t, font=f_date, fill=RED)
    f_note = F(SANS, 11)
    t = ("EDITOR'S NOTE: every figure below is sourced; REPORTED means a "
         "claim no one has verified. 35 stories, 6 continents, one day.")
    d.text(((W - tw(d, t, f_note)) / 2, 106), t, font=f_note, fill=(70, 70, 70))

    # ---- KPI strip
    y0, y1 = 124, 176
    gap = 6
    bw = (CW - gap * 4) // 5
    for i, (num, label, sub) in enumerate(KPIS):
        x0 = L + i * (bw + gap)
        d.rectangle([x0, y0, x0 + bw, y1], outline=INK, width=1)
        d.text((x0 + 8, y0 + 2), num, font=F(SANS_B, 23),
               fill=RED if i in (0, 2, 3) else INK)
        d.text((x0 + 8, y0 + 28), label, font=F(SANS_B, 10), fill=INK)
        d.text((x0 + 8, y0 + 39), sub, font=F(SANS, 9), fill=GREY)

    # ---- continent bar
    y = 182
    f_rh = F(SANS_B, 11)
    label = "WHERE THE NEWS CAME FROM  -  "
    d.text((L, y + 2), label, font=f_rh, fill=INK)
    x = L + int(tw(d, label, f_rh)) + 4
    total = sum(n for _, n, _ in CONTINENTS_BAR)
    assert total == 35, total
    bar_w = R - x
    bx = x
    for name, n, colour in CONTINENTS_BAR:
        seg = int(bar_w * n / total)
        d.rectangle([bx, y, bx + seg - 1, y + 18], fill=colour)
        f_seg = F(SANS_B, 10)
        txt = f"{name} {n}"
        d.text((bx + (seg - tw(d, txt, f_seg)) / 2, y + 4),
               txt, font=f_seg, fill=(255, 255, 255))
        bx += seg

    # ---- timeline (labels staggered over three rows so neighbours
    # never share a row: row 0 holds 01:45/10:17/17:47, row 1 holds
    # 03:59/12:08, row 2 holds 19:17)
    y = head(d, L, 206, "THE DAY IN UTC")
    axis_y = 262
    ax0, ax1 = 60, 980
    f_ev = F(SANS_B, 9)
    for i, (clock, what) in enumerate(TIMELINE):
        hh, mm = int(clock[:2]), int(clock[3:])
        frac = (hh + mm / 60) / 24
        px = ax0 + (ax1 - ax0) * frac
        lab = f"{clock}  {what}"
        lw = tw(d, lab, f_ev)
        lx = min(max(px - lw / 2, L), R - lw)
        ly = (230, 241, 252)[i % 3]
        d.text((lx, ly), lab, font=f_ev, fill=INK)
    d.line([(ax0, axis_y), (ax1, axis_y)], fill=INK, width=2)
    f_tick = F(SANS, 10)
    for hh in range(0, 25, 6):
        tx = ax0 + (ax1 - ax0) * hh / 24
        d.line([(tx, axis_y - 3), (tx, axis_y + 3)], fill=INK, width=1)
        lab = f"{hh:02d}:00"
        d.text((tx - tw(d, lab, f_tick) / 2, axis_y + 5),
               lab, font=f_tick, fill=GREY)
    for clock, _what in TIMELINE:
        hh, mm = int(clock[:2]), int(clock[3:])
        px = ax0 + (ax1 - ax0) * (hh + mm / 60) / 24
        d.ellipse([px - 5, axis_y - 5, px + 5, axis_y + 5], fill=RED,
                  outline=(255, 255, 255), width=1)

    # ---- map
    y = head(d, L, 280, "WHERE IT HAPPENED",
             "Numbered pins mark the day's stories")
    mx0, my0, mx1, my1 = L, y, R, y + 40
    d.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=INK, width=1)

    def project(lon, lat):
        px = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        py = my0 + (75 - lat) / 130 * (my1 - my0)
        return px, py

    for poly in LAND_POLYS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    f_pin = F(SANS_B, 9)
    for num, lon, lat in PINS:
        px, py = project(lon, lat)
        r = 6.5
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        s = str(num)
        d.text((px - tw(d, s, f_pin) / 2, py - 6.5), s,
               font=f_pin, fill=(255, 255, 255))

    # ---- leads
    y = head(d, L, 346, "THE LEADS")
    ly0, ly1 = y, y + 116
    lw = (CW - 12) // 3
    for i, (place, status, kind, headline, body, src) in enumerate(LEADS):
        x0 = L + i * (lw + 6)
        d.rectangle([x0, ly0, x0 + lw, ly1], outline=INK, width=1)
        pictogram(d, x0 + 1, ly0 + 1, x0 + lw - 1, ly0 + 27, kind)
        d.text((x0 + 8, ly0 + 31), f"{i + 1}  {place}",
               font=F(SANS_B, 12), fill=RED)
        tag(d, x0 + lw - 8 - (int(tw(d, status, F(SANS_B, 10))) + 12),
            ly0 + 31, status)
        f_h = F(SANS_B, 15)
        lines = wrap(d, headline, f_h, lw - 16)
        hy = ly0 + 48
        for ln in lines[:2]:
            d.text((x0 + 8, hy), ln, font=f_h, fill=INK)
            hy += 16
        f_b = F(SANS, 11)
        for ln in wrap(d, body, f_b, lw - 16)[:2]:
            d.text((x0 + 8, hy), ln, font=f_b, fill=(40, 40, 40))
            hy += 12
        d.text((x0 + 8, ly1 - 11), f"Source: {src}",
               font=F(SANS, 10), fill=(100, 100, 100))

    # ---- the rest of the day: 32 stories, 2 columns x 16 rows.
    # No per-story tag here: the headline would run under it. REPORTED
    # stories instead open their body with "REPORTED - " in red.
    y = head(d, L, 488, "THE REST OF THE DAY",
             "Every figure sourced; REPORTED = claimed, not verified")
    col_w = (CW - 24) // 2
    row_h = 27
    f_ph = F(SANS_B, 13)
    f_bd = F(SANS, 11)
    overflow = []
    for idx, (place, status, headline, body) in enumerate(GRID):
        col = 0 if idx < 16 else 1
        row = idx if idx < 16 else idx - 16
        x0 = L + col * (col_w + 24)
        ry = y + row * row_h
        num = idx + 4
        first = f"{num}  {place} - {headline}"
        if tw(d, first, f_ph) > col_w - 4:
            overflow.append(first)
        d.text((x0, ry), f"{num}", font=F(SANS_B, 13), fill=RED)
        nx = x0 + tw(d, f"{num}  ", F(SANS_B, 13))
        d.text((nx, ry), f"{place} - ", font=F(SANS_B, 13),
               fill=RED if status == "REPORTED" else INK)
        hx = nx + tw(d, f"{place} - ", F(SANS_B, 13))
        d.text((hx, ry), headline, font=f_ph, fill=INK)
        blines = wrap(d, body, f_bd, col_w)
        d.text((x0, ry + 14), blines[0] if blines else "",
               font=f_bd, fill=(40, 40, 40))
        if len(blines) > 1:
            overflow.append(f"body2: {body}")

    # ---- date check footer
    y = 948
    d.line([(L, y), (R, y)], fill=RED, width=2)
    d.text((L, y + 5), "DATE CHECK - NOT 5 DECEMBER, LEFT OUT ON PURPOSE",
           font=F(SANS_B, 11), fill=RED)
    f_db = F(SANS, 10)
    lines = wrap(d, DATE_CHECK, f_db, CW)
    by = y + 21
    for ln in lines[:3]:
        d.text((L, by), ln, font=f_db, fill=(50, 50, 50))
        by += 12
    d.text((L, by + 2), DATE_TAIL, font=F(SANS_B, 10), fill=INK)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")
    if overflow:
        print("OVERFLOW:", len(overflow))
        for o in overflow[:10]:
            print("  ", o)


if __name__ == "__main__":
    main()
