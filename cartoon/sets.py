"""Locations, each in sky/back/mid/fore layers. World units: 1 unit = 1 output px at zoom 1."""
import math
import numpy as np
from ink import (stroke, fine, contour, blob, shape, ellipse_pts, dot, clip, dots, ticks, fur, dash_row, crack, masonry,
                 wood, scroll, medallion, glint, rng, INK, FINE, COBALT, SALMON, CREAM, MUSTARD, MOSS, SKIN_SH, LILAC)

W, H = 1500, 2500
WINDOWS = {}

NIGHT = dict(sky0="#16275a", sky1="#1f3577", sky2="#2c4a9e", lit="#e48f84", lit2="#c9706a", sh="#22386f", sh2="#1a2b58",
             ground="#3b4e2c", ground_sh="#22324a", moon="#f6ecd2")
DAY = dict(sky0="#a9c4e6", sky1="#bcd2ec", sky2="#d4e2f0", lit="#f2d29c", lit2="#e7b77c", sh="#8a83c0", sh2="#6f6aa8",
           ground="#8ea055", ground_sh="#6c6aa2", moon="#fff6dc")


def rect(x0, y0, x1, y1, col, seed=0, jit=0.6):
    return blob([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, seed, jit)


def halo(cx, cy, r, col, uid):
    d = (f'<radialGradient id="{uid}"><stop offset="0" stop-color="{col}" stop-opacity="0.55"/>'
         f'<stop offset="0.45" stop-color="{col}" stop-opacity="0.18"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{uid})"/>', d


def sky(p, seed, moon=(1050, 420), stars=True):
    out, defs = [rect(-50, -50, W + 50, H + 50, p["sky0"], seed, 0)], ""
    out.append(blob([(-50, 700), (W + 50, 620), (W + 50, H), (-50, H)], p["sky1"], seed + 1, 2))
    out.append(blob([(-50, 1050), (W + 50, 980), (W + 50, H), (-50, H)], p["sky2"], seed + 2, 2))
    if moon:
        h, d = halo(moon[0], moon[1], 330, p["moon"], f"halo{seed}")
        out.append(h)
        defs += d
        m = ellipse_pts(*moon, 86, 86, 18)
        out.append(blob(m, p["moon"], seed + 3, 0.5))
        out.append(contour(m, 2.4, seed + 4, col=FINE, opacity=0.6))
        for k, (dx, dy, rr) in enumerate([(-24, -14, 14), (20, 22, 10), (30, -30, 7)]):
            out.append(blob(ellipse_pts(moon[0] + dx, moon[1] + dy, rr, rr * 0.8, 9), "#e7dcbc", seed + 5 + k, 0.4))
    if stars:
        r = rng(seed + 9)
        for i in range(60):
            x, y = r.uniform(0, W), r.uniform(0, 1000)
            out.append(dot(x, y, r.uniform(1.2, 2.6), "#f3e5c6", seed + 20 + i, opacity=r.uniform(0.4, 0.9)))
    return "".join(out), defs


def palm(x, y, h, seed, col, lean=0.1):
    out = []
    top = (x + lean * h, y - h)
    out.append(stroke([(x, y), (x + lean * h * 0.4, y - h * 0.5), top], 26, seed, col=col, taper=(0.0, 0.3), press=0.1, wob=1.5))
    for i in range(8):
        a = -math.pi / 2 + (i - 3.5) * 0.42
        L = h * 0.42
        tip = (top[0] + math.cos(a) * L, top[1] + math.sin(a) * L + L * 0.35)
        mid = (top[0] + math.cos(a) * L * 0.55, top[1] + math.sin(a) * L * 0.55 - 20)
        out.append(stroke([top, mid, tip], 30, seed + i + 1, col=col, taper=(0.1, 0.95), press=0.25, wob=2))
    return "".join(out)


# -------------------------------------------------------------- A: hillside farm at night
def loma(p=NIGHT, seed=2000):
    L = {}
    L["sky"] = sky(p, seed)
    back = []
    back.append(blob([(-60, 1250), (300, 1050), (700, 1150), (1100, 980), (1560, 1120), (1560, H), (-60, H)], "#24356a", seed + 10, 3))
    back.append(blob([(-60, 1380), (400, 1230), (900, 1320), (1560, 1240), (1560, H), (-60, H)], "#2b4250", seed + 11, 3))
    back.append(stroke([(-60, 1250), (300, 1050), (700, 1150), (1100, 980), (1560, 1120)], 3.0, seed + 12, col=FINE, opacity=0.6))
    for i, x in enumerate((140, 1240, 1380)):
        back.append(palm(x, 1330, 420 + 60 * i, seed + 20 + i * 10, "#1b2850", lean=0.08 * (1 if i % 2 else -1)))
    L["back"] = ("".join(back), "")
    mid = []
    # ground: lit (salmon from the window) vs cobalt shadow split with a hard diagonal
    mid.append(blob([(-60, 1560), (600, 1500), (1560, 1540), (1560, H), (-60, H)], p["ground"], seed + 30, 2))
    mid.append(blob([(700, 1520), (1560, 1540), (1560, H), (1150, H)], p["ground_sh"], seed + 31, 1))
    mid.append(ticks([(-60, 1580), (1560, 1580), (1560, 2400), (-60, 2400)], 160, seed + 32, length=12, angle=-1.5, spread=0.4,
                     w=1.8, col=INK, opacity=0.5))
    # casita: wooden walls on stilts, zinc roof, warm window
    hx0, hx1, hy0, hy1 = 760, 1320, 1120, 1480
    mid.append(shape([(hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1)], "#7d4a33", seed + 40, 4.2))
    mid.append(wood(hx0, hy0, hx1, hy1, seed + 41, plank=44, horizontal=False, w=2.0))
    mid.append(blob([(1060, hy0), (hx1, hy0), (hx1, hy1), (1180, hy1)], "#1d2b55", seed + 42, 0.6, opacity=0.6))
    roof = [(720, 1130), (1040, 930), (1360, 1130)]
    mid.append(shape(roof + [(1360, 1150), (720, 1150)], "#6f7a8c", seed + 43, 4.2))
    for k in range(9):
        x = 760 + k * 66
        mid.append(fine([(x, 1140 - min(k, 8 - k) * 0 - 10), (1040 + (x - 1040) * 0.2, 960)], 1.6, seed + 44 + k))
    mid.append(blob([(1040, 930), (1360, 1130), (1360, 1150), (1040, 1150)], "#3d4566", seed + 55, 0.4, opacity=0.7))
    win = [(840, 1200), (980, 1200), (980, 1330), (840, 1330)]
    mid.append(shape(win, "#f6c48a", seed + 56, 4.0))
    mid.append(stroke([(910, 1200), (910, 1330)], 4, seed + 57))
    mid.append(stroke([(840, 1265), (980, 1265)], 4, seed + 58))
    h, d = halo(910, 1265, 260, "#f6a07a", f"wh{seed}")
    mid.append(h)
    mid.append(glint(950, 1225, 12))
    for sx in (790, 1290):
        mid.append(shape([(sx - 12, hy1), (sx + 12, hy1), (sx + 12, 1580), (sx - 12, 1580)], "#5a3423", seed + 60 + sx, 3.0))
    # corral fence (left) with plank seams
    for k in range(7):
        x = 40 + k * 110
        mid.append(shape([(x - 12, 1440), (x + 12, 1440), (x + 12, 1640), (x - 12, 1640)], "#8a5a3c", seed + 70 + k, 3.0))
    for y in (1480, 1560):
        mid.append(shape([(20, y), (740, y - 10), (740, y + 22), (20, y + 32)], "#9b6a46", seed + 80 + y, 3.2))
        mid.append(dash_row((40, y + 12), (720, y + 4), 14, seed + 81 + y, length=14))
    L["mid"] = ("".join(mid), d)
    fore = []
    for i, x in enumerate((-40, 260, 1180, 1480)):
        fore.append(blob([(x - 160, 2500), (x - 90, 2120), (x, 2000), (x + 70, 2140), (x + 170, 2500)], "#1b2a44", seed + 90 + i, 3))
        fore.append(fur([(x - 120, 2480), (x - 60, 2150), (x, 2040), (x + 50, 2160), (x + 120, 2480)], 30, seed + 95 + i,
                        direction=-1.4, length=22, w=2.2, col=INK, opacity=0.8))
    L["fore"] = ("".join(fore), "")
    return L


# -------------------------------------------------------------- B: village street (night / dawn)
def pueblo(p=NIGHT, seed=2100):
    L = {}
    L["sky"] = sky(p, seed, moon=(320, 520) if p is NIGHT else None, stars=p is NIGHT)
    back = []
    r = rng(seed)
    x = -40
    k = 0
    while x < W + 40:
        w = r.uniform(240, 340)
        top = r.uniform(900, 1060)
        col = [p["lit"], CREAM if p is DAY else "#c9887e", "#8fa2d6" if p is DAY else "#6a74a6"][k % 3]
        back.append(shape([(x, top), (x + w, top), (x + w, 1600), (x, 1600)], col, seed + 10 + k, 4.0))
        back.append(blob([(x + w * 0.62, top), (x + w, top), (x + w, 1600), (x + w * 0.85, 1600)], p["sh"], seed + 30 + k, 0.4, opacity=0.85))
        back.append(masonry(x + 10, top + 40, x + w - 10, 1590, seed + 40 + k, course=46, w=1.8, col=FINE, opacity=0.45))
        back.append(crack(x + w * 0.3, top + 60, seed + 60 + k, 90, 1.4, 2, 2.0))
        # shuttered window with louvre ticks
        wx, wy = x + w * 0.22, top + 120
        WINDOWS.setdefault(seed, []).append((wx, wy))
        back.append(shape([(wx, wy), (wx + 110, wy), (wx + 110, wy + 170), (wx, wy + 170)], COBALT if k % 2 else MOSS, seed + 70 + k, 3.4))
        for j in range(8):
            back.append(fine([(wx + 8, wy + 16 + j * 19), (wx + 102, wy + 14 + j * 19)], 1.8, seed + 80 + k * 10 + j))
        back.append(stroke([(wx + 55, wy), (wx + 55, wy + 170)], 3, seed + 90 + k))
        # roof cornice
        back.append(shape([(x - 10, top - 30), (x + w + 10, top - 30), (x + w + 10, top + 6), (x - 10, top + 6)], "#b46a4c", seed + 95 + k, 3.4))
        x += w
        k += 1
    L["back"] = ("".join(back), "")
    mid, defs = [], ""
    mid.append(blob([(-60, 1590), (W + 60, 1590), (W + 60, H), (-60, H)], "#a0826a" if p is DAY else "#5a5470", seed + 100, 1))
    mid.append(blob([(-60, 1590), (700, 1590), (300, H), (-60, H)], p["sh"], seed + 101, 0.5, opacity=0.8))
    mid.append(dash_row((-40, 1800), (W + 40, 1780), 24, seed + 102, length=30, w=2.2))
    mid.append(dash_row((-40, 2100), (W + 40, 2080), 18, seed + 103, length=40, w=2.4))
    # street lamp with glint
    mid.append(stroke([(1240, 1600), (1240, 1000), (1300, 960)], 12, seed + 110, taper=(0, 0.05), press=0.1))
    mid.append(shape([(1270, 950), (1330, 950), (1320, 1010), (1280, 1010)], MUSTARD, seed + 111, 3.4))
    if p is NIGHT:
        h, d = halo(1300, 990, 300, "#f6a07a", f"lh{seed}")
        mid.append(h)
        defs += d
    mid.append(glint(1300, 985, 16))
    L["mid"] = ("".join(mid), defs)
    fore = []
    fore.append(blob([(-60, 2300), (W + 60, 2260), (W + 60, H + 50), (-60, H + 50)], "#2a2540", seed + 120, 3))
    for i in range(5):
        x = 80 + i * 330
        fore.append(blob(ellipse_pts(x, 2300, 90, 40, 10, seed=seed + 121 + i, lump=0.2), "#3a3350", seed + 130 + i, 1))
        fore.append(contour(ellipse_pts(x, 2300, 90, 40, 10, seed=seed + 121 + i, lump=0.2), 3.0, seed + 140 + i))
    L["fore"] = ("".join(fore), "")
    return L


def cage(seed=2150, open_door=False):
    """Bait cage prop, ~360 wide. pivot bottom-center."""
    out = []
    out.append(shape([(-190, -20), (190, -20), (200, 10), (-200, 10)], "#7d4a33", seed, 3.4))
    out.append(wood(-190, -20, 190, 10, seed + 1, plank=30))
    for k in range(10):
        x = -170 + k * 38
        out.append(stroke([(x, -20), (x + 2, -300)], 5.0, seed + 10 + k, taper=(0.02, 0.02), press=0.1, col="#c9b48a"))
    for y in (-300, -160):
        out.append(stroke([(-185, y), (185, y)], 6.0, seed + 30 + y, taper=(0.02, 0.02), col="#c9b48a"))
    out.append(glint(120, -296, 10))
    if open_door:
        out.append(stroke([(190, -300), (300, -180), (300, -20)], 5, seed + 40, col="#c9b48a"))
    return out and "".join(out)


# -------------------------------------------------------------- C: old map insert
def mapa(seed=2200):
    L = {}
    L["sky"] = (rect(-50, -50, W + 50, H + 50, "#4a2a1c", seed) + wood(-50, -50, W + 50, H + 50, seed + 1, plank=120), "")
    out = []
    paper = [(120, 360), (1380, 330), (1400, 2160), (100, 2190)]
    out.append(shape(paper, CREAM, seed + 2, 4.0))
    out.append(blob([(900, 330), (1380, 330), (1400, 2160), (1100, 2170)], "#e2cfa6", seed + 3, 0.6))
    sea = [(160, 400), (1340, 380), (1360, 2120), (140, 2140)]
    out.append(blob(sea, "#9fb3dc", seed + 4, 1.0, opacity=0.7))
    for i in range(30):
        r = rng(seed + 5 + i)
        x, y = r.uniform(200, 1300), r.uniform(450, 2080)
        out.append(fine([(x, y), (x + 12, y - 4), (x + 24, y)], 1.6, seed + 40 + i, col=COBALT, opacity=0.6))
    # crude land masses: north america/mexico/texas, the caribbean island, south america (chile strip)
    na = [(160, 400), (900, 390), (880, 560), (760, 640), (620, 760), (560, 900), (470, 1000), (380, 900), (300, 760), (160, 700)]
    sa = [(640, 1150), (860, 1140), (980, 1280), (900, 1500), (780, 1800), (700, 2100), (640, 2120), (630, 1800), (600, 1400)]
    pr = [(1010, 930), (1080, 925), (1085, 950), (1012, 955)]
    for i, poly in enumerate((na, sa, pr)):
        out.append(shape(poly, "#d9c08a", seed + 80 + i, 3.6))
        out.append(ticks(poly, 30 if i < 2 else 2, seed + 90 + i, length=8, angle=0.5, w=1.4))
    out.append(shape([(940, 920), (1000, 910), (1004, 930), (946, 938)], "#d9c08a", seed + 99, 2.6))  # hispaniola-ish
    # texas border dash
    out.append(dash_row((300, 640), (560, 700), 8, seed + 100, length=14, w=2.2, col=INK, opacity=0.8))
    L["back"] = ("".join(out), "")
    L["mid"] = ("", "")
    L["fore"] = ("", "")
    return L


# -------------------------------------------------------------- D: texas scrub desert at night
def desierto(p=NIGHT, seed=2300):
    L = {}
    L["sky"] = sky(p, seed, moon=(380, 460))
    back = []
    for i, (x0, x1, top) in enumerate([(-60, 520, 1080), (700, 1300, 1000), (1200, 1580, 1160)]):
        mesa = [(x0, 1450), (x0 + 60, top), (x1 - 60, top - 10), (x1, 1450)]
        back.append(blob(mesa, "#7a4c66", seed + 10 + i, 2))
        back.append(blob([((x0 + x1) / 2, top), (x1 - 60, top - 10), (x1, 1450), ((x0 + x1) / 2 + 40, 1450)], p["sh2"], seed + 20 + i, 0.6))
        back.append(contour(mesa, 3.0, seed + 30 + i, col=FINE, opacity=0.7))
        for j in range(4):
            back.append(fine([(x0 + 80 + j * 90, top + 60 + j * 40), (x0 + 140 + j * 90, top + 70 + j * 40)], 1.8, seed + 40 + i * 5 + j))
    L["back"] = ("".join(back), "")
    mid = []
    mid.append(blob([(-60, 1440), (W + 60, 1420), (W + 60, H), (-60, H)], "#9b6a5a", seed + 50, 2))
    mid.append(blob([(800, 1430), (W + 60, 1420), (W + 60, H), (1100, H)], p["sh"], seed + 51, 1))
    mid.append(dots([(-60, 1460), (W + 60, 1440), (W + 60, 2400), (-60, 2400)], 220, seed + 52, r=1.8, col=INK, opacity=0.4))
    # saguaro-free scrub: prickly pear + barbed-wire fence
    for i, x in enumerate((180, 1260)):
        for j, (dx, dy, rr) in enumerate([(0, 0, 60), (-50, -70, 44), (50, -80, 40)]):
            pad = ellipse_pts(x + dx, 1560 + dy, rr * 0.7, rr, 12, rot=dx * 0.006)
            mid.append(shape(pad, MOSS, seed + 60 + i * 5 + j, 3.4))
            mid.append(dots(pad, 8, seed + 70 + i * 5 + j, r=2, col=CREAM, opacity=0.9))
    for k in range(6):
        x = 100 + k * 260
        mid.append(stroke([(x, 1640), (x + 4, 1460)], 9, seed + 80 + k, col="#5a3423", taper=(0, 0.1)))
    for y in (1500, 1560):
        mid.append(stroke([(60, y), (1450, y + 10)], 2.2, seed + 90 + y, col=INK, taper=(0, 0)))
        for k in range(24):
            x = 90 + k * 58
            mid.append(fine([(x - 5, y - 5 + k * 0.4), (x + 5, y + 5 + k * 0.4)], 1.6, seed + 100 + k + y))
    L["mid"] = ("".join(mid), "")
    fore = [blob([(-60, 2250), (500, 2180), (1000, 2240), (W + 60, 2200), (W + 60, H + 50), (-60, H + 50)], "#3a2440", seed + 120, 3)]
    fore.append(fur([(-60, 2260), (W + 60, 2210), (W + 60, 2400), (-60, 2400)], 80, seed + 121, direction=-1.4, length=24, w=2.2))
    L["fore"] = ("".join(fore), "")
    return L


# -------------------------------------------------------------- E: lab interior (cool room, warm shaft)
def lab(seed=2400):
    L = {}
    room = [rect(-50, -50, W + 50, H + 50, "#33498a", seed, 0)]
    room.append(masonry(-40, 100, W + 40, 1500, seed + 1, course=60, w=2.0, col=INK, opacity=0.35, brick=150))
    room.append(blob([(-50, 1500), (W + 50, 1500), (W + 50, H + 50), (-50, H + 50)], "#28396e", seed + 2, 0))
    room.append(wood(-50, 1500, W + 50, H + 50, seed + 3, plank=90))
    L["sky"] = ("".join(room), "")
    back = []
    # window (left) + the one warm shaft crossing the floor diagonally
    back.append(shape([(80, 380), (420, 380), (420, 900), (80, 900)], "#f5d8a0", seed + 10, 4.2))
    back.append(stroke([(250, 380), (250, 900)], 6, seed + 11))
    back.append(stroke([(80, 640), (420, 640)], 6, seed + 12))
    back.append(blob([(80, 380), (420, 380), (1500, 1700), (1500, 2500), (700, 2500)], "#f2b783", seed + 13, 1.5, opacity=0.42))
    # shelves with jars
    for s, y in enumerate((520, 820)):
        back.append(shape([(760, y), (1420, y), (1420, y + 24), (760, y + 24)], "#7d4a33", seed + 20 + s, 3.2))
        for j in range(6):
            jx = 800 + j * 104
            jar = [(jx, y), (jx + 70, y), (jx + 74, y - 110), (jx + 60, y - 130), (jx + 10, y - 130), (jx - 4, y - 110)]
            back.append(shape(jar, ["#9fb3dc", "#c9d6a0", "#e9b8a0"][j % 3], seed + 30 + s * 10 + j, 3.0))
            back.append(blob([(jx + 10, y - 60), (jx + 60, y - 60), (jx + 64, y - 8), (jx + 6, y - 8)], MOSS if j % 2 else MUSTARD, seed + 50 + s * 10 + j, 0.4, opacity=0.6))
            back.append(glint(jx + 20, y - 100, 7))
            back.append(blob([(jx + 6, y - 50), (jx + 64, y - 50), (jx + 64, y - 30), (jx + 6, y - 30)], CREAM, seed + 70 + j + s * 10, 0.2))
    L["back"] = ("".join(back), "")
    mid = []
    # steel table
    mid.append(shape([(140, 1560), (1360, 1560), (1380, 1620), (120, 1620)], "#9aa6b8", seed + 80, 4.2))
    mid.append(blob([(800, 1560), (1360, 1560), (1380, 1620), (900, 1620)], "#6c7890", seed + 81, 0.3))
    for x in (180, 1300):
        mid.append(shape([(x - 14, 1620), (x + 14, 1620), (x + 14, 2050), (x - 14, 2050)], "#6c7890", seed + 82 + x, 3.2))
    mid.append(glint(400, 1572, 14))
    # microscope
    mid.append(shape([(1150, 1560), (1260, 1560), (1250, 1530), (1160, 1530)], INK, seed + 90, 2))
    mid.append(stroke([(1205, 1530), (1180, 1380), (1230, 1300)], 22, seed + 91, col="#2a3550", taper=(0, 0.1), press=0.1))
    mid.append(glint(1232, 1300, 9))
    L["mid"] = ("".join(mid), "")
    L["fore"] = ("", "")
    return L


# -------------------------------------------------------------- F: movie theatre
def cine(seed=2500):
    L = {}
    room = [rect(-50, -50, W + 50, H + 50, "#1a2550", seed, 0)]
    # brocade walls: scrolls + medallions
    r = rng(seed + 1)
    for i in range(10):
        for j in range(14):
            x, y = 40 + i * 150 + (j % 2) * 75, 60 + j * 120
            if 250 < x < 1250 and 250 < y < 1150:
                continue
            room.append(scroll(x, y, 18, seed + 10 + i * 20 + j, col="#3c4c8a", w=2.0, flip=1 if j % 2 else -1))
            if (i + j) % 3 == 0:
                room.append(medallion(x + 40, y + 40, 16, seed + 400 + i * 20 + j, "#26346a", col="#3c4c8a"))
    L["sky"] = ("".join(room), "")
    back, defs = [], ""
    # the glowing screen (salmon/cream) + curtains
    scr = [(260, 260), (1240, 240), (1250, 1140), (250, 1150)]
    h, d = halo(750, 700, 900, "#f3c6a8", f"sg{seed}")
    back.append(h)
    defs += d
    back.append(shape(scr, "#f4e1c8", seed + 20, 4.0))
    back.append(blob([(260, 260), (1240, 240), (1245, 400), (255, 420)], "#f0cdb4", seed + 21, 1, opacity=0.7))
    for sd, x in ((-1, 150), (1, 1350)):
        cur = [(x - 160, -50), (x + 160, -50), (x + 120 * -sd + 10, 1300), (x - 40 * sd, 1350), (x - 160, 1300)] if sd < 0 else \
              [(x - 160, -50), (x + 160, -50), (x + 160, 1300), (x + 40, 1350), (x - 130, 1300)]
        back.append(shape(cur, "#8e2a2a", seed + 30 + sd, 4.0))
        for k in range(5):
            fx = x - 120 + k * 60
            back.append(stroke([(fx, -40), (fx + 6, 600), (fx - 4, 1280)], 3.2, seed + 40 + k + sd * 10, col="#4d140a", opacity=0.8))
    back.append(shape([(-50, -50), (W + 50, -50), (W + 50, 150), (-50, 190)], "#8e2a2a", seed + 60, 4.0))
    for k in range(12):
        back.append(medallion(60 + k * 125, 90, 22, seed + 61 + k, MUSTARD))
    L["back"] = ("".join(back), defs)
    mid = []
    # rows of seats seen from behind, cobalt shadow, salmon rim light
    for row in range(3):
        y = 1500 + row * 240
        for k in range(8):
            x = -40 + k * 200 + (row % 2) * 100
            seat = [(x, y), (x + 170, y), (x + 176, y + 230), (x - 6, y + 230)]
            mid.append(shape(seat, "#3a2a5a", seed + 100 + row * 10 + k, 3.6))
            mid.append(stroke([(x + 6, y + 4), (x + 85, y - 6), (x + 164, y + 4)], 4.0, seed + 140 + row * 10 + k, col="#e48f84", taper=(0.3, 0.3)))
    L["mid"] = ("".join(mid), "")
    fore = [blob([(-60, 2250), (W + 60, 2250), (W + 60, H + 50), (-60, H + 50)], "#120e22", seed + 200, 1)]
    L["fore"] = ("".join(fore), "")
    return L


# -------------------------------------------------------------- G: house interior at night (barred door, radio)
def casa(seed=2600):
    L = {}
    room = [rect(-50, -50, W + 50, H + 50, "#2a3f7e", seed, 0), wood(-50, -50, W + 50, 1600, seed + 1, plank=70, horizontal=False)]
    room.append(blob([(-50, 1600), (W + 50, 1600), (W + 50, H + 50), (-50, H + 50)], "#22336a", seed + 2, 0))
    room.append(wood(-50, 1600, W + 50, H + 50, seed + 3, plank=80))
    L["sky"] = ("".join(room), "")
    back, defs = [], ""
    # door with cross bar
    door = [(820, 560), (1260, 560), (1260, 1610), (820, 1610)]
    back.append(shape(door, "#7d4a33", seed + 10, 4.4))
    back.append(wood(820, 560, 1260, 1610, seed + 11, plank=70, horizontal=False, w=2.2))
    back.append(blob([(1100, 560), (1260, 560), (1260, 1610), (1180, 1610)], "#3d2a3a", seed + 12, 0.4, opacity=0.6))
    back.append(glint(860, 1080, 10))
    # window with moon (cool) and table lamp (the warm shaft)
    back.append(shape([(140, 500), (500, 500), (500, 900), (140, 900)], "#1b2e66", seed + 20, 4.2))
    back.append(blob(ellipse_pts(380, 600, 40, 40, 12), "#f6ecd2", seed + 21, 0.3))
    back.append(stroke([(320, 500), (320, 900)], 6, seed + 22))
    back.append(stroke([(140, 700), (500, 700)], 6, seed + 23))
    back.append(blob([(420, 1500), (560, 1500), (1500, 2500), (40, 2500)], "#f2a77f", seed + 24, 1.5, opacity=0.35))
    L["back"] = ("".join(back), defs)
    mid = []
    # table + radio + lamp
    mid.append(shape([(140, 1440), (760, 1440), (760, 1480), (140, 1480)], "#7d4a33", seed + 30, 3.8))
    mid.append(shape([(170, 1480), (200, 1480), (200, 1900), (170, 1900)], "#5a3423", seed + 31, 3.0))
    mid.append(shape([(700, 1480), (730, 1480), (730, 1900), (700, 1900)], "#5a3423", seed + 32, 3.0))
    radio = [(380, 1250), (700, 1250), (712, 1440), (368, 1440)]
    mid.append(shape(radio, "#8e4a2a", seed + 33, 4.0))
    mid.append(shape([(410, 1280), (560, 1280), (560, 1410), (410, 1410)], CREAM, seed + 34, 3.0))
    for k in range(7):
        mid.append(fine([(420, 1294 + k * 17), (550, 1294 + k * 17)], 1.6, seed + 35 + k))
    for k, cx in enumerate((620, 670)):
        mid.append(shape(ellipse_pts(cx, 1330, 18, 18, 10), MUSTARD, seed + 45 + k, 2.8))
    mid.append(stroke([(690, 1250), (760, 1060)], 3.0, seed + 47))
    mid.append(shape([(220, 1440), (300, 1440), (290, 1330), (230, 1330)], MUSTARD, seed + 48, 3.0))
    mid.append(shape([(190, 1330), (330, 1330), (300, 1240), (220, 1240)], "#f6c48a", seed + 49, 3.4))
    h, d = halo(260, 1300, 360, "#f6a07a", f"lamp{seed}")
    mid.append(h)
    mid.append(glint(262, 1300, 14))
    L["mid"] = ("".join(mid), d)
    L["fore"] = ("", "")
    return L


SETS = {"loma": loma, "pueblo": pueblo, "pueblo_dia": lambda: pueblo(DAY, 2101), "mapa": mapa, "desierto": desierto,
        "lab": lab, "cine": cine, "casa": casa}
