"""Original cast. Each part is drawn in its own local coords with a pivot; returns (svg, defs, bbox, pivot)."""
import math
import numpy as np
from ink import (stroke, fine, contour, blob, shape, ellipse_pts, dot, catmull, clip, dots, ticks, fur, dash_row,
                 plaid, glint, rng, scroll, medallion,
                 INK, FINE, COBALT, SALMON, CREAM, MUSTARD, MOSS, SKIN_SH, SKIN_LT, LILAC)
from face import EXPR, jaw_pts, eye, brow, nose, mouth, barbed_hair, hand

BOOT = "#3a1610"
COBALT_D = "#1e336f"
CREAM_D = "#d6c39c"
MOSS_D = "#3c5229"
MUSTARD_D = "#a87718"


class Part:
    def __init__(self, svg, bbox, pivot, defs=""):
        self.svg, self.bbox, self.pivot, self.defs = svg, bbox, pivot, defs


# =====================================================================
# DON TITO — huge goat farmer, wide straw pava, pale walrus moustache
# =====================================================================
def tito_head(name="neutral", seed=100):
    e = EXPR[name]
    jaw = e["jaw"]
    J = lambda pts: jaw_pts(pts, 92, jaw, ramp=70)
    out, defs = [], ""
    # ears
    for sd in (-1, 1):
        ear = ellipse_pts(sd * 156, 18, 24, 38, 10, rot=sd * 0.2, seed=seed + 5 + sd, lump=0.08)
        out.append(shape(ear, SALMON, seed + 5 + sd, 3.4))
        out.append(fine([(sd * 150, 0), (sd * 164, 14), (sd * 156, 38)], 2.0, seed + 8 + sd))
    head = [(-125, -125), (-146, -45), (-152, 25), (-166, 95), (-150, 158), (-98, 200), (-32, 216), (32, 216),
            (98, 200), (150, 158), (166, 95), (152, 25), (146, -45), (125, -125), (60, -150), (-60, -150)]
    H = J(head)
    out.append(blob(H, SALMON, seed, 0.8))
    # flat cast shadow from the hat brim: hard diagonal edge
    out.append(blob([(-150, -130), (150, -130), (150, -58), (40, -82), (-150, -40)], SKIN_SH, seed + 1, 0.3))
    # jowl/cheek shadow on the right (light comes from viewer-left)
    out.append(blob(J([(95, 60), (160, 40), (166, 100), (148, 160), (96, 200), (110, 140)]), SKIN_SH, seed + 2, 0.4))
    # raised flesh: cheekbones + chin
    for sd in (-1, 1):
        out.append(blob(ellipse_pts(sd * 92, 42, 30, 18, 9, rot=-sd * 0.3), SKIN_LT, seed + 3 + sd, 0.3))
    out.append(blob(J(ellipse_pts(-10, 176, 34, 12, 9)), SKIN_LT, seed + 9, 0.3))
    out.append(contour(H, 4.4, seed, breaks=3))
    # forehead wrinkles that follow the skull
    for i, y in enumerate((-60, -76)):
        out.append(fine([(-70, y + 6), (-20, y - 2), (30, y - 1), (75, y + 7)], 2.0, seed + 30 + i))
    # stubble + pores
    out.append(ticks(J([(-130, 120), (-60, 150), (60, 150), (130, 120), (110, 190), (0, 210), (-110, 190)]), 70, seed + 31,
                     length=5, angle=1.3, spread=0.6, w=1.3, opacity=0.6))
    out.append(dots([(-125, 20), (-60, 30), (-70, 90), (-125, 100)], 22, seed + 32, r=1.1))
    out.append(dots([(60, 30), (125, 20), (125, 100), (70, 90)], 22, seed + 33, r=1.1))
    # nose-to-jowl folds, jowl lines, double chin
    for sd in (-1, 1):
        out.append(stroke(J([(sd * 42, 62), (sd * 70, 110), (sd * 86, 160)]), 3.0, seed + 40 + sd, taper=(0.3, 0.5)))
        out.append(fine(J([(sd * 128, 128), (sd * 122, 160), (sd * 104, 190)]), 2.0, seed + 43 + sd))
        out.append(fine([(sd * 66, 12), (sd * 76, 22)], 1.7, seed + 46 + sd))  # crow's foot
        out.append(fine([(sd * 68, 0), (sd * 80, 4)], 1.7, seed + 48 + sd))
    out.append(stroke(J([(-60, 186), (0, 200), (60, 186)]), 2.8, seed + 50, taper=(0.4, 0.4)))
    out.append(fine(J([(-48, 203), (0, 214), (48, 203)]), 2.0, seed + 51))
    # eyes, brows
    for sd in (-1, 1):
        out.append(eye(sd * 40, -4, 15, e["eye"], sd, seed + 60 + sd * 3, e["look"]))
        out.append(brow(sd * 44, -34, 66, 17, sd, seed + 70 + sd, tilt=e["brow"], raise_=max(e["brow"], 0) * 0.9,
                        col=CREAM, barbs=7))
    out.append(nose(0, 46, 30, seed + 80, flare=e["flare"]))
    # mouth then moustache
    my = 108 + jaw * 0.35
    m, d = mouth(0, my, 74, e["mouth"], seed + 90, jaw, uid="tito")
    out.append(m)
    defs += d
    lift = {"grin": 14, "smirk": 6, "snarl": 10, "shock": 6, "grimace": 8}.get(e["mouth"], 0)
    tw = {"smirk": 8}.get(e["mouth"], 0)
    top = [(-30, 70), (0, 66), (30, 70), (60, 80 - lift + tw), (96, 100 - lift + tw)]
    bot = [(96, 104 - lift + tw), (82, 122 - lift * 1.6 + tw), (52, 104 - lift), (0, 98 - lift), (-52, 104 - lift),
           (-82, 122 - lift * 1.6), (-96, 104 - lift)]
    top = [(-96, 100 - lift), (-60, 80 - lift)] + top
    out.append(barbed_hair(top, bot[::-1][::-1], CREAM, seed + 95, spike=9))
    out.append(ticks([(-70, 86), (70, 86), (60, 100), (-60, 100)], 24, seed + 96, length=9, angle=1.45, spread=0.4, w=1.3,
                     col=CREAM_D, opacity=1))
    # hat: pava (wide straw brim + low crown), cobalt band, woven dash rows
    brim = [(-235, -112), (-150, -142), (0, -150), (150, -142), (235, -112), (160, -96), (0, -100), (-160, -96)]
    crown = [(-118, -132), (-104, -205), (-50, -238), (50, -238), (104, -205), (118, -132)]
    out.append(shape(crown, MUSTARD, seed + 110, 4.2))
    out.append(blob([(40, -236), (104, -205), (118, -132), (60, -134)], MUSTARD_D, seed + 111, 0.3))
    out.append(blob([(-117, -150), (117, -150), (118, -132), (-118, -132)], COBALT, seed + 112, 0.4))
    out.append(shape(brim, MUSTARD, seed + 113, 4.2, breaks=3))
    out.append(blob([(60, -146), (150, -142), (235, -112), (160, -96), (80, -99)], MUSTARD_D, seed + 114, 0.3))
    for i in range(5):
        y = -224 + i * 18
        out.append(dash_row((-100 + i * 2, y), (100 - i * 2, y), 9, seed + 120 + i, length=11, w=1.7))
    for i, y in enumerate((-130, -118, -108)):
        out.append(dash_row((-200 + i * 20, y + 4), (200 - i * 20, y + 4), 16, seed + 130 + i, length=10, w=1.6))
    out.append(fine([(-225, -110), (-120, -100), (0, -104), (120, -100), (225, -110)], 1.8, seed + 140))
    return Part("".join(out), (-250, -260, 250, 290), (0, 205), defs)


def tito_torso(seed=200):
    out, defs = [], ""
    # trousers + boots (legs planted)
    for sd in (-1, 1):
        leg = [(sd * 20, -10), (sd * 150, -20), (sd * 160, 200), (sd * 140, 330), (sd * 40, 330), (sd * 30, 120)]
        out.append(shape(leg, CREAM_D, seed + sd, 4.0))
        out.append(fine([(sd * 90, 40), (sd * 95, 180), (sd * 92, 300)], 1.9, seed + 3 + sd))
        boot = [(sd * 30, 320), (sd * 150, 316), (sd * 190, 360), (sd * 186, 392), (sd * 20, 392)]
        out.append(shape(boot, BOOT, seed + 5 + sd, 4.0))
        out.append(glint(sd * 120, 340, 7, CREAM))
    # patch on the knee
    out.append(shape([(-130, 180), (-70, 176), (-66, 236), (-128, 240)], MOSS, seed + 8, 2.8))
    out.append(dash_row((-128, 182), (-128, 236), 6, seed + 9, length=6))
    # belly: plaid shirt
    body = [(-150, -380), (-190, -260), (-215, -120), (-200, -20), (-120, 20), (0, 30), (120, 20), (200, -20), (215, -120),
            (190, -260), (150, -380), (60, -400), (-60, -400)]
    defs += clip("tito_shirt", body)
    out.append(plaid("tito_shirt", -230, -420, 230, 40, COBALT, CREAM, "#132457", seed + 10, pitch=52, angle=0.08))
    out.append(blob([(60, -390), (190, -260), (215, -120), (200, -20), (120, 20), (110, -150)], COBALT_D, seed + 11, 0.4, opacity=0.55))
    out.append(contour(body, 4.6, seed + 12, breaks=3))
    # buttons strained over the belly + pull creases
    for i in range(6):
        y = -340 + i * 62
        x = 6 * math.sin(i)
        out.append(blob(ellipse_pts(x, y, 7, 7, 8), CREAM, seed + 20 + i, 0.2))
        out.append(contour(ellipse_pts(x, y, 7, 7, 8), 1.8, seed + 30 + i, breaks=1))
        if 1 <= i <= 4:
            out.append(fine([(x + 10, y), (x + 40, y - 14)], 1.8, seed + 40 + i))
            out.append(fine([(x - 10, y), (x - 40, y - 12)], 1.8, seed + 50 + i))
    out.append(stroke([(-4, -390), (4, -200), (-2, 10)], 2.4, seed + 60))
    # belt
    out.append(shape([(-200, -30), (200, -30), (196, 6), (-196, 6)], BOOT, seed + 61, 3.2))
    out.append(shape([(-22, -32), (22, -32), (22, 8), (-22, 8)], MUSTARD, seed + 62, 2.6))
    out.append(glint(12, -20, 8))
    return Part("".join(out), (-240, -430, 240, 410), (0, 0), defs)


def tito_collar(seed=260):
    out = []
    col = [(-150, -10), (-60, -30), (0, 20), (60, -30), (150, -10), (110, 40), (0, 50), (-110, 40)]
    out.append(shape(col, COBALT, seed, 4.0))
    out.append(blob([(-60, -28), (0, 18), (60, -28), (0, -8)], SALMON, seed + 1, 0.2))
    for sd in (-1, 1):
        flap = [(sd * 10, 22), (sd * 70, -26), (sd * 110, 30), (sd * 40, 50)]
        out.append(shape(flap, CREAM, seed + 2 + sd, 3.4))
        out.append(dash_row((sd * 26, 30), (sd * 80, -6), 4, seed + 5 + sd, length=7))
    return Part("".join(out), (-170, -50, 170, 70), (0, 0))


def tito_arm(raised=False, seed=300, side=1):
    """Arm hanging down from shoulder pivot (0,0); wrist at (0,300). Raised variant = bent elbow silhouette."""
    out, defs = [], ""
    if not raised:
        sleeve = [(-52, -10), (52, -10), (58, 80), (54, 150), (-50, 156), (-56, 80)]
        fore = [(-40, 140), (42, 140), (36, 230), (30, 300), (-30, 300), (-38, 230)]
    else:
        sleeve = [(-52, -10), (52, -10), (70, 70), (76, 140), (-34, 154), (-50, 80)]
        fore = [(-30, 140), (70, 130), (54, 220), (34, 300), (-26, 300), (-34, 220)]
    out.append(shape(fore, SALMON, seed, 4.0))
    out.append(blob([(10 * side, 150), (40, 150), (32, 296), (8 * side, 296)], SKIN_SH, seed + 1, 0.3))
    out.append(fur(fore, 40, seed + 2, direction=1.45, length=9, w=1.4, col=FINE, opacity=0.7))
    sid = f"tito_sl_{seed}_{int(raised)}"
    defs += clip(sid, sleeve)
    out.append(plaid(sid, -80, -20, 90, 170, COBALT, CREAM, "#132457", seed + 3, pitch=52, angle=0.08))
    out.append(contour(sleeve, 4.2, seed + 4, breaks=2))
    cuff = [(-56, 136), (58, 134), (60, 162), (-54, 166)]
    out.append(shape(cuff, CREAM, seed + 5, 3.4))
    out.append(fine([(-40, 150), (40, 148)], 1.6, seed + 6))
    return Part("".join(out), (-90, -30, 100, 320), (0, 0), defs)


def tito_hand(kind="open", lit=True, seed=340, side=1):
    return Part(hand(kind, lit, seed, size=1.25, ring=MUSTARD, side=side), (-70, -10, 70, 160), (0, 0))


# =====================================================================
# DOÑA MARI — short, round neighbour; rollers + floral headscarf
# =====================================================================
def mari_head(name="neutral", seed=400):
    e = EXPR[name]
    jaw = e["jaw"]
    J = lambda pts: jaw_pts(pts, 70, jaw * 0.8, ramp=50)
    out, defs = [], ""
    head = [(-110, -70), (-122, 10), (-118, 80), (-90, 140), (-40, 168), (40, 168), (90, 140), (118, 80), (122, 10),
            (110, -70), (60, -110), (-60, -110)]
    H = J(head)
    out.append(blob(H, SALMON, seed, 0.8))
    out.append(blob(J([(60, 20), (122, 10), (118, 80), (90, 140), (40, 165), (70, 90)]), SKIN_SH, seed + 1, 0.3))
    for sd in (-1, 1):
        out.append(blob(ellipse_pts(sd * 66, 52, 24, 15, 9), SKIN_LT, seed + 2 + sd, 0.3))
    out.append(contour(H, 4.2, seed, breaks=3))
    for sd in (-1, 1):
        out.append(stroke(J([(sd * 32, 52), (sd * 50, 92), (sd * 62, 124)]), 2.6, seed + 10 + sd, taper=(0.3, 0.5)))
    out.append(stroke(J([(-44, 150), (0, 160), (44, 150)]), 2.4, seed + 13, taper=(0.4, 0.4)))
    out.append(dots([(-90, 40), (-40, 60), (-50, 100), (-95, 90)], 14, seed + 14))
    for sd in (-1, 1):
        out.append(eye(sd * 30, 10, 12, e["eye"], sd, seed + 20 + sd * 3, e["look"], bags=2))
        out.append(brow(sd * 32, -14, 46, 8, sd, seed + 30 + sd, tilt=e["brow"], raise_=max(e["brow"], 0), col=INK, barbs=3, ink=False))
    out.append(nose(0, 46, 20, seed + 40, flare=e["flare"]))
    m, d = mouth(0, 92 + jaw * 0.3, 54, e["mouth"], seed + 50, jaw, uid="mari")
    out.append(m)
    defs += d
    # mole
    out.append(dot(52, 96, 4, INK, seed + 55))
    # headscarf with florals tied over rollers
    scarf = [(-128, -40), (-132, -110), (-80, -170), (0, -186), (80, -170), (132, -110), (128, -40), (90, -80), (0, -96), (-90, -80)]
    defs += clip("mari_scarf", scarf)
    out.append(blob(scarf, COBALT, seed + 60, 0.6))
    g = ['<g clip-path="url(#mari_scarf)">']
    r = rng(seed + 61)
    for i in range(14):
        fx, fy = r.uniform(-120, 120), r.uniform(-180, -60)
        for k in range(5):
            a = k * 2 * math.pi / 5
            g.append(blob(ellipse_pts(fx + math.cos(a) * 9, fy + math.sin(a) * 9, 7, 5, 7, rot=a), CREAM, seed + 70 + i * 5 + k, 0.2))
        g.append(dot(fx, fy, 4, MUSTARD, seed + 140 + i))
        g.append(fine([(fx + 12, fy + 6), (fx + 24, fy + 2), (fx + 30, fy + 10)], 1.6, seed + 160 + i, col=MOSS, opacity=1))
    g.append("</g>")
    out.append("".join(g))
    out.append(contour(scarf, 4.0, seed + 62, breaks=3))
    # rollers peeking at the brow
    for i, x in enumerate((-80, -40, 0, 40, 80)):
        rr = [(x - 18, -94), (x + 18, -94), (x + 18, -70), (x - 18, -70)]
        out.append(shape(rr, "#e9a8c4" if i % 2 else LILAC, seed + 170 + i, 2.6))
        out.append(dash_row((x - 14, -82), (x + 14, -82), 3, seed + 180 + i, length=5))
    # knot
    out.append(shape([(110, -120), (160, -150), (170, -110), (130, -96)], COBALT, seed + 190, 3.2))
    out.append(shape([(124, -100), (176, -84), (150, -60)], COBALT, seed + 191, 3.2))
    return Part("".join(out), (-180, -200, 190, 230), (0, 165), defs)


def mari_body(seed=500, arms="crossed"):
    out = []
    body = [(-90, -260), (-150, -170), (-175, -40), (-165, 60), (-110, 110), (0, 120), (110, 110), (165, 60), (175, -40),
            (150, -170), (90, -260), (0, -275)]
    out.append(blob(body, MUSTARD, seed, 0.6))
    out.append(blob([(40, -260), (150, -170), (175, -40), (165, 60), (110, 110), (80, -60)], MUSTARD_D, seed + 1, 0.4, opacity=0.8))
    r = rng(seed + 2)
    for i in range(22):  # small floral print
        fx, fy = r.uniform(-150, 150), r.uniform(-240, 90)
        out.append(dot(fx, fy, 6, CREAM, seed + 10 + i))
        out.append(dot(fx, fy, 2.5, "#b44c3b", seed + 40 + i))
    out.append(contour(body, 4.4, seed + 3, breaks=3))
    # apron
    apron = [(-90, -120), (90, -120), (110, 100), (-110, 100)]
    out.append(shape(apron, CREAM, seed + 4, 3.6))
    out.append(dash_row((-100, 90), (100, 90), 12, seed + 5, length=9))
    if arms == "crossed":
        arm = [(-160, -150), (-60, -110), (80, -130), (160, -150), (150, -90), (60, -70), (-80, -70), (-150, -90)]
        out.append(shape(arm, SALMON, seed + 6, 4.0))
        out.append(blob([(20, -120), (160, -150), (150, -90), (60, -74)], SKIN_SH, seed + 7, 0.3))
        for k in range(4):
            out.append(fine([(70 + k * 13, -118), (74 + k * 13, -92)], 1.6, seed + 8 + k))
    # feet
    for sd in (-1, 1):
        out.append(shape([(sd * 30, 100), (sd * 100, 100), (sd * 112, 140), (sd * 24, 140)], BOOT, seed + 20 + sd, 3.4))
    return Part("".join(out), (-190, -290, 190, 160), (0, 0))


# =====================================================================
# JED — thin, tall Texas hunter: long neck, hat, flashlight
# =====================================================================
def jed_head(name="neutral", seed=600):
    e = EXPR[name]
    jaw = e["jaw"]
    J = lambda pts: jaw_pts(pts, 120, jaw, ramp=50, squeeze=0.0)
    out, defs = [], ""
    head = [(-70, -110), (-86, -20), (-80, 60), (-66, 130), (-40, 200), (-12, 236), (14, 236), (40, 200), (66, 130), (80, 60),
            (86, -20), (70, -110), (0, -130)]
    H = J(head)
    out.append(blob(H, SALMON, seed, 0.8))
    defs += clip(f"jedh_{name}", H)
    out.append(f'<g clip-path="url(#jedh_{name})">')
    out.append(blob(J([(30, -60), (86, -20), (80, 60), (66, 130), (40, 200), (14, 236), (34, 120)]), SKIN_SH, seed + 1, 0.3))
    out.append(blob([(-90, -120), (90, -120), (90, -50), (-90, -20)], SKIN_SH, seed + 2, 0.3))
    out.append('</g>')
    out.append(blob(ellipse_pts(-44, 44, 16, 26, 9), SKIN_LT, seed + 3, 0.3))
    out.append(contour(H, 4.0, seed, breaks=3))
    # gaunt cheeks: hollow ticks + long nasolabial folds, adam's apple handled on neck
    for sd in (-1, 1):
        out.append(stroke(J([(sd * 22, 60), (sd * 40, 120), (sd * 44, 180)]), 2.6, seed + 10 + sd, taper=(0.3, 0.5)))
        out.append(fine([(sd * 66, 40), (sd * 58, 80), (sd * 60, 110)], 1.8, seed + 12 + sd))
    for i, y in enumerate((-40, -54)):
        out.append(fine([(-40, y + 4), (0, y - 2), (40, y + 4)], 1.8, seed + 20 + i))
    for sd in (-1, 1):
        out.append(eye(sd * 28, 10, 12, e["eye"], sd, seed + 30 + sd * 3, e["look"]))
        out.append(brow(sd * 30, -16, 42, 9, sd, seed + 40 + sd, tilt=e["brow"], raise_=max(e["brow"], 0), col=BOOT, barbs=4))
    # long thin nose
    out.append(nose(0, 62, 17, seed + 50, flare=e["flare"]))
    m, d = mouth(0, 146 + jaw * 0.3, 46, e["mouth"], seed + 60, jaw, uid="jed")
    out.append(m)
    defs += d
    # dark goatee: solid barbed
    out.append(barbed_hair([(-20, 190 + jaw), (0, 186 + jaw), (20, 190 + jaw)], [(-20, 190 + jaw), (-10, 222 + jaw), (10, 222 + jaw), (20, 190 + jaw)],
                           BOOT, seed + 70, spike=7, every=1))
    out.append(ticks(J([(-60, 130), (60, 130), (40, 210), (-40, 210)]), 40, seed + 71, length=4, angle=1.4, w=1.2, opacity=0.6))
    # cowboy hat: cobalt, dented crown, upturned brim
    crown = [(-60, -110), (-64, -200), (-20, -184), (0, -200), (20, -184), (64, -200), (60, -110)]
    out.append(shape(crown, COBALT, seed + 80, 4.0))
    out.append(blob([(10, -190), (64, -200), (60, -110), (20, -112)], COBALT_D, seed + 81, 0.3))
    out.append(blob([(-62, -128), (62, -128), (60, -110), (-60, -110)], MUSTARD, seed + 82, 0.3))
    brim = [(-150, -150), (-90, -112), (0, -100), (90, -112), (150, -150), (110, -96), (0, -82), (-110, -96)]
    out.append(shape(brim, COBALT, seed + 83, 4.0, breaks=3))
    out.append(fine([(-40, -170), (-30, -130)], 1.8, seed + 84))
    return Part("".join(out), (-170, -220, 170, 300), (0, 230), defs)


def jed_body(seed=700):
    out, defs = [], ""
    # long neck with adam's apple
    neck = [(-22, -560), (22, -560), (26, -470), (-26, -470)]
    out.append(shape(neck, SALMON, seed, 3.4))
    out.append(fine([(-4, -520), (6, -510), (-2, -498)], 1.8, seed + 1))
    # skinny torso: denim jacket with sheepskin collar
    body = [(-70, -480), (-96, -400), (-86, -220), (-80, -60), (80, -60), (86, -220), (96, -400), (70, -480), (0, -470)]
    out.append(shape(body, COBALT, seed + 2, 4.2, breaks=3))
    out.append(blob([(20, -470), (96, -400), (86, -220), (80, -60), (34, -60)], COBALT_D, seed + 3, 0.3))
    out.append(dash_row((0, -460), (0, -70), 18, seed + 4, length=10, col=CREAM, opacity=0.9))
    for sd in (-1, 1):
        out.append(shape([(sd * 20, -480), (sd * 90, -470), (sd * 70, -400), (sd * 10, -430)], CREAM, seed + 5 + sd, 3.0))
        out.append(fur([(sd * 20, -478), (sd * 88, -470), (sd * 70, -404), (sd * 12, -430)], 18, seed + 7 + sd, direction=1.2, length=7, w=1.3, col=FINE))
    # stick legs: jeans + boots
    for sd in (-1, 1):
        leg = [(sd * 10, -70), (sd * 78, -70), (sd * 66, 280), (sd * 22, 280)]
        out.append(shape(leg, COBALT_D, seed + 10 + sd, 3.8))
        out.append(shape([(sd * 16, 270), (sd * 74, 270), (sd * 104, 320), (sd * 12, 322)], BOOT, seed + 12 + sd, 3.6))
        out.append(glint(sd * 70, 296, 6, CREAM))
    out.append(shape([(-82, -76), (82, -76), (82, -54), (-82, -54)], BOOT, seed + 14, 3.0))
    out.append(shape([(-16, -80), (16, -80), (16, -50), (-16, -50)], MUSTARD, seed + 15, 2.4))
    return Part("".join(out), (-130, -580, 130, 340), (0, 0), defs)


def jed_arm(seed=760, prop="flashlight"):
    out = []
    sleeve = [(-26, -6), (26, -6), (30, 160), (22, 300), (-22, 300), (-30, 160)]
    out.append(shape(sleeve, COBALT, seed, 3.8))
    out.append(fine([(-20, 150), (20, 156)], 1.8, seed + 1))
    if prop == "flashlight":
        body = [(-14, 300), (14, 300), (16, 400), (-16, 400)]
        out.append(shape(body, "#55606e", seed + 2, 3.2))
        out.append(shape([(-26, 400), (26, 400), (22, 430), (-22, 430)], "#55606e", seed + 3, 3.2))
        out.append(blob([(-20, 428), (20, 428), (16, 436), (-16, 436)], CREAM, seed + 4, 0.2))
        out.append(glint(0, 432, 12))
    elif prop == "rifle":
        body = [(-8, 220), (8, 220), (10, 540), (-10, 540)]
        out.append(shape(body, BOOT, seed + 5, 3.0))
        out.append(shape([(-12, 140), (12, 140), (22, 230), (-20, 230)], "#7b3b1e", seed + 6, 3.0))
        out.append(glint(0, 500, 9))
    return Part("".join(out), (-40, -20, 40, 560), (0, 0))


# =====================================================================
# THE LAB TECH — short, bald, round goggles (extra, fewer marks)
# =====================================================================
def tech(seed=800, name="neutral"):
    e = EXPR[name]
    out, defs = [], ""
    coat = [(-80, -150), (-110, 0), (-110, 160), (110, 160), (110, 0), (80, -150), (0, -160)]
    out.append(shape(coat, CREAM, seed, 4.0))
    out.append(blob([(20, -150), (80, -150), (110, 0), (110, 160), (40, 160)], CREAM_D, seed + 1, 0.3))
    out.append(stroke([(0, -150), (4, 0), (0, 160)], 2.4, seed + 2))
    head = ellipse_pts(0, -250, 92, 100, 14, seed=seed + 3, lump=0.05)
    out.append(blob(head, SALMON, seed + 4, 0.6))
    out.append(blob([(30, -330), (90, -260), (70, -180), (20, -160), (50, -250)], SKIN_SH, seed + 5, 0.3))
    out.append(blob(ellipse_pts(-30, -320, 26, 14, 9), SKIN_LT, seed + 6, 0.2))
    out.append(contour(head, 4.0, seed + 7, breaks=2))
    for sd in (-1, 1):
        out.append(eye(sd * 28, -258, 11, e["eye"], sd, seed + 10 + sd * 3, e["look"], bags=1))
        g = ellipse_pts(sd * 28, -258, 26, 24, 12)
        out.append(contour(g, 4.2, seed + 20 + sd, col=INK))
        out.append(blob(ellipse_pts(sd * 28 - 8, -268, 5, 8, 7), "#ffffff", seed + 22 + sd, 0.1, opacity=0.6))
    out.append(stroke([(-2, -260), (2, -264)], 3.0, seed + 30))
    out.append(nose(0, -222, 13, seed + 31))
    m, d = mouth(0, -190, 36, e["mouth"], seed + 32, e["jaw"], uid="tech")
    out.append(m)
    defs += d
    for sd in (-1, 1):
        out.append(barbed_hair([(sd * 95, -290), (sd * 85, -230)], [(sd * 85, -230), (sd * 70, -250), (sd * 75, -290)], CREAM, seed + 40 + sd, spike=5, every=1))
    return Part("".join(out), (-140, -370, 140, 190), (0, 160), defs)


# =====================================================================
# EL CHUPACABRAS (as imagined) — hunched biped, dorsal quills, huge eyes
# =====================================================================
CHUPA = "#3d4f63"
CHUPA_D = "#26313f"


def chupa(seed=900, pose="stand", name="neutral"):
    out, defs = [], ""
    r = rng(seed)
    lean = {"stand": 0, "lunge": 40, "crouch": 20}[pose]
    # tail
    out.append(stroke([(-40, 120), (-140, 160), (-220, 120), (-260, 60)], 22, seed + 1, col=CHUPA, taper=(0.0, 0.9), press=0.2))
    body = [(-60, -40 + lean * 0.2), (-80, 60), (-50, 160), (40, 170), (80, 80), (70, -40), (40, -140 + lean), (-10, -170 + lean), (-50, -120)]
    out.append(blob(body, CHUPA, seed + 2, 0.8))
    out.append(blob([(20, -150 + lean), (70, -40), (80, 80), (40, 170), (30, 40)], CHUPA_D, seed + 3, 0.4))
    out.append(contour(body, 4.4, seed + 4, breaks=3))
    out.append(ticks(body, 50, seed + 5, length=7, angle=0.9, spread=0.3, w=1.5, col=INK, opacity=0.5))
    # dorsal quills: a row of barbed spikes down the spine
    for i in range(9):
        t = i / 8
        bx = -50 + t * -20 + 10 * math.sin(t * 3)
        by = -150 + lean * (1 - t) + t * 280
        h = 70 * (1 - abs(t - 0.35)) + 20
        q = [(bx + 4, by - 10), (bx - h * 0.95, by - h * 0.55 + 20 * t), (bx - 2, by + 22)]
        out.append(shape(q, MUSTARD if i % 2 else MUSTARD_D, seed + 10 + i, 2.6, jit=0.3, breaks=1))
    # legs: digitigrade
    for sd, dx in ((-1, -30), (1, 30)):
        leg = [(dx - 30, 130), (dx + 30, 120), (dx + 40, 220), (dx + 20, 300), (dx - 10, 300), (dx - 6, 220)]
        out.append(shape(leg, CHUPA, seed + 30 + sd, 4.0))
        for k in range(3):
            out.append(stroke([(dx + k * 10 - 10, 298), (dx + k * 12 - 4, 326), (dx + k * 14, 336)], 4.4, seed + 34 + k + sd * 3, taper=(0.1, 0.9), press=0.2))
    # head: big skull, enormous lilac eyes, lipless jaw with needle teeth
    hx, hy = 30 + lean * 0.8, -210 + lean
    skull = ellipse_pts(hx, hy, 82, 70, 14, seed=seed + 40, lump=0.07)
    out.append(blob(skull, CHUPA, seed + 41, 0.6))
    out.append(blob(ellipse_pts(hx + 30, hy + 10, 40, 50, 10), CHUPA_D, seed + 42, 0.3))
    out.append(contour(skull, 4.4, seed + 43, breaks=2))
    shock = name == "shock"
    for sd in (-1, 1):
        ex, ey = hx + sd * 34, hy - 6
        er = 30 if not shock else 34
        e = ellipse_pts(ex, ey, er, er * 0.8, 14, rot=-sd * 0.35)
        out.append(blob(e, LILAC, seed + 50 + sd, 0.3))
        out.append(contour(e, 3.4, seed + 52 + sd, breaks=1))
        out.append(blob(ellipse_pts(ex, ey + 2, 3.5 if not shock else 2.5, 10, 8), INK, seed + 54 + sd, 0.1))
        out.append(stroke([(ex - sd * er * 1.1, ey - er * 0.2), (ex, ey - er * 0.95), (ex + sd * er * 1.0, ey - er * 0.5)], 4.6, seed + 56 + sd))
    for sd in (-1, 1):
        out.append(dot(hx + sd * 8, hy + 34, 4, INK, seed + 60 + sd))
    # mouth with needle teeth
    mo = [(hx - 40, hy + 46), (hx, hy + 52), (hx + 40, hy + 46), (hx + 30, hy + 70), (hx, hy + 76), (hx - 30, hy + 70)]
    out.append(blob(mo, "#3b0c09", seed + 62, 0.3))
    for k in range(7):
        tx = hx - 32 + k * 10.5
        out.append(blob([(tx - 3, hy + 48), (tx + 3, hy + 48), (tx, hy + 62)], "#fbf3df", seed + 63 + k, 0.1))
        out.append(blob([(tx + 2, hy + 74), (tx + 8, hy + 74), (tx + 5, hy + 62)], "#fbf3df", seed + 70 + k, 0.1))
    out.append(contour(mo, 3.0, seed + 80, breaks=1))
    # arms with long claws
    for sd, ax in ((-1, -40), (1, 60)):
        a0 = (ax, -60 + lean * 0.5)
        arm = [(a0[0] - 14, a0[1]), (a0[0] + 14, a0[1]), (a0[0] + sd * 40 + 12, a0[1] + 110), (a0[0] + sd * 40 - 12, a0[1] + 110)]
        out.append(shape(arm, CHUPA, seed + 90 + sd, 3.8))
        for k in range(3):
            cx0 = a0[0] + sd * 40 + (k - 1) * 9
            out.append(stroke([(cx0, a0[1] + 106), (cx0 + sd * 6, a0[1] + 150), (cx0 + sd * 22, a0[1] + 176)], 5.0, seed + 93 + k + sd * 4,
                              taper=(0.05, 0.95), press=0.2))
            out.append(glint(cx0 + sd * 18, a0[1] + 170, 5))
    return Part("".join(out), (-290, -320, 230, 360), (0, 300), defs)


# =====================================================================
# MANGY COYOTE — gaunt, bare patchy skin, sad
# =====================================================================
MANGE = "#a8846e"


def coyote(seed=1000, name="neutral"):
    out = []
    body = [(-170, -30), (-120, -70), (0, -78), (110, -80), (160, -60), (170, 0), (120, 40), (0, 30), (-130, 30), (-180, 10)]
    out.append(blob(body, MANGE, seed, 0.9))
    out.append(blob([(-120, 0), (0, 10), (120, 20), (120, 40), (0, 30), (-130, 30)], SKIN_SH, seed + 1, 0.5, opacity=0.65))
    # patchy fur remnants + bare spots
    for i, (px, py) in enumerate([(-130, -40), (-40, -60), (60, -66)]):
        patch = ellipse_pts(px, py, 34, 16, 10, seed=seed + 10 + i, lump=0.2)
        out.append(blob(patch, CREAM_D, seed + 12 + i, 0.9))
        out.append(fur(patch, 14, seed + 15 + i, direction=0.3, length=9, w=1.4))
    out.append(dots(body, 40, seed + 20, r=1.6, col=SKIN_SH, opacity=0.8))
    for k in range(6):  # ribs
        x = -60 + k * 22
        out.append(fine([(x, -50), (x + 6, -20), (x + 2, 8)], 1.8, seed + 30 + k))
    out.append(contour(body, 4.2, seed + 2, breaks=3))
    for i, lx in enumerate((-140, -100, 100, 140)):
        leg = [(lx - 10, 10), (lx + 12, 10), (lx + 8, 130), (lx + 14, 150), (lx - 8, 150), (lx - 8, 130)]
        out.append(shape(leg, MANGE, seed + 40 + i, 3.6))
    out.append(stroke([(-170, -20), (-230, 10), (-260, 70)], 16, seed + 50, col=MANGE, taper=(0, 0.95), press=0.1))
    out.append(stroke([(-170, -20), (-230, 10), (-260, 70)], 3.0, seed + 51, taper=(0.1, 0.9)))
    # head
    hd = [(140, -60), (190, -120), (210, -150), (226, -116), (250, -100), (320, -80), (330, -60), (250, -40), (180, -20)]
    out.append(shape(hd, MANGE, seed + 60, 4.2))
    for ex in (200, 228):  # ears
        out.append(shape([(ex - 12, -110), (ex, -180), (ex + 16, -108)], MANGE, seed + 61 + ex, 3.4))
        out.append(blob([(ex - 4, -116), (ex + 1, -162), (ex + 8, -114)], SKIN_SH, seed + 63 + ex, 0.2))
    out.append(eye(240, -90, 9, "sad" if name != "shock" else "shock", 1, seed + 70, (0.3, 0.3), skin=MANGE, bags=1))
    out.append(dot(328, -72, 7, INK, seed + 71))
    out.append(fine([(270, -54), (300, -50), (320, -58)], 1.8, seed + 72))
    return Part("".join(out), (-280, -200, 350, 170), (0, 150))


# =====================================================================
# Animals: sheep + bait goat
# =====================================================================
def sheep(seed=1100, dead=False):
    out = []
    wool = []
    r = rng(seed)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        rr = 1 + 0.12 * (i % 2)
        wool.append((math.cos(a) * 120 * rr, math.sin(a) * 70 * rr))
    out.append(shape(wool, CREAM, seed, 3.8, breaks=3))
    out.append(blob([(-120, 20), (120, 20), (100, 60), (-100, 60)], CREAM_D, seed + 1, 0.6, opacity=0.8))
    for i in range(30):
        x, y = r.uniform(-100, 100), r.uniform(-55, 50)
        out.append(fine([(x - 5, y + 2), (x, y - 4), (x + 5, y + 2)], 1.6, seed + 10 + i))
    if dead:
        head = ellipse_pts(150, 40, 38, 24, 10, rot=0.5)
        out.append(shape(head, "#3a2a24", seed + 50, 3.4))
        out.append(stroke([(140, 36), (152, 42), (164, 38)], 2.4, seed + 51))  # closed eye
        for k, x in enumerate((-60, -10, 40, 90)):
            out.append(stroke([(x, 50), (x + 30 - k * 10, 90), (x + 40 - k * 6, 120)], 9, seed + 52 + k, col="#3a2a24", taper=(0, 0.6)))
        # the three puncture marks on the chest
        for k in range(3):
            out.append(dot(70 + k * 14, 20 + (k % 2) * 8, 5, "#3b0c09", seed + 60 + k))
    else:
        head = ellipse_pts(130, -40, 30, 40, 10, rot=-0.4)
        out.append(shape(head, "#3a2a24", seed + 50, 3.4))
        out.append(eye(138, -52, 6, "open", 1, seed + 53, (0.2, 0), skin="#3a2a24", bags=0))
        for x in (-70, -30, 40, 80):
            out.append(shape([(x - 8, 50), (x + 8, 50), (x + 6, 130), (x - 6, 130)], "#3a2a24", seed + 60 + x, 2.8))
    return Part("".join(out), (-150, -110, 210, 150), (0, 130))


def goat(seed=1200):
    out = []
    body = [(-110, -40), (90, -50), (120, 0), (90, 50), (-100, 50), (-130, 0)]
    out.append(shape(body, CREAM, seed, 4.0))
    out.append(blob([(-100, 20), (90, 20), (90, 50), (-100, 50)], CREAM_D, seed + 1, 0.4))
    out.append(fur(body, 40, seed + 2, direction=1.3, length=11, w=1.5, col=FINE))
    for x in (-90, -60, 60, 90):
        out.append(shape([(x - 7, 40), (x + 7, 40), (x + 5, 140), (x - 5, 140)], CREAM_D, seed + 10 + x, 2.8))
        out.append(blob([(x - 7, 128), (x + 7, 128), (x + 6, 142), (x - 6, 142)], BOOT, seed + 20 + x, 0.2))
    hd = [(90, -40), (130, -110), (170, -110), (190, -60), (160, -30)]
    out.append(shape(hd, CREAM, seed + 30, 3.8))
    out.append(stroke([(132, -108), (110, -160), (80, -170)], 10, seed + 31, col=MUSTARD_D, taper=(0, 0.9)))
    out.append(stroke([(132, -108), (110, -160), (80, -170)], 2.4, seed + 32, taper=(0.1, 0.9)))
    out.append(eye(160, -82, 7, "open", 1, seed + 33, (0.4, 0), skin=CREAM, bags=0))
    out.append(barbed_hair([(170, -40), (184, -50)], [(184, -50), (178, -10), (168, -14)], CREAM_D, seed + 34, spike=7, every=1))
    out.append(stroke([(-110, -30), (-140, -60)], 4, seed + 35))
    return Part("".join(out), (-160, -190, 210, 160), (0, 140))


# =====================================================================
# WITNESS — featureless silhouette against the screen glow
# =====================================================================
def witness(seed=1300):
    out = []
    sil = [(-120, 260), (-130, 120), (-90, 40), (-60, 10), (-70, -60), (-60, -140), (0, -175), (60, -140), (72, -60), (60, 10),
           (90, 40), (130, 120), (120, 260)]
    out.append(blob(sil, COBALT_D, seed, 0.8))
    out.append(stroke([(-60, -140), (0, -178), (60, -140), (74, -60)], 4.0, seed + 1, col=SALMON, taper=(0.2, 0.4)))
    out.append(barbed_hair([(-78, -120), (0, -190), (78, -120)], [(78, -120), (84, -30), (60, 30), (-60, 30), (-84, -30), (-78, -120)][::-1][::-1],
                           INK, seed + 2, spike=10, every=1, ink=False))
    return Part("".join(out), (-160, -220, 160, 280), (0, 260))
