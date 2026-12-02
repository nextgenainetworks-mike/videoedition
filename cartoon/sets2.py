"""Story 2 locations (vivid), each in sky/back/mid/fore layers. World 1500x2500."""
import math
import numpy as np
from ink import (stroke, fine, contour, blob, shape, ellipse_pts, dot, clip, dots, ticks, fur, dash_row, crack, masonry, wood, scroll,
                 medallion, glint, rng, catmull, INK, FINE)
from people import BLUE, SKIN, PALE, TEAL, GOLD, BLUE_D, TEAL_D, GOLD_D, PALE_D, BROWN
from sets import halo, rect, W, H

RED = "#d83a2e"
VIOLET = "#7a3a8c"


def sky_band(cols, ys, seed):
    out = [rect(-50, -50, W + 50, H + 50, cols[0], seed, 0)]
    for i, (c, y) in enumerate(zip(cols[1:], ys)):
        out.append(blob([(-60, y + 30), (W / 2, y - 30), (W + 60, y + 20), (W + 60, H + 60), (-60, H + 60)], c, seed + 1 + i, 3))
    return "".join(out)


def stars(seed, n=70, ymax=1100):
    r = rng(seed)
    return "".join(dot(r.uniform(0, W), r.uniform(0, ymax), r.uniform(1.2, 3), PALE, seed + i, opacity=r.uniform(0.5, 1)) for i in range(n))


def moon(x, y, r, seed):
    h, d = halo(x, y, r * 4, "#fff3d6", f"mh{seed}")
    m = ellipse_pts(x, y, r, r, 18)
    s = h + blob(m, "#fff3d6", seed, 0.4) + contour(m, 2.4, seed + 1, col=FINE, opacity=0.5)
    for k, (dx, dy, rr) in enumerate([(-0.3, -0.2, 0.18), (0.25, 0.25, 0.12), (0.3, -0.35, 0.08)]):
        s += blob(ellipse_pts(x + dx * r, y + dy * r, rr * r, rr * r * 0.8, 9), "#efdfb8", seed + 2 + k, 0.3)
    return s, d


def wave_row(y, amp, col, seed, crest=True, period=260):
    pts = [(-80, H + 60)]
    for x in np.arange(-80, W + 120, period / 4):
        k = (x / period) * 2 * math.pi
        pts.append((x, y - amp * abs(math.sin(k / 2)) ** 0.6 + 6 * math.sin(k * 1.7 + seed)))
    pts.append((W + 120, H + 60))
    s = blob(pts, col, seed, 1.0, closed=True)
    if crest:
        top = pts[1:-1]
        s += stroke(top, 4.0, seed + 1, taper=(0.02, 0.02), wob=1.0)
        for i, (x, yy) in enumerate(top[::2]):
            s += stroke([(x - 30, yy + 6), (x, yy - 4), (x + 30, yy + 8)], 5, seed + 10 + i, col=PALE, taper=(0.3, 0.3), opacity=0.9)
    return s


def galleon(cx, cy, seed, s=1.0):
    out = []
    hull = [(cx - 420 * s, cy - 40 * s), (cx + 380 * s, cy - 60 * s), (cx + 470 * s, cy - 180 * s), (cx + 420 * s, cy + 80 * s),
            (cx - 330 * s, cy + 100 * s), (cx - 460 * s, cy - 150 * s)]
    out.append(shape(hull, "#7d3a22", seed, 4.6, breaks=3))
    out.append(wood(cx - 420 * s, cy - 40 * s, cx + 400 * s, cy + 90 * s, seed + 1, plank=30 * s).replace("<path", "<path fill-opacity=\"0.7\"", 0))
    out.append(blob([(cx - 420 * s, cy - 10 * s), (cx + 420 * s, cy - 30 * s), (cx + 420 * s, cy - 10 * s), (cx - 420 * s, cy + 10 * s)], GOLD, seed + 2, 0.3))
    for k in range(7):  # gun ports with warm light
        x = cx - 300 * s + k * 100 * s
        out.append(shape([(x, cy + 20 * s), (x + 36 * s, cy + 18 * s), (x + 36 * s, cy + 50 * s), (x, cy + 52 * s)], "#ffcf6b", seed + 3 + k, 2.4))
    for m, (mx, h) in enumerate([(-200, 900), (60, 1050), (300, 800)]):  # masts and sails
        x = cx + mx * s
        out.append(stroke([(x, cy - 40 * s), (x + 4, cy - h * s)], 14 * s, seed + 20 + m, col="#5a2a18", taper=(0, 0.05), press=0.05))
        for k, (w, y0, y1) in enumerate([(200, 0.92, 0.7), (170, 0.66, 0.45), (130, 0.42, 0.25)]):
            sail = [(x - w * s, cy - h * s * y0), (x + w * s, cy - h * s * y0), (x + w * s * 1.1, cy - h * s * y1), (x, cy - h * s * y1 + 30 * s),
                    (x - w * s * 1.1, cy - h * s * y1)]
            out.append(shape(sail, PALE, seed + 30 + m * 5 + k, 3.6))
            out.append(blob([(x, cy - h * s * y0), (x + w * s, cy - h * s * y0), (x + w * s * 1.1, cy - h * s * y1), (x, cy - h * s * y1 + 30 * s)],
                            PALE_D, seed + 40 + m * 5 + k, 0.3))
            out.append(fine([(x - w * s * 0.6, cy - h * s * (y0 + y1) / 2), (x + w * s * 0.6, cy - h * s * (y0 + y1) / 2 + 10)], 1.8, seed + 50 + m * 5 + k))
        if m == 1:  # spanish red-gold pennant
            out.append(shape([(x, cy - h * s), (x + 140 * s, cy - h * s + 18 * s), (x, cy - h * s + 40 * s)], RED, seed + 60, 2.6))
            out.append(blob([(x, cy - h * s + 14 * s), (x + 90 * s, cy - h * s + 19 * s), (x, cy - h * s + 26 * s)], GOLD, seed + 61, 0.1))
    for k in range(5):  # rigging lines in fine red ink
        out.append(fine([(cx - 440 * s, cy - 140 * s), (cx + (-200 + k * 120) * s, cy - (700 + k * 60) * s)], 1.6, seed + 70 + k))
    out.append(glint(cx + 60 * s, cy - 1050 * s, 14))
    return "".join(out)


# ------------------------------------------------------------------ A: ocean crossing at night
def mar(seed=3000, ship=True):
    L = {}
    m, d = moon(1100, 420, 90, seed)
    L["sky"] = (sky_band([BLUE_D, "#22399a", BLUE, "#3d5fd0"], [500, 900, 1250], seed) + stars(seed + 5) + m, d)
    L["back"] = (wave_row(1420, 40, "#1d3590", seed + 10, period=320) + (galleon(700, 1500, seed + 20, 0.8) if ship else ""), "")
    L["mid"] = (wave_row(1700, 70, BLUE, seed + 30, period=360), "")
    L["fore"] = (wave_row(2150, 120, "#1a2e86", seed + 40, period=420), "")
    return L


# ------------------------------------------------------------------ B: orphanage courtyard, A Coruña, day
def orfanato(seed=3100):
    L = {}
    L["sky"] = (sky_band(["#9cc4f0", "#b6d4f4", "#cfe2f6"], [600, 1000], seed) +
                "".join(blob(ellipse_pts(300 + i * 500, 300 + i * 120, 200, 50, 12, seed=seed + i, lump=0.2), "#ffffff", seed + 10 + i, 2, opacity=0.85)
                        for i in range(3)), "")
    back = []
    # harbour masts glimpse
    for k in range(5):
        x = 150 + k * 300
        back.append(stroke([(x, 1250), (x + 4, 800)], 9, seed + 20 + k, col=BROWN, taper=(0, 0.05)))
        back.append(shape([(x - 60, 880), (x + 60, 880), (x + 70, 1050), (x - 70, 1050)], PALE, seed + 25 + k, 2.8))
    back.append(blob([(-60, 1200), (W + 60, 1190), (W + 60, 1300), (-60, 1310)], BLUE, seed + 30, 1))
    # stone orphanage wall, sunlit with blue-violet diagonal shadow
    back.append(shape([(-40, 900), (W + 40, 900), (W + 40, 1700), (-40, 1700)], "#e8b98a", seed + 31, 4.4))
    back.append(masonry(-30, 920, W + 30, 1690, seed + 32, course=52, w=2.2, col=FINE, opacity=0.6, brick=120))
    back.append(blob([(900, 900), (W + 40, 900), (W + 40, 1700), (500, 1700)], "#8a7fc8", seed + 33, 0.6, opacity=0.7))
    for k in range(3):
        back.append(crack(200 + k * 450, 960, seed + 40 + k, 120, 1.3, 2, 2.2))
    # arched doorway with studded door
    arch = [(560, 1700), (560, 1300), (600, 1200), (750, 1150), (900, 1200), (940, 1300), (940, 1700)]
    back.append(shape(arch, "#7d3a22", seed + 50, 4.6))
    back.append(wood(560, 1150, 940, 1700, seed + 51, plank=60, horizontal=False))
    for r in range(4):
        for c in range(4):
            back.append(dot(610 + c * 95, 1320 + r * 100, 6, GOLD, seed + 60 + r * 4 + c))
    back.append(stroke([(560, 1300), (600, 1200), (750, 1150), (900, 1200), (940, 1300)], 26, seed + 52, col="#c98f5e", taper=(0, 0)))
    # bell tower bell with glint, sign
    back.append(shape([(1150, 760), (1300, 760), (1300, 900), (1150, 900)], "#e8b98a", seed + 70, 4.0))
    back.append(shape([(1190, 800), (1260, 800), (1275, 880), (1175, 880)], GOLD, seed + 71, 3.4))
    back.append(glint(1205, 820, 12))
    back.append(shape([(380, 1000), (1120, 1000), (1120, 1080), (380, 1080)], TEAL, seed + 72, 3.6))
    back.append(f'<text x="750" y="1058" text-anchor="middle" font-family="DejaVu Serif" font-weight="bold" font-size="54" fill="{PALE}">CASA DE EXPÓSITOS</text>')
    L["back"] = ("".join(back), "")
    mid = [blob([(-60, 1690), (W + 60, 1690), (W + 60, H + 60), (-60, H + 60)], "#d9a77a", seed + 80, 1)]
    mid.append(blob([(700, 1690), (W + 60, 1690), (W + 60, H + 60), (300, H + 60)], "#8a7fc8", seed + 81, 0.6, opacity=0.65))
    for r in range(8):  # cobbles
        for c in range(9):
            x, y = c * 180 + (r % 2) * 90, 1740 + r * 100
            mid.append(contour(ellipse_pts(x, y, 70, 32, 10, seed=seed + 90 + r * 9 + c, lump=0.15), 2.2, seed + 90 + r * 9 + c, col=FINE, opacity=0.6))
    L["mid"] = ("".join(mid), "")
    L["fore"] = ("", "")
    return L


# ------------------------------------------------------------------ C: 1950s home kitchen lab (Salk)
def cocina(seed=3200):
    L = {}
    room = [rect(-50, -50, W + 50, H + 50, "#2f6e8f", seed, 0)]
    for k in range(16):  # wallpaper: medallions + scrolls
        for j in range(10):
            x, y = 60 + k * 100, 80 + j * 150
            room.append(scroll(x, y, 14, seed + k * 10 + j, col="#4c8fb0", w=1.8, flip=1 if (k + j) % 2 else -1))
    room.append(blob([(-50, 1580), (W + 50, 1580), (W + 50, H + 50), (-50, H + 50)], PALE, seed + 1, 0))
    for r in range(10):  # checkered floor
        for c in range(12):
            if (r + c) % 2:
                y = 1580 + r * 95
                room.append(blob([(c * 140 - 40 - r * 8, y), (c * 140 + 100 - r * 8, y), (c * 140 + 100 - r * 14, y + 95), (c * 140 - 40 - r * 14, y + 95)],
                                 TEAL_D, seed + 100 + r * 12 + c, 0.3))
    L["sky"] = ("".join(room), "")
    back = []
    # window + warm sunbeam shaft
    back.append(shape([(140, 420), (560, 420), (560, 900), (140, 900)], "#ffe2a0", seed + 10, 4.4))
    back.append(stroke([(350, 420), (350, 900)], 7, seed + 11))
    back.append(stroke([(140, 660), (560, 660)], 7, seed + 12))
    for sd, x in ((-1, 120), (1, 580)):
        back.append(shape([(x - 60, 380), (x + 60, 380), (x + 40 * sd + 20, 960), (x - 20, 960)], RED, seed + 13 + sd, 3.6))
        back.append(dash_row((x - 40, 420), (x - 10, 940), 10, seed + 15 + sd, length=12, col=PALE, opacity=0.8))
    back.append(blob([(140, 420), (560, 420), (1500, 2100), (1500, 2600), (500, 2600)], "#ffd27a", seed + 17, 1.5, opacity=0.33))
    # teal fridge with chrome glint
    back.append(shape([(1060, 800), (1400, 800), (1410, 1600), (1050, 1600)], "#3fb39a", seed + 20, 4.6))
    back.append(blob([(1300, 800), (1400, 800), (1410, 1600), (1320, 1600)], TEAL_D, seed + 21, 0.3))
    back.append(stroke([(1060, 1100), (1405, 1100)], 4, seed + 22))
    back.append(shape([(1090, 900), (1110, 900), (1110, 1040), (1090, 1040)], "#cfd6e0", seed + 23, 2.4))
    back.append(glint(1100, 920, 12))
    L["back"] = ("".join(back), "")
    mid = []
    # formica table with racks of vials
    mid.append(shape([(100, 1500), (1000, 1500), (1020, 1560), (80, 1560)], "#ff9b8a", seed + 30, 4.0))
    for x in (130, 960):
        mid.append(stroke([(x, 1560), (x - 10, 1950)], 14, seed + 31 + x, col="#c9ced8", taper=(0, 0)))
    mid.append(shape([(300, 1440), (700, 1440), (700, 1500), (300, 1500)], "#7d4a33", seed + 33, 3.0))
    for k in range(8):
        x = 320 + k * 48
        mid.append(shape([(x, 1340), (x + 26, 1340), (x + 26, 1470), (x, 1470)], "#e6f2ff", seed + 34 + k, 2.6))
        mid.append(blob([(x + 2, 1400), (x + 24, 1400), (x + 24, 1468), (x + 2, 1468)], [GOLD, RED, TEAL][k % 3], seed + 44 + k, 0.2, opacity=0.85))
        mid.append(glint(x + 8, 1356, 5))
    L["mid"] = ("".join(mid), "")
    L["fore"] = ("", "")
    return L


# ------------------------------------------------------------------ D: Cuba 1900 army camp, day
def cuba(seed=3300):
    L = {}
    L["sky"] = (sky_band(["#8ec2f2", "#a9d2f4", "#cfe6f2"], [700, 1100], seed) +
                "".join(blob(ellipse_pts(250 + i * 520, 380 + 90 * i, 230, 60, 12, seed=seed + i, lump=0.2), "#ffffff", seed + 10 + i, 2, opacity=0.9)
                        for i in range(3)), "")
    back = []
    back.append(blob([(-60, 1250), (400, 1100), (800, 1180), (1200, 1080), (1560, 1150), (1560, H), (-60, H)], TEAL_D, seed + 20, 3))
    from sets import palm
    for i, x in enumerate((80, 380, 1150, 1420)):
        back.append(palm(x, 1400, 560 + 80 * (i % 2), seed + 30 + i * 10, TEAL if i % 2 else "#178a6c", lean=0.1 * (1 if i % 2 else -1)))
        back.append(stroke([(x, 1400), (x + 30, 1100), (x + 0.1 * 560, 860)], 22, seed + 70 + i, col="#9a6a3a", taper=(0, 0.3), press=0.1))
        for k in range(8):
            back.append(fine([(x + k * 6 - 10, 1380 - k * 60), (x + k * 6 + 12, 1376 - k * 60)], 2.0, seed + 80 + i * 10 + k))
    L["back"] = ("".join(back), "")
    mid = [blob([(-60, 1480), (W + 60, 1460), (W + 60, H + 60), (-60, H + 60)], "#e9c27a", seed + 100, 2)]
    mid.append(blob([(-60, 1480), (500, 1470), (100, H + 60), (-60, H + 60)], "#8a7fc8", seed + 101, 0.5, opacity=0.6))
    mid.append(ticks([(-60, 1500), (W + 60, 1500), (W + 60, 2400), (-60, 2400)], 160, seed + 102, length=12, angle=-1.4, w=1.8, col=GOLD_D, opacity=0.9))
    # two army tents: sunlit face + blue-violet shadow face, hard diagonal edge
    for i, (tx, tw) in enumerate([(380, 300), (1100, 340)]):
        tent = [(tx - tw, 1560), (tx, 1200), (tx + tw, 1560)]
        mid.append(shape(tent, PALE, seed + 110 + i, 4.4))
        mid.append(blob([(tx, 1200), (tx + tw, 1560), (tx + 30, 1560)], "#a89ad8", seed + 112 + i, 0.3))
        mid.append(blob([(tx - 60, 1560), (tx, 1380), (tx + 60, 1560)], BROWN, seed + 114 + i, 0.3))
        for k in range(5):
            mid.append(fine([(tx - tw + k * tw * 0.4, 1560), (tx, 1200)], 1.6, seed + 116 + i * 6 + k))
        mid.append(stroke([(tx - tw - 80, 1580), (tx - tw, 1560)], 3, seed + 124 + i))
        mid.append(stroke([(tx + tw + 80, 1580), (tx + tw, 1560)], 3, seed + 126 + i))
    # stars-and-stripes-free flag: plain red-gold camp pennant on a pole (moves via ambient)
    mid.append(stroke([(760, 1500), (764, 980)], 9, seed + 130, col=BROWN, taper=(0, 0)))
    mid.append(glint(764, 980, 10))
    L["mid"] = ("".join(mid), "")
    fore = []
    for i, x in enumerate((-30, 1480)):
        fore.append(blob([(x - 200, 2560), (x - 140, 2150), (x, 2020), (x + 140, 2150), (x + 200, 2560)], "#0f6b52", seed + 140 + i, 3))
        fore.append(fur([(x - 160, 2540), (x - 100, 2170), (x, 2060), (x + 100, 2170), (x + 160, 2540)], 40, seed + 142 + i, direction=-1.3, length=26, w=2.4, col=INK))
    L["fore"] = ("".join(fore), "")
    return L


def cot_net(seed=3350):
    """Cot under a mosquito net (prop)."""
    out = [shape([(-260, -30), (260, -30), (260, 10), (-260, 10)], "#7d4a33", seed, 3.6)]
    out.append(shape([(-250, -70), (250, -70), (250, -30), (-250, -30)], PALE, seed + 1, 3.0))
    for x in (-250, 250):
        out.append(stroke([(x, 10), (x, 120)], 10, seed + 2 + x, col=BROWN, taper=(0, 0)))
    net = [(-280, 10), (-220, -420), (0, -470), (220, -420), (280, 10)]
    out.append(blob(net, "#ffffff", seed + 3, 0.6, opacity=0.35))
    for k in range(14):
        x = -260 + k * 40
        out.append(fine([(x, 10), (x * 0.8, -440 + abs(k - 7) * 6)], 1.4, seed + 4 + k, opacity=0.5))
    out.append(contour(net, 2.0, seed + 20, col=FINE, opacity=0.7))
    return out and "".join(out)


# ------------------------------------------------------------------ E: Accra 1928 lab, hot day
def africa(seed=3400):
    L = {}
    room = [rect(-50, -50, W + 50, H + 50, "#2c58b8", seed, 0)]
    room.append(blob([(-50, 1560), (W + 50, 1560), (W + 50, H + 50), (-50, H + 50)], "#b35a35", seed + 1, 0))
    room.append(wood(-50, 1560, W + 50, H + 50, seed + 2, plank=70))
    L["sky"] = ("".join(room), "")
    back = []
    # big shuttered window opening onto the bright jungle
    back.append(shape([(140, 300), (900, 300), (900, 1100), (140, 1100)], "#bfe9ff", seed + 10, 4.6))
    for k in range(9):
        r = rng(seed + 11 + k)
        x = 160 + k * 90
        back.append(blob([(x - 70, 1100), (x, 700 + r.uniform(-80, 80)), (x + 70, 1100)], ["#178a6c", TEAL, "#3fb39a"][k % 3], seed + 12 + k, 2))
    from sets import palm
    back.append(palm(700, 1100, 560, seed + 30, TEAL_D, lean=-0.08))
    back.append(stroke([(520, 300), (520, 1100)], 8, seed + 40))
    back.append(stroke([(140, 700), (900, 700)], 8, seed + 41))
    for sd, x in ((-1, 90), (1, 950)):  # open louvred shutters
        back.append(shape([(x - 50, 300), (x + 50, 300), (x + 50, 1100), (x - 50, 1100)], GOLD_D, seed + 42 + sd, 3.6))
        for k in range(16):
            back.append(fine([(x - 40, 330 + k * 48), (x + 40, 326 + k * 48)], 1.8, seed + 44 + k + sd * 20))
    back.append(blob([(140, 300), (900, 300), (1500, 1900), (1500, 2600), (300, 2600)], "#ffe08a", seed + 70, 1.5, opacity=0.35))
    # shelves with bottles, specimen jars
    for s, y in enumerate((560, 860)):
        back.append(shape([(1040, y), (1460, y), (1460, y + 24), (1040, y + 24)], "#7d4a33", seed + 80 + s, 3.0))
        for j in range(4):
            jx = 1070 + j * 96
            jar = [(jx, y), (jx + 64, y), (jx + 68, y - 120), (jx + 50, y - 140), (jx + 14, y - 140), (jx - 4, y - 120)]
            back.append(shape(jar, ["#9fe0d0", "#ffd27a", "#ff9b8a", "#cfe3ff"][j], seed + 90 + s * 4 + j, 3.0))
            back.append(glint(jx + 18, y - 110, 7))
    L["back"] = ("".join(back), "")
    mid = []
    mid.append(shape([(120, 1500), (1380, 1500), (1400, 1570), (100, 1570)], "#7d4a33", seed + 100, 4.2))
    mid.append(wood(120, 1500, 1380, 1570, seed + 101, plank=24))
    for x in (160, 1340):
        mid.append(shape([(x - 16, 1570), (x + 16, 1570), (x + 16, 2000), (x - 16, 2000)], "#5a2a18", seed + 102 + x, 3.0))
    # brass microscope
    mid.append(shape([(900, 1500), (1060, 1500), (1040, 1460), (920, 1460)], BROWN, seed + 110, 3))
    mid.append(stroke([(980, 1460), (950, 1300), (1010, 1200)], 26, seed + 111, col=GOLD, taper=(0, 0.1), press=0.1))
    mid.append(stroke([(980, 1460), (950, 1300), (1010, 1200)], 3, seed + 112))
    mid.append(glint(1012, 1200, 12))
    # notebook + petri dishes
    mid.append(shape([(300, 1470), (560, 1460), (570, 1500), (300, 1505)], PALE, seed + 113, 3))
    for k in range(5):
        mid.append(fine([(320, 1474 + k * 6), (540, 1470 + k * 6)], 1.4, seed + 114 + k))
    for k in range(3):
        mid.append(shape(ellipse_pts(650 + k * 80, 1488, 34, 10, 10), "#e6f2ff", seed + 120 + k, 2.4))
        mid.append(dots(ellipse_pts(650 + k * 80, 1488, 28, 7, 10), 6, seed + 124 + k, r=2, col=RED, opacity=0.9))
    L["mid"] = ("".join(mid), "")
    L["fore"] = ("", "")
    return L


def fan_part(frame, seed=3450):
    out = []
    for k in range(4):
        a = frame * 0.35 + k * math.pi / 2
        p = [(0, 0), (math.cos(a - 0.15) * 260, math.sin(a - 0.15) * 70), (math.cos(a + 0.15) * 260, math.sin(a + 0.15) * 70)]
        out.append(shape(p, "#7d4a33", seed + k, 2.6))
    out.append(shape(ellipse_pts(0, 0, 30, 16, 10), GOLD, seed + 10, 2.6))
    out.append(stroke([(0, 0), (0, -300)], 6, seed + 11))
    return "".join(out)


# ------------------------------------------------------------------ F: Alaska blizzard trail, night with aurora
def alaska(seed=3500):
    L = {}
    sky = sky_band(["#0d1a4f", "#16287a", "#1f3a9e", "#2c4fbc"], [500, 900, 1250], seed) + stars(seed + 3, 90, 1300)
    defs = ""
    for i in range(4):  # aurora ribbons in teal/violet
        y = 300 + i * 120
        pts = [(x, y + 90 * math.sin(x / 230 + i)) for x in range(-100, 1700, 100)]
        sky += stroke(pts, 90 - i * 14, seed + 10 + i, col=[TEAL, "#3fe0b0", "#7a3a8c", "#3fb39a"][i], opacity=0.32, taper=(0.15, 0.15), wob=6)
    m, d = moon(1150, 380, 70, seed + 20)
    L["sky"] = (sky + m, d)
    back = []
    back.append(blob([(-60, 1300), (300, 1100), (700, 1220), (1100, 1050), (1560, 1200), (1560, H), (-60, H)], "#c9d6f2", seed + 30, 3))
    back.append(blob([(700, 1220), (1100, 1050), (1560, 1200), (1560, H), (900, H)], "#8a96d8", seed + 31, 1, opacity=0.8))
    for i in range(14):  # spruce silhouettes
        r = rng(seed + 40 + i)
        x, h = r.uniform(-50, 1550), r.uniform(220, 420)
        base = 1350 + r.uniform(-40, 60)
        tree = [(x, base - h)]
        for k in range(5):
            yy = base - h + h * (k + 1) / 5
            tree += [(x + h * 0.08 * (k + 1), yy - 10), (x + h * 0.04 * (k + 1), yy - 20)]
        tree += [(x, base)]
        tree += [(x - px + x - x, py) for px, py in []]
        left = [(2 * x - px, py) for px, py in tree[1:-1]][::-1]
        poly = tree + left
        back.append(blob(poly, "#123a5a", seed + 50 + i, 0.6))
        back.append(stroke([(x, base - h), (x + 6, base - h * 0.5)], 3, seed + 70 + i, col=PALE, opacity=0.7))
    L["back"] = ("".join(back), "")
    mid = [blob([(-60, 1500), (W + 60, 1480), (W + 60, H + 60), (-60, H + 60)], "#eaf0ff", seed + 80, 2)]
    mid.append(blob([(900, 1490), (W + 60, 1480), (W + 60, H + 60), (500, H + 60)], "#a8b6ea", seed + 81, 0.6, opacity=0.8))
    for k in range(2):  # sled runner trail
        mid.append(stroke([(200 + k * 90, H + 20), (600 + k * 30, 1900), (760 + k * 20, 1520)], 6, seed + 82 + k, col="#8a96d8", taper=(0, 0.8)))
    mid.append(dash_row((180, 2300), (700, 1600), 18, seed + 84, length=14, col="#8a96d8", opacity=1))
    L["mid"] = ("".join(mid), "")
    fore = [blob([(-60, 2250), (400, 2180), (900, 2260), (W + 60, 2200), (W + 60, H + 60), (-60, H + 60)], "#ffffff", seed + 90, 3)]
    fore.append(contour([(-60, 2250), (400, 2180), (900, 2260), (W + 60, 2200), (W + 60, H + 60), (-60, H + 60)], 3.0, seed + 91, col="#8a96d8"))
    L["fore"] = ("".join(fore), "")
    return L


def sled(seed=3550):
    out = []
    out.append(stroke([(-260, 40), (200, 40), (260, 10), (280, -30)], 8, seed, col=BROWN, taper=(0, 0.2)))
    out.append(shape([(-220, -80), (160, -80), (170, 20), (-230, 20)], "#9a6a3a", seed + 1, 3.6))
    out.append(wood(-220, -80, 160, 20, seed + 2, plank=24))
    out.append(stroke([(-230, -80), (-250, -200)], 8, seed + 3, col=BROWN, taper=(0, 0)))
    out.append(stroke([(-250, -200), (-190, -210)], 8, seed + 4, col=BROWN, taper=(0, 0)))
    out.append(shape([(-140, -150), (60, -150), (60, -80), (-140, -80)], RED, seed + 5, 3.4))  # serum bundle wrapped in red fur
    out.append(fur([(-140, -150), (60, -150), (60, -80), (-140, -80)], 30, seed + 6, direction=0.2, length=9, w=1.3, col=BROWN))
    out.append(stroke([(-140, -116), (60, -116)], 5, seed + 7, col=GOLD))
    return "".join(out)


# ------------------------------------------------------------------ G: Nome 1925, snowy street at dusk
def nome(seed=3600):
    L = {}
    L["sky"] = (sky_band(["#3a2a8c", "#7a3a8c", "#d86a6a", "#f2a65a"], [500, 850, 1150], seed) + stars(seed + 2, 30, 500), "")
    back = []
    r = rng(seed + 10)
    x = -40
    k = 0
    while x < W + 40:
        w = r.uniform(240, 330)
        top = r.uniform(900, 1080)
        col = [RED, TEAL, GOLD_D, BLUE][k % 4]
        back.append(shape([(x, top), (x + w, top), (x + w, 1560), (x, 1560)], col, seed + 20 + k, 4.2))
        back.append(wood(x, top, x + w, 1560, seed + 30 + k, plank=34))
        back.append(blob([(x + w * 0.7, top), (x + w, top), (x + w, 1560), (x + w * 0.85, 1560)], "#2a1e5a", seed + 40 + k, 0.4, opacity=0.6))
        back.append(blob([(x - 10, top - 20), (x + w + 10, top - 20), (x + w + 10, top + 10), (x - 10, top + 10)], "#ffffff", seed + 50 + k, 1.5))
        for j in range(2):
            wx = x + 40 + j * (w - 140)
            back.append(shape([(wx, top + 150), (wx + 90, top + 150), (wx + 90, top + 280), (wx, top + 280)], "#ffcf6b", seed + 60 + k * 2 + j, 3.2))
            back.append(stroke([(wx + 45, top + 150), (wx + 45, top + 280)], 3, seed + 70 + k * 2 + j))
        x += w
        k += 1
    # church steeple with bell
    back.append(shape([(1180, 520), (1300, 520), (1300, 900), (1180, 900)], PALE, seed + 90, 4.0))
    back.append(shape([(1160, 520), (1240, 360), (1320, 520)], RED, seed + 91, 4.0))
    back.append(shape([(1210, 600), (1270, 600), (1282, 680), (1198, 680)], GOLD, seed + 92, 3.4))
    back.append(glint(1222, 618, 12))
    L["back"] = ("".join(back), "")
    mid = [blob([(-60, 1550), (W + 60, 1540), (W + 60, H + 60), (-60, H + 60)], "#f4f6ff", seed + 100, 2)]
    mid.append(blob([(-60, 1550), (600, 1545), (200, H + 60), (-60, H + 60)], "#a8b6ea", seed + 101, 0.6, opacity=0.8))
    mid.append(dash_row((-40, 1900), (W + 40, 1880), 22, seed + 102, length=26, col="#a8b6ea", opacity=1))
    L["mid"] = ("".join(mid), "")
    L["fore"] = ("", "")
    return L


# ------------------------------------------------------------------ H: world map (route of the expedition) + countdown backdrop
def mapa2(seed=3700):
    L = {}
    L["sky"] = (rect(-50, -50, W + 50, H + 50, "#5a2a18", seed) + wood(-50, -50, W + 50, H + 50, seed + 1, plank=120), "")
    out = []
    paper = [(80, 260), (1420, 240), (1440, 2260), (60, 2280)]
    out.append(shape(paper, PALE, seed + 2, 4.4))
    out.append(blob([(160, 330), (1350, 320), (1370, 2190), (140, 2210)], "#7fb0e8", seed + 3, 1.0))
    r = rng(seed + 4)
    for i in range(40):
        x, y = r.uniform(200, 1300), r.uniform(380, 2150)
        out.append(fine([(x, y), (x + 14, y - 5), (x + 28, y)], 1.6, seed + 10 + i, col=BLUE_D, opacity=0.7))
    lands = {
        "americas_n": [(160, 400), (700, 380), (720, 600), (600, 760), (520, 900), (440, 960), (360, 860), (260, 720), (160, 620)],
        "americas_s": [(540, 1100), (760, 1090), (880, 1260), (800, 1500), (690, 1850), (630, 2120), (590, 1800), (520, 1300)],
        "europe": [(1060, 420), (1340, 400), (1350, 700), (1230, 760), (1120, 720), (1060, 600)],
        "africa": [(1080, 840), (1340, 820), (1350, 1200), (1260, 1500), (1180, 1560), (1100, 1200)],
        "asia_isles": [(250, 1150), (330, 1130), (340, 1230), (260, 1250)],
    }
    for i, (k, poly) in enumerate(lands.items()):
        out.append(shape(poly, ["#9fd08a", "#9fd08a", "#ffd27a", "#f2a65a", "#9fd08a"][i], seed + 60 + i, 3.6))
        out.append(ticks(poly, 30, seed + 70 + i, length=9, angle=0.5, w=1.5, col=TEAL_D, opacity=0.9))
        out.append(dots(poly, 20, seed + 80 + i, r=2.2, col=TEAL_D, opacity=0.6))
    # compass rose
    for k in range(8):
        a = k * math.pi / 4
        rr = 120 if k % 2 == 0 else 60
        out.append(shape([(300, 1900), (300 + math.cos(a + 0.2) * 20, 1900 + math.sin(a + 0.2) * 20), (300 + math.cos(a) * rr, 1900 + math.sin(a) * rr),
                          (300 + math.cos(a - 0.2) * 20, 1900 + math.sin(a - 0.2) * 20)], GOLD if k % 2 == 0 else RED, seed + 90 + k, 2.4))
    out.append(medallion(300, 1900, 26, seed + 99, PALE))
    for k in range(4):  # sea serpent doodle
        out.append(scroll(1000 + k * 60, 1900 + 20 * math.sin(k), 24, seed + 100 + k, col=TEAL_D, w=2.6, flip=1 if k % 2 else -1))
    L["back"] = ("".join(out), "")
    L["mid"] = ("", "")
    L["fore"] = ("", "")
    return L


ROUTE = [(1180, 600), (1000, 760), (800, 900), (640, 960), (560, 900), (470, 920), (400, 960), (330, 1050), (290, 1180)]


def telon(seed=3800):
    """Countdown backdrop: red velvet curtain with brocade + spotlight."""
    L = {}
    out = [rect(-50, -50, W + 50, H + 50, "#8e1f24", seed, 0)]
    for k in range(14):
        x = -40 + k * 115
        out.append(stroke([(x, -40), (x + 10, 1200), (x - 6, H + 40)], 26, seed + k, col="#5e1015", taper=(0, 0), press=0.2, opacity=0.8))
        out.append(stroke([(x + 40, -40), (x + 50, 1200), (x + 40, H + 40)], 10, seed + 30 + k, col="#c84040", taper=(0, 0), opacity=0.6))
    r = rng(seed + 2)
    for i in range(50):
        out.append(scroll(r.uniform(0, W), r.uniform(0, H), 14, seed + 60 + i, col=GOLD_D, w=2.0, flip=1 if i % 2 else -1))
    L["sky"] = ("".join(out), "")
    h, d = halo(750, 1200, 900, "#fff1c8", f"spot{seed}")
    L["back"] = (h, d)
    L["mid"] = ("", "")
    L["fore"] = (shape([(-60, 2150), (W + 60, 2150), (W + 60, H + 60), (-60, H + 60)], "#5a2a18", seed + 90, 4.0) + wood(-60, 2150, W + 60, H + 60, seed + 91, plank=60), "")
    return L


SETS2 = {"mar": mar, "mar_deck": lambda: mar(3001, ship=False), "orfanato": orfanato, "cocina": cocina, "cuba": cuba, "africa": africa, "alaska": alaska, "nome": nome,
         "mapa2": mapa2, "telon": telon}


import sets as _sets
_sets.SETS.update(SETS2)


ROUTE_AK = [(1150, 1500), (1000, 1380), (880, 1300), (760, 1180), (620, 1120), (480, 1060), (350, 1000)]


def mapa_alaska(seed=3900):
    L = {}
    L["sky"] = (rect(-50, -50, W + 50, H + 50, "#5a2a18", seed) + wood(-50, -50, W + 50, H + 50, seed + 1, plank=120), "")
    out = [shape([(80, 260), (1420, 240), (1440, 2260), (60, 2280)], PALE, seed + 2, 4.4)]
    out.append(blob([(160, 330), (1350, 320), (1370, 2190), (140, 2210)], "#9fc6ee", seed + 3, 1.0))
    land = [(300, 500), (1300, 480), (1340, 1900), (1000, 1800), (800, 1700), (600, 1500), (420, 1300), (200, 1200), (180, 900), (260, 700)]
    out.append(shape(land, "#eef2ff", seed + 4, 4.0))
    out.append(ticks(land, 60, seed + 5, length=10, angle=0.4, w=1.5, col=BLUE, opacity=0.7))
    for i in range(16):  # tiny spruce marks
        r = rng(seed + 10 + i)
        x, y = r.uniform(500, 1250), r.uniform(600, 1600)
        out.append(blob([(x - 10, y), (x, y - 30), (x + 10, y)], TEAL_D, seed + 20 + i, 0.3))
    for (x, y) in (ROUTE_AK[0], ROUTE_AK[-1]):
        out.append(medallion(x, y, 20, seed + 40 + int(x), RED))
    out.append(f'<text x="{ROUTE_AK[-1][0]}" y="{ROUTE_AK[-1][1] - 40}" text-anchor="middle" font-family="DejaVu Serif" font-weight="bold" font-size="56" fill="{BROWN}">NOME</text>')
    out.append(f'<text x="{ROUTE_AK[0][0]}" y="{ROUTE_AK[0][1] + 80}" text-anchor="middle" font-family="DejaVu Serif" font-weight="bold" font-size="44" fill="{BROWN}">NENANA</text>')
    L["back"] = ("".join(out), "")
    L["mid"] = ("", "")
    L["fore"] = ("", "")
    return L


SETS2["mapa_alaska"] = mapa_alaska
_sets.SETS["mapa_alaska"] = mapa_alaska
