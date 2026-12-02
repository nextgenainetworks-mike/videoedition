"""Story 2 cast (vaccine missions): generic head/body builders + per-character specs. Vivid locked palette."""
import math
import numpy as np
import face as F
from ink import (stroke, fine, contour, blob, shape, ellipse_pts, dot, catmull, clip, dots, ticks, fur, dash_row, plaid,
                 glint, rng, scroll, medallion, INK, FINE, LILAC)
from cast import Part

# ---------------- locked palette (story 2) ----------------
BLUE = "#2747b5"      # ultramarine
SKIN = "#ef6a4a"      # shared skin, hot orange-red
PALE = "#f4e6cf"      # cream
TEAL = "#1f9a7a"      # emerald accent
GOLD = "#f2b233"      # saffron accent
SKIN_SH = "#b23f2b"
SKIN_LT = "#ffa58c"
BLUE_D, TEAL_D, GOLD_D, PALE_D = "#182d78", "#126650", "#b77c12", "#d9c3a0"
BROWN = "#3a1a10"
HAIR_D = "#2a1410"

F.SALMON, F.SKIN_SH, F.SKIN_LT = SKIN, SKIN_SH, SKIN_LT


def setup_face_palette():
    F.SALMON, F.SKIN_SH, F.SKIN_LT = SKIN, SKIN_SH, SKIN_LT


# =====================================================================
# generic head
# =====================================================================
def head(sp, name="neutral", seed=0):
    """sp: dict spec. Local coords: features around (0,0); pivot at sp['pivot']."""
    setup_face_palette()
    e = F.EXPR[name]
    jaw = e["jaw"] * sp.get("jawk", 1.0)
    my = sp["mouth_y"]
    J = lambda pts: F.jaw_pts(pts, my - 14, jaw, ramp=sp.get("jaw_ramp", 60), squeeze=sp.get("squeeze", 0.06))
    out, defs = [], ""
    uid = f"{sp['id']}_{name}"
    if "back_hair" in sp:
        out.append(sp["back_hair"](J, e, seed))
    for sd in (-1, 1):
        ex, ey, ew, eh = sp["ear"]
        ear = ellipse_pts(sd * ex, ey, ew, eh, 10, rot=sd * 0.2, seed=seed + 5 + sd, lump=0.08)
        out.append(shape(ear, SKIN, seed + 5 + sd, 3.4))
        out.append(blob(ellipse_pts(sd * ex, ey + 2, ew * 0.45, eh * 0.6, 8), SKIN_SH, seed + 8 + sd, 0.3))
        out.append(fine([(sd * (ex - ew * 0.3), ey - eh * 0.5), (sd * (ex + ew * 0.35), ey - eh * 0.2), (sd * ex, ey + eh * 0.5)], 2.0, seed + 9 + sd))
    H = J(sp["outline"])
    out.append(blob(H, SKIN, seed, 0.8))
    defs += clip("hd_" + uid, H)
    g = [f'<g clip-path="url(#hd_{uid})">']
    xs = np.array(sp["outline"])[:, 0]
    ys = np.array(sp["outline"])[:, 1]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max() + jaw
    # hard diagonal shadow on the right, light from upper-left
    g.append(blob([(x1 * 0.62, y0 - 20), (x1 + 30, y0 - 20), (x1 + 30, y1 + 30), (x1 * 0.42, y1 + 30), (x1 * 0.66, (y0 + y1) / 2)],
                  SKIN_SH, seed + 1, 0.4))
    if sp.get("hat_shadow"):
        g.append(blob([(x0 - 20, y0 - 20), (x1 + 20, y0 - 20), (x1 + 20, sp["hat_shadow"] - 25), (x0 - 20, sp["hat_shadow"] + 15)], SKIN_SH, seed + 2, 0.3))
    # raised flesh: cheekbones, forehead, chin
    cx = sp["eye_dx"] * 1.9
    for sd in (-1, 1):
        g.append(blob(ellipse_pts(sd * cx, sp["eye_y"] + sp["eye_s"] * 3.2, sp["eye_s"] * 1.9, sp["eye_s"] * 1.1, 9, rot=-sd * 0.3),
                      SKIN_LT, seed + 3 + sd, 0.3, opacity=0.85))
    g.append(blob(ellipse_pts(-sp["eye_dx"] * 0.6, y0 + (sp["eye_y"] - y0) * 0.45, sp["eye_dx"] * 0.9, sp["eye_s"] * 0.9, 9),
                  SKIN_LT, seed + 6, 0.3, opacity=0.7))
    g.append(blob(J(ellipse_pts(-6, y1 - jaw - (y1 - jaw - my) * 0.35, sp["mouth_w"] * 0.4, 9, 9)), SKIN_LT, seed + 7, 0.3, opacity=0.8))
    if sp.get("blush"):
        for sd in (-1, 1):
            g.append(blob(ellipse_pts(sd * cx * 1.05, sp["eye_y"] + sp["eye_s"] * 4.2, sp["eye_s"] * 1.6, sp["eye_s"] * 0.9, 9), "#ff8f86", seed + 30 + sd, 0.3, opacity=0.7))
    g.append("</g>")
    out.append("".join(g))
    out.append(contour(H, sp.get("inkw", 4.4), seed, breaks=3))
    age = sp.get("age", 1)
    ey, es, edx = sp["eye_y"], sp["eye_s"], sp["eye_dx"]
    # forehead wrinkles following the skull
    for i in range(age + (1 if age else 0)):
        y = ey - es * (3.2 + i * 1.2)
        if y > y0 + 20:
            out.append(fine([(-edx * 1.8, y + 6), (-edx * 0.5, y - 2), (edx * 0.6, y - 1), (edx * 1.8, y + 7)], 1.9, seed + 30 + i))
    # stubble / pores / freckles
    lower = J([(x0 * 0.8, my - 10), (x1 * 0.8, my - 10), (x1 * 0.6, y1 - jaw - 10), (0, y1 - jaw), (x0 * 0.6, y1 - jaw - 10)])
    if sp.get("stubble"):
        out.append(ticks(lower, sp["stubble"], seed + 31, length=5, angle=1.3, spread=0.6, w=1.3, opacity=0.6))
    for sd in (-1, 1):
        cheek = [(sd * edx * 1.0, ey + es * 2), (sd * x1 * 0.85, ey + es * 1.5), (sd * x1 * 0.8, my), (sd * edx * 1.0, my - 5)]
        if sp.get("freckles"):
            out.append(dots(cheek, sp["freckles"], seed + 32 + sd, r=2.2, col="#9a3420", opacity=0.75))
        else:
            out.append(dots(cheek, 10 + 8 * age, seed + 32 + sd, r=1.1))
    # nose-to-jowl folds, jowls, chins, crow's feet
    for sd in (-1, 1):
        if age >= 1:
            out.append(stroke(J([(sd * sp["nose_s"] * 1.2, sp["nose_y"] + sp["nose_s"] * 0.6), (sd * edx * 1.5, my + 10),
                                 (sd * edx * 1.9, my + 40 + age * 8)]), 2.6, seed + 40 + sd, taper=(0.3, 0.5)))
            out.append(fine([(sd * edx * 1.6, ey + 2), (sd * edx * 1.9, ey + 8)], 1.7, seed + 46 + sd))
            out.append(fine([(sd * edx * 1.6, ey - 8), (sd * edx * 1.95, ey - 6)], 1.7, seed + 48 + sd))
        if sp.get("jowls"):
            out.append(fine(J([(sd * x1 * 0.8, my + 10), (sd * x1 * 0.76, my + 45), (sd * x1 * 0.62, y1 - jaw - 15)]), 2.0, seed + 43 + sd))
    if sp.get("jowls"):
        out.append(stroke(J([(-sp["mouth_w"] * 0.8, y1 - jaw - 30 + jaw), (0, y1 - 18), (sp["mouth_w"] * 0.8, y1 - jaw - 30 + jaw)]), 2.6, seed + 50, taper=(0.4, 0.4)))
        out.append(fine(J([(-sp["mouth_w"] * 0.6, y1 - 12), (0, y1 - 4), (sp["mouth_w"] * 0.6, y1 - 12)]), 2.0, seed + 51))
    # eyes + brows
    for sd in (-1, 1):
        out.append(F.eye(sd * edx, ey, es, e["eye"], sd, seed + 60 + sd * 3, e["look"], skin=SKIN, bags=sp.get("bags", 2)))
        out.append(F.brow(sd * (edx + 2), ey - es * 2.1, edx * 1.5, es * sp.get("brow_th", 1.0), sd, seed + 70 + sd,
                          tilt=e["brow"], raise_=max(e["brow"], 0) * 0.9, col=sp.get("brow_col", HAIR_D), barbs=sp.get("brow_barbs", 5),
                          ink=sp.get("brow_ink", True)))
    if sp.get("glasses"):
        for sd in (-1, 1):
            gp = ellipse_pts(sd * edx, ey + 2, es * 2.1, es * 1.8, 14)
            out.append(blob(gp, "#cfe3ff", seed + 80 + sd, 0.2, opacity=0.22))
            out.append(contour(gp, 3.6, seed + 82 + sd, breaks=2))
            out.append(stroke([(sd * edx * 0.1 + sd * es * -0.0, ey - es * 0.2), (sd * edx - sd * es * 2.1, ey - es * 0.1)], 3.0, seed + 84 + sd))
            out.append(stroke([(sd * (edx + es * 2.1), ey), (sd * x1 * 0.95, ey - 4)], 3.0, seed + 86 + sd))
            out.append(blob(ellipse_pts(sd * edx - es * 0.9, ey - es * 0.6, es * 0.35, es * 0.6, 7, rot=0.4), "#ffffff", seed + 88 + sd, 0.1, opacity=0.7))
    out.append(F.nose(0, sp["nose_y"], sp["nose_s"], seed + 90, flare=e["flare"], skin=SKIN))
    m, d = F.mouth(0, my + jaw * 0.35, sp["mouth_w"], e["mouth"], seed + 95, jaw, uid=uid, skin=SKIN, lip=SKIN_SH)
    out.append(m)
    defs += d
    if "facial" in sp:
        out.append(sp["facial"](J, e, jaw, seed + 100))
    if "hair" in sp:
        out.append(sp["hair"](J, e, seed + 120))
    return Part("".join(out), sp["bbox"], sp["pivot"], defs)


# ---------------- hair / hats / facial hair helpers ----------------
def walrus(cx, y, w, col, lift_map=None):
    def f(J, e, jaw, seed):
        lift = {"grin": 12, "smirk": 5, "snarl": 9, "shock": 4, "grimace": 7}.get(e["mouth"], 0)
        top = [(-w, y + 22 - lift), (-w * 0.6, y + 6 - lift), (-w * 0.3, y), (0, y - 3), (w * 0.3, y), (w * 0.6, y + 6 - lift), (w, y + 22 - lift)]
        bot = [(-w, y + 26 - lift), (-w * 0.85, y + 44 - lift * 1.5), (-w * 0.5, y + 28 - lift), (0, y + 24 - lift), (w * 0.5, y + 28 - lift),
               (w * 0.85, y + 44 - lift * 1.5), (w, y + 26 - lift)]
        s = F.barbed_hair(top, bot, col, seed, spike=9)
        s += ticks([(-w * 0.8, y + 10), (w * 0.8, y + 10), (w * 0.6, y + 22), (-w * 0.6, y + 22)], 26, seed + 2, length=9, angle=1.4,
                   spread=0.4, w=1.3, col="#ffffff" if col == HAIR_D else FINE, opacity=0.35)
        return s
    return f


def small_mustache(y, w, col=HAIR_D):
    def f(J, e, jaw, seed):
        lift = {"grin": 8, "smirk": 4, "snarl": 6, "shock": 3}.get(e["mouth"], 0)
        top = [(-w, y + 10 - lift), (-w * 0.4, y), (0, y + 2), (w * 0.4, y), (w, y + 10 - lift)]
        bot = [(-w, y + 12 - lift), (-w * 0.4, y + 16 - lift), (0, y + 12 - lift), (w * 0.4, y + 16 - lift), (w, y + 12 - lift)]
        return F.barbed_hair(top, bot, col, seed, spike=5, every=1)
    return f


# =====================================================================
# CHARACTER HEAD SPECS
# =====================================================================
def _salk_hair(J, e, seed):
    out = []
    for sd in (-1, 1):  # receding dark hair at the temples, wavy top
        top = [(sd * 118, -40), (sd * 112, -130), (sd * 70, -175)]
        bot = [(sd * 70, -175), (sd * 96, -120), (sd * 104, -40)]
        out.append(F.barbed_hair(top, bot, HAIR_D, seed + sd, spike=7, every=1))
    tuft = [(-60, -190), (-20, -214), (30, -210), (70, -186)]
    out.append(F.barbed_hair(tuft, [(-60, -190), (-10, -196), (40, -194), (70, -186)], HAIR_D, seed + 5, spike=6, every=1))
    out.append(fine([(-30, -150), (0, -158), (30, -150)], 1.8, seed + 6))
    return "".join(out)


SALK = dict(id="salk", outline=[(-100, -150), (-118, -60), (-112, 40), (-96, 120), (-60, 170), (0, 186), (60, 170), (96, 120), (112, 40),
                                (118, -60), (100, -150), (50, -200), (-50, -200)],
            ear=(120, 10, 20, 34), eye_y=-6, eye_dx=34, eye_s=12, nose_y=40, nose_s=22, mouth_y=102, mouth_w=56, age=1,
            glasses=True, bags=2, brow_col=HAIR_D, brow_th=0.8, hair=_salk_hair, bbox=(-150, -230, 150, 250), pivot=(0, 180), stubble=30)


def _reed_cap(J, e, seed):
    out = []
    crown = [(-120, -130), (-110, -220), (-60, -250), (60, -250), (110, -220), (120, -130)]
    out.append(shape(crown, GOLD_D, seed, 4.2))
    out.append(blob([(30, -248), (110, -220), (120, -130), (60, -132)], "#8a5a10", seed + 1, 0.3))
    out.append(fine([(0, -246), (-6, -150)], 2.0, seed + 2))  # crease
    out.append(blob([(-122, -150), (122, -150), (122, -130), (-122, -130)], BROWN, seed + 3, 0.3))
    brim = [(-210, -125), (-120, -150), (0, -154), (120, -150), (210, -125), (120, -112), (0, -110), (-120, -112)]
    out.append(shape(brim, GOLD_D, seed + 4, 4.2, breaks=3))
    out.append(blob([(40, -150), (120, -150), (210, -125), (120, -114)], "#8a5a10", seed + 5, 0.3))
    out.append(medallion(0, -170, 13, seed + 6, GOLD))
    return "".join(out)


REED = dict(id="reed", outline=[(-130, -120), (-150, -30), (-150, 60), (-138, 130), (-90, 182), (0, 198), (90, 182), (138, 130), (150, 60),
                                (150, -30), (130, -120), (60, -160), (-60, -160)],
            ear=(150, 20, 22, 36), eye_y=0, eye_dx=40, eye_s=13, nose_y=48, nose_s=27, mouth_y=120, mouth_w=64, age=2, jowls=True,
            brow_col=HAIR_D, brow_th=1.1, facial=walrus(0, 82, 96, HAIR_D), hair=_reed_cap, hat_shadow=-70,
            bbox=(-230, -270, 230, 250), pivot=(0, 192), stubble=40)


def _lazear_hair(J, e, seed):
    top = [(-104, -40), (-110, -140), (-60, -196), (20, -204), (90, -180), (112, -110), (108, -40)]
    bot = [(-104, -40), (-90, -110), (-40, -140), (40, -150), (96, -120), (108, -40)]
    s = F.barbed_hair(top, bot, HAIR_D, seed, spike=5, every=1)
    s += fine([(-60, -170), (0, -186), (60, -176)], 1.8, seed + 2, col="#ffffff", opacity=0.4)
    s += fine([(-40, -150), (0, -170), (50, -160)], 1.8, seed + 3, col="#ffffff", opacity=0.3)
    return s


LAZEAR = dict(id="lazear", outline=[(-96, -140), (-108, -40), (-104, 50), (-86, 130), (-46, 182), (0, 196), (46, 182), (86, 130), (104, 50),
                                    (108, -40), (96, -140), (40, -180), (-40, -180)],
              ear=(108, 10, 18, 32), eye_y=-4, eye_dx=32, eye_s=11, nose_y=44, nose_s=20, mouth_y=112, mouth_w=48, age=0,
              brow_th=0.8, facial=small_mustache(86, 38), hair=_lazear_hair, bbox=(-140, -230, 140, 240), pivot=(0, 190), stubble=24)


def _noguchi_hair(J, e, seed):
    top = [(-110, -30), (-116, -120), (-70, -178), (10, -190), (80, -170), (116, -110), (112, -30)]
    bot = [(-110, -30), (-96, -96), (-60, -120), (-30, -126), (0, -150), (60, -136), (100, -100), (112, -30)]
    s = F.barbed_hair(top, bot, HAIR_D, seed, spike=4, every=1)
    s += stroke([(-30, -126), (-24, -176)], 3.0, seed + 1, col="#ffffff", opacity=0.6)  # side parting shine
    return s


NOGUCHI = dict(id="noguchi", outline=[(-110, -110), (-124, -20), (-122, 60), (-104, 130), (-60, 176), (0, 188), (60, 176), (104, 130), (122, 60),
                                      (124, -20), (110, -110), (50, -160), (-50, -160)],
               ear=(124, 14, 20, 32), eye_y=2, eye_dx=34, eye_s=11, nose_y=46, nose_s=21, mouth_y=114, mouth_w=50, age=1,
               brow_th=1.0, facial=small_mustache(86, 50), hair=_noguchi_hair, bbox=(-150, -210, 150, 230), pivot=(0, 182), stubble=20)


def _parka(J, e, seed):
    out = []
    ring = [(-170, 60), (-180, -60), (-140, -170), (-60, -230), (60, -230), (140, -170), (180, -60), (170, 60), (130, 160), (60, 210), (-60, 210), (-130, 160)]
    inner = [(-120, 40), (-130, -60), (-100, -140), (-40, -176), (40, -176), (100, -140), (130, -60), (120, 40), (96, 130), (40, 168), (-40, 168), (-96, 130)]
    # fur ruff = ring minus face hole, drawn as two halves
    rr = rng(seed)
    pts_o = catmull(ring, closed=True, step=8)
    spiky = []
    for i, p in enumerate(pts_o):
        c = p / (np.linalg.norm(p) + 1e-6)
        spiky.append(tuple(p + c * (12 * rr.uniform(0.4, 1.0) if i % 2 else 0)))
    pts_i = catmull(inner, closed=True, step=8)[::-1]
    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in spiky) + "Z M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts_i) + "Z"
    out.append(f'<path d="{path}" fill="{PALE_D}" fill-rule="evenodd"/>')
    out.append(fur(ring, 160, seed + 1, direction=0.9, length=14, w=1.6, col=BROWN, opacity=0.7))
    out.append(stroke(spiky + spiky[:1], 3.0, seed + 2, dense=True, taper=(0.02, 0.02), wob=0.3))
    out.append(stroke(list(map(tuple, pts_i)) + [tuple(pts_i[0])], 2.4, seed + 3, dense=True, taper=(0.02, 0.02)))
    return "".join(out)


SEPPALA = dict(id="seppala", outline=[(-96, -120), (-104, -30), (-98, 50), (-80, 120), (-40, 160), (0, 170), (40, 160), (80, 120), (98, 50),
                                      (104, -30), (96, -120), (40, -150), (-40, -150)],
               ear=(100, 0, 10, 20), eye_y=-6, eye_dx=30, eye_s=10, nose_y=34, nose_s=19, mouth_y=98, mouth_w=46, age=2,
               brow_col="#c9b48a", brow_th=0.9, hair=_parka, bbox=(-200, -260, 200, 240), pivot=(0, 168), stubble=60)


def _balmis_wig(J, e, seed):
    out = []
    top = [(-150, 60), (-160, -80), (-110, -190), (0, -224), (110, -190), (160, -80), (150, 60)]
    bot = [(-150, 60), (-128, -20), (-110, -110), (-40, -150), (40, -150), (110, -110), (128, -20), (150, 60)]
    out.append(F.barbed_hair(top, bot, "#ece7f0", seed, spike=6, every=1))
    for sd in (-1, 1):  # side rolls (powdered curls)
        for k in range(2):
            c = ellipse_pts(sd * 152, -40 + k * 46, 26, 20, 12)
            out.append(shape(c, "#ece7f0", seed + 10 + k + sd * 3, 2.8))
            out.append(fine([(sd * 140, -44 + k * 46), (sd * 156, -50 + k * 46), (sd * 164, -38 + k * 46)], 1.6, seed + 20 + k + sd * 3))
    out.append(ticks([(-110, -170), (110, -170), (120, -120), (-120, -120)], 40, seed + 30, length=10, angle=0.2, w=1.4, col="#9a90b0", opacity=0.8))
    return "".join(out)


BALMIS = dict(id="balmis", outline=[(-140, -110), (-160, -10), (-170, 80), (-160, 150), (-110, 206), (-40, 226), (40, 226), (110, 206), (160, 150),
                                    (170, 80), (160, -10), (140, -110), (60, -150), (-60, -150)],
              ear=(160, 20, 22, 36), eye_y=4, eye_dx=40, eye_s=13, nose_y=54, nose_s=30, mouth_y=128, mouth_w=66, age=2, jowls=True,
              brow_col="#ece7f0", brow_th=1.4, brow_barbs=7, hair=_balmis_wig, bbox=(-210, -250, 210, 270), pivot=(0, 215), stubble=50)


def _zendal_cap(J, e, seed):
    out = []
    hair = [(-104, 30), (-112, -80), (-70, -150), (0, -166), (70, -150), (112, -80), (104, 30)]
    bot = [(-104, 30), (-90, -50), (-50, -100), (0, -110), (50, -100), (90, -50), (104, 30)]
    out.append(F.barbed_hair(hair, bot, HAIR_D, seed, spike=4, every=1))
    cap = [(-130, -60), (-140, -150), (-80, -220), (0, -236), (80, -220), (140, -150), (130, -60), (80, -110), (0, -128), (-80, -110)]
    out.append(shape(cap, "#fbf6ee", seed + 1, 3.8, breaks=3))
    out.append(blob([(40, -230), (140, -150), (130, -60), (80, -110)], PALE_D, seed + 2, 0.3))
    for k in range(9):  # lace scallops
        x = -120 + k * 30
        out.append(fine([(x, -100 + abs(k - 4) * 4), (x + 15, -88 + abs(k - 4) * 4), (x + 30, -100 + abs(k - 4) * 4)], 1.8, seed + 10 + k))
    out.append(dash_row((-100, -170), (100, -170), 10, seed + 30, length=8))
    return "".join(out)


ZENDAL = dict(id="zendal", outline=[(-92, -110), (-104, -20), (-102, 70), (-88, 150), (-50, 210), (0, 226), (50, 210), (88, 150), (102, 70),
                                    (104, -20), (92, -110), (40, -140), (-40, -140)],
              ear=(102, 10, 14, 28), eye_y=-2, eye_dx=30, eye_s=11, nose_y=50, nose_s=19, mouth_y=128, mouth_w=44, age=1,
              brow_th=0.6, brow_barbs=3, hair=_zendal_cap, bbox=(-160, -260, 160, 270), pivot=(0, 222), stubble=0)


def kid_spec(i):
    """22 orphans: big heads, varied hair. i picks the variant."""
    hairs = [("#8a3a1a", "mop"), (HAIR_D, "crop"), ("#d99a3a", "curls"), (HAIR_D, "cap")]
    col, kind = hairs[i % 4]

    def hair(J, e, seed):
        if kind == "mop":
            top = [(-118, 0), (-126, -100), (-60, -170), (30, -176), (110, -130), (124, 0)]
            bot = [(-118, 0), (-90, -70), (-40, -86), (20, -60), (60, -90), (110, -60), (124, 0)]
            return F.barbed_hair(top, bot, col, seed, spike=14, every=1)
        if kind == "crop":
            top = [(-116, -20), (-118, -110), (-60, -160), (40, -164), (110, -120), (118, -20)]
            bot = [(-116, -20), (-100, -80), (0, -110), (100, -80), (118, -20)]
            return F.barbed_hair(top, bot, col, seed, spike=4, every=1)
        if kind == "curls":
            s = ""
            for k in range(11):
                a = math.pi * (1.05 + k * 0.09)
                s += shape(ellipse_pts(math.cos(a) * 112, -30 + math.sin(a) * 130, 28, 24, 10), col, seed + k, 2.6)
            return s
        beret = ellipse_pts(10, -120, 140, 52, 16, rot=-0.08)
        s = shape(beret, BLUE, seed, 4.0, breaks=3)
        s += blob(ellipse_pts(40, -128, 90, 30, 12, rot=-0.08), BLUE_D, seed + 1, 0.3, opacity=0.6)
        s += fur(beret, 50, seed + 2, direction=0.1, length=8, w=1.3, col=PALE, opacity=0.35)
        s += stroke([(10, -170), (16, -196)], 8, seed + 3, col=BLUE_D, taper=(0, 0.4))
        s += blob([(-120, -100), (130, -110), (128, -86), (-118, -78)], "#d83a2e", seed + 4, 0.3)
        return s

    return dict(id=f"kid{i}", outline=[(-110, -110), (-124, -20), (-120, 60), (-100, 120), (-56, 160), (0, 170), (56, 160), (100, 120), (120, 60),
                                       (124, -20), (110, -110), (50, -150), (-50, -150)],
                ear=(122, 24, 20, 30), eye_y=40, eye_dx=36, eye_s=14, nose_y=76, nose_s=14, mouth_y=118, mouth_w=46, age=0, bags=0,
                brow_th=0.6, brow_barbs=3, hair=hair, freckles=16 if i % 2 == 0 else 0, blush=True, jawk=0.7,
                bbox=(-170, -230, 220, 230), pivot=(0, 166), stubble=0)


SPECS = dict(salk=SALK, reed=REED, lazear=LAZEAR, noguchi=NOGUCHI, seppala=SEPPALA, balmis=BALMIS, zendal=ZENDAL,
             kid0=kid_spec(0), kid1=kid_spec(1), kid2=kid_spec(2), kid3=kid_spec(3))


# =====================================================================
# generic bodies
# =====================================================================
BUILDS = {
    #        shoulder_w, shoulder_y, belly_w, neck_y, leg_len, hip_w
    "thin":  (100, -430, 92, -445, 420, 84),
    "stout": (148, -380, 196, -395, 340, 150),
    "huge":  (178, -420, 236, -435, 370, 186),
    "short": (112, -300, 128, -315, 250, 104),
    "kid":   (80, -230, 86, -245, 190, 76),
}

OUTFITS = {
    "salk":    dict(build="thin", coat=PALE, coat_sh=PALE_D, long=True, under=BLUE, tie=TEAL, pants=BLUE_D, shoes=BROWN, pocket_pens=True),
    "reed":    dict(build="stout", coat=GOLD_D, coat_sh="#8a5a10", long=False, under=PALE, tie=None, pants=GOLD_D, shoes=BROWN, belt=BROWN,
                    buttons=GOLD, medals=True),
    "lazear":  dict(build="thin", coat=PALE, coat_sh=PALE_D, long=False, under=PALE, tie=BLUE, pants=PALE_D, shoes=BROWN, suspenders=TEAL,
                    shirt_only=True),
    "noguchi": dict(build="short", coat=PALE, coat_sh=PALE_D, long=False, under=PALE, tie=TEAL, pants=PALE, shoes=BROWN, buttons=PALE_D, vest=GOLD_D),
    "seppala": dict(build="short", coat=TEAL, coat_sh=TEAL_D, long=True, under=TEAL, tie=None, pants=BLUE_D, shoes=PALE_D, parka=True),
    "balmis":  dict(build="huge", coat=BLUE, coat_sh=BLUE_D, long=True, under=GOLD, tie=PALE, pants=PALE, shoes=BROWN, buttons=GOLD, brocade=True),
    "zendal":  dict(build="thin", coat="#7a3a8c", coat_sh="#4e2160", long=True, under=PALE, tie=None, pants=None, shoes=BROWN, dress=True, shawl=TEAL),
    "kid":     dict(build="kid", coat=PALE, coat_sh=PALE_D, long=False, under=PALE, tie=None, pants=BLUE, shoes=BROWN, sailor=BLUE),
}


def geom(build):
    sw, sy, bw, ny, ll, hw = BUILDS[build]
    return dict(neck=(0, ny), collar=(0, ny - 6), shL=(-sw, sy + 40), shR=(sw, sy + 40), arm_len=int(abs(sy) * 0.72), leg=ll)


def body(who, seed=0):
    o = OUTFITS[who]
    sw, sy, bw, ny, ll, hw = BUILDS[o["build"]]
    out, defs = [], ""
    hem = ll * 0.55 if o.get("long") else 20
    # legs
    if o.get("pants") and not o.get("dress"):
        for sd in (-1, 1):
            leg = [(sd * 8, -10), (sd * hw, -10), (sd * hw * 0.92, ll * 0.6), (sd * hw * 0.8, ll - 20), (sd * 22, ll - 20), (sd * 14, ll * 0.4)]
            out.append(shape(leg, o["pants"], seed + sd, 3.8))
            out.append(blob([(sd * hw * 0.5, 0), (sd * hw, 0), (sd * hw * 0.8, ll - 22), (sd * hw * 0.55, ll - 22)] if sd > 0 else
                            [(sd * 30, 0), (sd * 14, 0), (sd * 22, ll - 22), (sd * 40, ll - 22)], SKIN_SH if False else "#00000022", seed + 2 + sd, 0.2))
            out.append(fine([(sd * hw * 0.55, ll * 0.15), (sd * hw * 0.58, ll * 0.5), (sd * hw * 0.52, ll * 0.85)], 1.8, seed + 4 + sd))
    for sd in (-1, 1):
        shoe = [(sd * 16, ll - 30), (sd * (hw + 10), ll - 34), (sd * (hw + 46), ll + 4), (sd * (hw + 40), ll + 28), (sd * 10, ll + 28)]
        out.append(shape(shoe, o["shoes"], seed + 6 + sd, 3.8))
        out.append(glint(sd * (hw * 0.7), ll - 8, 6, "#fff6e0"))
        if o.get("parka"):
            out.append(fur(shoe, 22, seed + 8 + sd, direction=1.2, length=8, w=1.3, col=BROWN))
            out.append(dash_row((sd * 20, ll - 10), (sd * (hw + 30), ll - 12), 5, seed + 9 + sd, length=8, col=TEAL_D, opacity=1))
    # torso / coat
    if o.get("dress"):
        skirt = [(-bw * 0.8, -200), (bw * 0.8, -200), (bw * 1.7, ll + 10), (-bw * 1.7, ll + 10)]
        defs += clip(f"skirt_{who}", skirt)
        out.append(blob(skirt, o["coat"], seed + 10, 0.6))
        out.append(f'<g clip-path="url(#skirt_{who})">')
        r = rng(seed + 11)
        for i in range(40):  # florals on the skirt
            fx, fy = r.uniform(-bw * 1.7, bw * 1.7), r.uniform(-180, ll)
            for k in range(5):
                a = k * 2 * math.pi / 5
                out.append(blob(ellipse_pts(fx + math.cos(a) * 8, fy + math.sin(a) * 8, 6, 4, 7, rot=a), GOLD, seed + 20 + i * 5 + k, 0.1))
            out.append(dot(fx, fy, 3, "#ff8f86", seed + 300 + i))
            out.append(fine([(fx + 10, fy + 4), (fx + 22, fy), (fx + 26, fy + 8)], 1.6, seed + 400 + i, col=TEAL, opacity=1))
        out.append(blob([(bw * 0.2, -200), (bw * 0.8, -200), (bw * 1.7, ll + 10), (bw * 0.5, ll + 10)], o["coat_sh"], seed + 12, 0.4, opacity=0.6))
        out.append("</g>")
        out.append(contour(skirt, 4.4, seed + 13, breaks=3))
        for k in range(5):
            x = -bw * 1.2 + k * bw * 0.6
            out.append(fine([(x * 0.5, -150), (x * 0.8, ll * 0.4), (x, ll)], 2.0, seed + 14 + k))
        apron = [(-bw * 0.6, -160), (bw * 0.6, -160), (bw * 0.8, ll * 0.7), (-bw * 0.8, ll * 0.7)]
        out.append(shape(apron, "#fbf6ee", seed + 15, 3.6))
        out.append(dash_row((-bw * 0.75, ll * 0.66), (bw * 0.75, ll * 0.66), 10, seed + 16, length=10))
    torso = [(-sw, sy), (-bw * 1.02, sy * 0.55), (-bw, sy * 0.2), (-bw * 0.95, hem * 0.4), (-bw * 0.9, hem), (0, hem + 12), (bw * 0.9, hem),
             (bw * 0.95, hem * 0.4), (bw, sy * 0.2), (bw * 1.02, sy * 0.55), (sw, sy), (sw * 0.45, sy - 22), (-sw * 0.45, sy - 22)]
    if o.get("dress"):
        torso = [(-sw, sy), (-bw * 0.9, sy * 0.5), (-bw * 0.8, -190), (0, -180), (bw * 0.8, -190), (bw * 0.9, sy * 0.5), (sw, sy), (0, sy - 20)]
    defs += clip(f"torso_{who}", torso)
    out.append(blob(torso, o["coat"], seed + 20, 0.7))
    out.append(f'<g clip-path="url(#torso_{who})">')
    if o.get("brocade"):
        r = rng(seed + 21)
        for i in range(26):
            out.append(scroll(r.uniform(-bw, bw), r.uniform(sy, hem), 12, seed + 22 + i, col="#3b5fd6", w=1.8, flip=1 if i % 2 else -1))
    if o.get("parka"):
        out.append(fur(torso, 120, seed + 23, direction=1.4, length=10, w=1.4, col=TEAL_D, opacity=0.9))
        for k in range(4):  # kuspuk trim bands
            y = sy * 0.1 + k * 0.0 + hem * 0.9 - k * 14
            out.append(blob([(-bw * 1.1, y), (bw * 1.1, y), (bw * 1.1, y + 10), (-bw * 1.1, y + 10)], [GOLD, "#d83a2e", PALE, BLUE][k], seed + 24 + k, 0.2))
    out.append(blob([(sw * 0.3, sy - 30), (sw * 1.3, sy), (bw * 1.1, 0), (bw, hem + 20), (bw * 0.4, hem + 20), (bw * 0.5, sy * 0.3)],
                    o["coat_sh"], seed + 25, 0.4, opacity=0.85))
    out.append("</g>")
    out.append(contour(torso, 4.6, seed + 26, breaks=3))
    # front: shirt / lapels / tie / buttons
    if not o.get("dress") and not o.get("parka"):
        v = [(-sw * 0.38, sy - 18), (0, sy * 0.45), (sw * 0.38, sy - 18)]
        out.append(blob(v + [(0, sy - 24)], o["under"], seed + 27, 0.3))
        if o.get("tie"):
            tie = [(-12, sy - 14), (12, sy - 14), (18, sy * 0.48), (0, sy * 0.4), (-18, sy * 0.48)]
            out.append(shape(tie, o["tie"], seed + 28, 2.6))
        for sd in (-1, 1):
            lap = [(sd * sw * 0.4, sy - 20), (sd * sw * 0.72, sy * 0.86), (sd * sw * 0.32, sy * 0.5), (sd * 4, sy * 0.42)]
            if not o.get("shirt_only"):
                out.append(shape(lap, o["coat_sh"] if who != "salk" else PALE, seed + 29 + sd, 3.0))
        if o.get("vest"):
            out.append(shape([(-sw * 0.32, sy * 0.5), (sw * 0.32, sy * 0.5), (sw * 0.36, -10), (0, 10), (-sw * 0.36, -10)], o["vest"], seed + 32, 3.0))
            out.append(stroke([(-sw * 0.3, -60), (-10, -70), (sw * 0.26, -54)], 2.4, seed + 33, col=GOLD))  # watch chain
            out.append(glint(sw * 0.26, -54, 6))
        if o.get("buttons"):
            for k in range(5):
                y = sy * 0.4 + k * (abs(sy) * 0.13)
                for sd in ((-1, 1) if who == "balmis" else (1,)):
                    bx = sd * (sw * 0.36 if who == "balmis" else 8)
                    out.append(blob(ellipse_pts(bx, y, 7, 7, 8), o["buttons"], seed + 40 + k + sd, 0.2))
                    out.append(contour(ellipse_pts(bx, y, 7, 7, 8), 1.6, seed + 50 + k + sd, breaks=1))
                    out.append(glint(bx - 2, y - 2, 4))
        if o.get("pocket_pens"):
            out.append(shape([(sw * 0.2, sy * 0.55), (sw * 0.7, sy * 0.55), (sw * 0.7, sy * 0.35), (sw * 0.2, sy * 0.35)], PALE, seed + 60, 2.4))
            for k, c in enumerate((BLUE, "#d83a2e", TEAL)):
                out.append(stroke([(sw * 0.3 + k * 12, sy * 0.6), (sw * 0.3 + k * 12, sy * 0.45)], 5, seed + 61 + k, col=c, taper=(0, 0)))
        if o.get("suspenders"):
            for sd in (-1, 1):
                out.append(stroke([(sd * sw * 0.6, sy), (sd * sw * 0.45, -100), (sd * sw * 0.4, 0)], 9, seed + 64 + sd, col=o["suspenders"], taper=(0, 0), press=0.05))
        if o.get("medals"):
            for k in range(3):
                out.append(blob([(-sw * 0.6 + k * 20, sy * 0.72), (-sw * 0.6 + k * 20 + 14, sy * 0.72), (-sw * 0.6 + k * 20 + 14, sy * 0.62),
                                 (-sw * 0.6 + k * 20, sy * 0.62)], [TEAL, "#d83a2e", BLUE][k], seed + 66 + k, 0.1))
                out.append(medallion(-sw * 0.6 + k * 20 + 7, sy * 0.55, 8, seed + 70 + k, GOLD))
        if o.get("belt"):
            out.append(shape([(-bw * 0.98, -40), (bw * 0.98, -40), (bw * 0.96, -10), (-bw * 0.96, -10)], o["belt"], seed + 74, 3.0))
            out.append(shape([(-16, -44), (16, -44), (16, -6), (-16, -6)], GOLD, seed + 75, 2.2))
        if o.get("sailor"):
            out.append(shape([(-sw * 0.9, sy - 10), (sw * 0.9, sy - 10), (sw * 0.7, sy * 0.55), (0, sy * 0.3), (-sw * 0.7, sy * 0.55)], o["sailor"], seed + 76, 3.0))
            out.append(dash_row((-sw * 0.8, sy * 0.95), (sw * 0.8, sy * 0.95), 8, seed + 77, length=10, col=PALE, opacity=1))
            out.append(shape([(-12, sy * 0.4), (12, sy * 0.4), (20, sy * 0.15), (-20, sy * 0.15)], "#d83a2e", seed + 78, 2.2))
            for k in range(3):  # a patch and darned seams: orphans' hand-me-downs
                out.append(fine([(-sw * 0.5 + k * 30, -60), (-sw * 0.5 + k * 30 + 12, -40)], 1.6, seed + 79 + k))
        # fabric folds
        for k in range(3):
            out.append(fine([(-bw * 0.6 + k * 20, sy * 0.2), (-bw * 0.7 + k * 16, hem * 0.6)], 1.8, seed + 82 + k))
    if o.get("shawl"):
        sh = [(-sw * 1.15, sy + 10), (0, sy - 30), (sw * 1.15, sy + 10), (sw * 0.7, sy * 0.4), (0, sy * 0.15), (-sw * 0.7, sy * 0.4)]
        out.append(shape(sh, o["shawl"], seed + 85, 3.8))
        out.append(plaid("shawl", -sw * 1.2, sy - 40, sw * 1.2, sy * 0.1, o["shawl"], PALE, TEAL_D, seed + 86, pitch=30, angle=0.6)
                   .replace("<g clip-path", "<g opacity=\"0.6\" clip-path"))
        defs += clip("shawl", sh)
        out.append(contour(sh, 3.6, seed + 87, breaks=2))
        for k in range(14):
            x = -sw * 0.7 + k * sw * 0.1
            out.append(stroke([(x, sy * 0.38 + abs(k - 7) * 4), (x + 2, sy * 0.38 + abs(k - 7) * 4 + 24)], 2.4, seed + 88 + k, col=o["shawl"]))
    if o.get("parka"):
        for sd in (-1, 1):
            out.append(blob([(sd * 10, sy), (sd * bw * 1.0, hem - 10), (sd * bw * 1.05, hem + 8), (sd * 6, hem + 14)], o["coat"], seed + 90 + sd, 0.1, opacity=0.0))
        out.append(shape([(-bw * 0.98, hem - 8), (bw * 0.98, hem - 8), (bw * 0.96, hem + 22), (-bw * 0.96, hem + 22)], PALE_D, seed + 92, 3.0))
        out.append(fur([(-bw * 0.98, hem - 8), (bw * 0.98, hem - 8), (bw * 0.96, hem + 22), (-bw * 0.96, hem + 22)], 40, seed + 93, direction=1.5, length=10, w=1.4, col=BROWN))
    top = min(sy - 40, ny - 20)
    return Part("".join(out), (-max(bw * 1.8, sw * 1.3) - 60, top - 60, max(bw * 1.8, sw * 1.3) + 60, ll + 50), (0, 0), defs)


def arm(who, raised=False, seed=0):
    o = OUTFITS[who]
    g = geom(o["build"])
    L = g["arm_len"]
    sleeve_col = o["coat"] if not o.get("shirt_only") else PALE
    th = {"thin": 34, "stout": 50, "huge": 58, "short": 38, "kid": 28}[o["build"]]
    out, defs = [], ""
    if raised:
        sl = [(-th, -8), (th, -8), (th * 1.4, L * 0.45), (th * 1.3, L * 0.85), (-th * 0.6, L * 0.9), (-th, L * 0.45)]
    else:
        sl = [(-th, -8), (th, -8), (th * 1.08, L * 0.5), (th * 0.98, L * 0.88), (-th * 0.98, L * 0.9), (-th * 1.06, L * 0.5)]
    if o.get("shirt_only"):
        fore = [(-th * 0.7, L * 0.55), (th * 0.7, L * 0.55), (th * 0.55, L), (-th * 0.55, L)]
        out.append(shape(fore, SKIN, seed, 3.6))
        out.append(fur(fore, 20, seed + 1, direction=1.45, length=7, w=1.2, col=FINE, opacity=0.6))
        sl = [(-th, -8), (th, -8), (th * 1.1, L * 0.3), (th * 0.9, L * 0.58), (-th * 0.9, L * 0.6), (-th * 1.06, L * 0.3)]
    out.append(blob(sl, sleeve_col, seed + 2, 0.5))
    out.append(blob([(th * 0.2, 0), (th, -4), (th * 1.05, L * 0.5), (th * 0.95, L * 0.88), (th * 0.3, L * 0.88)], o["coat_sh"], seed + 3, 0.3, opacity=0.85))
    if o.get("brocade"):
        out.append(dash_row((-th * 0.9, L * 0.8), (th * 0.9, L * 0.8), 6, seed + 4, length=10, col=GOLD, opacity=1))
    if o.get("parka"):
        out.append(fur(sl, 40, seed + 5, direction=1.4, length=9, w=1.3, col=TEAL_D))
    out.append(contour(sl, 4.0, seed + 6, breaks=2))
    for k in range(2):
        out.append(fine([(-th * 0.6, L * (0.45 + k * 0.08)), (th * 0.2, L * (0.48 + k * 0.08))], 1.8, seed + 7 + k))
    cuff_col = {"balmis": GOLD, "seppala": PALE_D, "reed": GOLD_D}.get(who, PALE)
    if not o.get("shirt_only"):
        cuff = [(-th * 1.02, L * 0.84), (th * 1.02, L * 0.82), (th * 1.0, L * 0.96), (-th * 1.0, L * 0.98)]
        out.append(shape(cuff, cuff_col, seed + 9, 3.0))
        if who == "balmis":
            for k in range(3):
                out.append(dot(-th * 0.5 + k * th * 0.5, L * 0.9, 4, BLUE_D, seed + 10 + k))
        if o.get("parka"):
            out.append(fur(cuff, 16, seed + 13, direction=1.5, length=8, w=1.3, col=BROWN))
    return Part("".join(out), (-th * 1.7, -30, th * 1.7, L + 20), (0, 0), defs)


def hand_part(who, kind="open", lit=True, side=1, seed=0):
    setup_face_palette()
    size = {"thin": 1.0, "stout": 1.2, "huge": 1.35, "short": 0.95, "kid": 0.7}[OUTFITS[who if who in OUTFITS else "kid"]["build"]]
    ring = {"reed": GOLD, "balmis": GOLD, "noguchi": None}.get(who)
    mitt = OUTFITS.get(who, {}).get("parka")
    if mitt:
        pts = [(-34 * size, 0), (34 * size, 0), (40 * size, 70 * size), (0, 92 * size), (-40 * size, 70 * size)]
        s = shape(pts, "#d83a2e", seed, 3.6) + fur(pts, 20, seed + 1, direction=1.4, length=7, w=1.2, col=BROWN)
        s += shape([(-46 * size, 30 * size), (-30 * size, 24 * size), (-26 * size, 62 * size), (-44 * size, 60 * size)], "#d83a2e", seed + 2, 2.8)
        return Part(s, (-80, -10, 80, 140), (0, 0))
    return Part(F.hand(kind, lit, seed, size=size, ring=ring, side=side), (-80 * size, -10, 80 * size, 160 * size), (0, 0))


def collar_part(who, seed=0):
    o = OUTFITS[who]
    sw = BUILDS[o["build"]][0]
    out = []
    if o.get("parka"):
        ring = [(-sw * 0.9, -10), (0, -40), (sw * 0.9, -10), (sw * 0.7, 40), (0, 54), (-sw * 0.7, 40)]
        out.append(shape(ring, PALE_D, seed, 3.4))
        out.append(fur(ring, 50, seed + 1, direction=0.4, length=10, w=1.4, col=BROWN))
    elif o.get("dress"):
        ring = [(-sw * 0.55, -6), (0, 12), (sw * 0.55, -6), (sw * 0.45, 26), (0, 34), (-sw * 0.45, 26)]
        out.append(shape(ring, "#fbf6ee", seed, 3.0))
        out.append(medallion(0, 22, 10, seed + 2, GOLD))
    elif who == "balmis":
        jab = [(-40, -10), (40, -10), (50, 50), (20, 90), (0, 70), (-20, 90), (-50, 50)]
        out.append(shape(jab, "#fbf6ee", seed, 3.0))
        for k in range(4):
            out.append(fine([(-36 + k * 6, 20 + k * 14), (36 - k * 6, 20 + k * 14)], 1.6, seed + 3 + k))
    else:
        col = [(-sw * 0.5, -10), (0, 26), (sw * 0.5, -10), (sw * 0.45, 20), (0, 44), (-sw * 0.45, 20)]
        c = OUTFITS[who]["under"] if not OUTFITS[who].get("sailor") else PALE
        out.append(shape(col, c, seed, 3.0))
        for sd in (-1, 1):
            out.append(shape([(sd * 4, 26), (sd * sw * 0.48, -8), (sd * sw * 0.5, 20)], c, seed + 4 + sd, 2.6))
    return Part("".join(out), (-sw - 30, -60, sw + 30, 110), (0, 0))


# =====================================================================
# animals, props, extras
# =====================================================================
def husky(seed=0, pose="stand", name="neutral", lead=True, frame=0):
    """Togo (lead): slate-and-cream husky with ice-blue eyes. Others: varied coats. pivot at paws."""
    coat = BLUE_D if lead else ["#6b5240", "#9a9aa6", BROWN, "#c9a25a"][seed % 4]
    belly = PALE
    out = []
    run = pose == "run"
    ph = frame % 4
    # legs (run cycle: 4 frames)
    legs = [(-120, 1), (-80, -1), (90, -1), (130, 1)]
    for i, (lx, sgn) in enumerate(legs):
        a = 0 if not run else math.sin((ph / 4) * 2 * math.pi + i * math.pi / 2) * 0.6
        kx = lx + math.sin(a) * 50
        leg = [(lx - 26, -30), (lx + 26, -30), (lx + 20 + math.sin(a) * 30, 60), (kx + 12, 116), (kx - 12, 116), (lx - 18 + math.sin(a) * 30, 60)]
        out.append(shape(leg, coat if i in (0, 3) else belly, seed + 10 + i, 3.2))
        if i in (0, 3):
            out.append(blob([(kx - 12, 80), (kx + 12, 80), (kx + 12, 116), (kx - 12, 116)], belly, seed + 50 + i, 0.3))
        out.append(shape(ellipse_pts(kx + 8, 122, 22, 12, 10), belly, seed + 30 + i, 2.6))
        for t in range(3):
            out.append(fine([(kx + t * 8, 116), (kx + t * 8 + 2, 128)], 1.5, seed + 60 + i * 3 + t))
    body = [(-170, -50), (-120, -110), (0, -120), (120, -116), (175, -80), (185, -10), (130, 40), (0, 30), (-140, 40), (-185, 0)]
    out.append(blob(body, coat, seed, 0.8))
    out.append(blob([(-150, 0), (0, 6), (150, 10), (130, 30), (0, 36), (-140, 30)], belly, seed + 1, 0.6))
    out.append(fur(body, 90, seed + 2, direction=0.15, length=14, w=1.6, col=INK if lead else FINE, opacity=0.55))
    out.append(contour(body, 4.2, seed + 3, breaks=3))
    # harness (red with gold buckle)
    out.append(stroke([(-60, -96), (-50, 30)], 12, seed + 4, col="#d83a2e", taper=(0, 0)))
    out.append(stroke([(-60, -40), (120, -50)], 10, seed + 5, col="#d83a2e", taper=(0, 0)))
    out.append(blob(ellipse_pts(-56, -40, 9, 9, 8), GOLD, seed + 6, 0.2))
    # curled bushy tail
    out.append(stroke([(-170, -50), (-230, -110), (-210, -170), (-160, -150)], 46, seed + 7, col=coat, taper=(0.1, 0.6), press=0.2))
    out.append(fur([(-230, -100), (-200, -180), (-150, -150), (-180, -60)], 30, seed + 8, direction=-1.0, length=12, w=1.5, col=INK))
    # head with mask pattern
    hx, hy = 200, -110
    skull = [(hx - 60, hy + 40), (hx - 70, hy - 30), (hx - 20, hy - 70), (hx + 40, hy - 60), (hx + 70, hy - 20), (hx + 120, hy), (hx + 130, hy + 30),
             (hx + 70, hy + 50), (hx, hy + 70)]
    out.append(blob(skull, coat, seed + 9, 0.6))
    out.append(blob([(hx - 30, hy + 10), (hx + 20, hy - 20), (hx + 70, hy - 4), (hx + 125, hy + 20), (hx + 120, hy + 36), (hx + 50, hy + 60), (hx - 20, hy + 60)],
                    belly, seed + 10, 0.5))
    out.append(contour(skull, 4.0, seed + 11, breaks=2))
    for ex in (hx - 40, hx + 6):  # ears
        ear = [(ex - 18, hy - 50), (ex + 4, hy - 120), (ex + 26, hy - 50)]
        out.append(shape(ear, coat, seed + 12 + ex, 3.4))
        out.append(blob([(ex - 8, hy - 56), (ex + 4, hy - 100), (ex + 16, hy - 56)], "#ff8f86", seed + 14 + ex, 0.2))
    out.append(F.eye(hx + 40, hy - 10, 11, {"neutral": "open", "shock": "shock", "joy": "happy", "anger": "angry", "fear": "fear",
                                              "grief": "sad", "blink": "blink", "smug": "smug"}[name], 1, seed + 15, (0.4, 0), skin=coat, bags=0))
    out.append(blob(ellipse_pts(hx + 40, hy - 8, 5, 5, 7), "#8fd4ff", seed + 16, 0.1, opacity=0.8 if name not in ("blink", "joy") else 0))
    out.append(blob(ellipse_pts(hx + 128, hy + 18, 12, 9, 8), INK, seed + 17, 0.2))
    if name in ("joy", "shock", "anger") or run:
        out.append(shape([(hx + 70, hy + 40), (hx + 120, hy + 36), (hx + 110, hy + 70), (hx + 80, hy + 74)], "#3b0c09", seed + 18, 2.6))
        out.append(blob([(hx + 82, hy + 56), (hx + 104, hy + 54), (hx + 100, hy + 94), (hx + 86, hy + 96)], "#ff7a8a", seed + 19, 0.2))
        for k in range(3):
            out.append(blob([(hx + 76 + k * 14, hy + 40), (hx + 84 + k * 14, hy + 40), (hx + 80 + k * 14, hy + 50)], "#fbf3df", seed + 40 + k, 0.1))
    else:
        out.append(fine([(hx + 80, hy + 44), (hx + 110, hy + 40), (hx + 124, hy + 30)], 2.0, seed + 18))
    out.append(dots([(hx + 70, hy + 20), (hx + 120, hy + 14), (hx + 120, hy + 34), (hx + 70, hy + 40)], 10, seed + 20, r=1.6, col=INK, opacity=0.7))
    return Part("".join(out), (-280, -260, 360, 160), (0, 130))


def mosquito(seed=0, frame=0):
    out = []
    wing_up = frame % 2 == 0
    for sd in (-1, 1):
        w = [(0, -10), (sd * 90, -60 if wing_up else 10), (sd * 120, -30 if wing_up else 30), (sd * 30, 0)]
        out.append(blob(w, "#cfe3ff", seed + sd, 0.4, opacity=0.55))
        out.append(contour(w, 2.0, seed + 2 + sd, breaks=1, col=FINE))
    out.append(shape(ellipse_pts(-60, 20, 56, 18, 12, rot=0.3), "#7a3a8c", seed + 4, 3.0))
    for k in range(4):
        out.append(fine([(-90 + k * 18, 6), (-84 + k * 18, 34)], 1.6, seed + 5 + k, col=PALE, opacity=1))
    out.append(shape(ellipse_pts(10, 0, 26, 20, 10), BROWN, seed + 10, 3.0))
    out.append(shape(ellipse_pts(42, -6, 16, 14, 10), BROWN, seed + 11, 2.8))
    out.append(F.eye(46, -10, 6, "angry", 1, seed + 12, (0.4, 0), skin=BROWN, bags=0))
    out.append(stroke([(56, -2), (120, 20), (160, 34)], 3.6, seed + 13, taper=(0.1, 0.9)))
    out.append(glint(158, 33, 6))
    for k in range(3):
        for sd in (-1, 1):
            out.append(stroke([(k * 14, 10), (k * 14 + sd * 20, 50), (k * 14 + sd * 40, 90)], 2.4, seed + 20 + k + sd * 5, taper=(0.1, 0.7)))
    return Part("".join(out), (-140, -80, 180, 110), (0, 0))


def syringe(seed=0):
    out = [shape([(-12, -150), (12, -150), (12, 60), (-12, 60)], "#e6f2ff", seed, 3.2)]
    out.append(blob([(-10, -40), (10, -40), (10, 58), (-10, 58)], "#f2b233", seed + 1, 0.2, opacity=0.85))
    for k in range(6):
        out.append(fine([(-12, -120 + k * 30), (0, -120 + k * 30)], 1.6, seed + 2 + k))
    out.append(shape([(-26, -160), (26, -160), (26, -148), (-26, -148)], "#9aa6b8", seed + 10, 2.6))
    out.append(shape([(-4, -220), (4, -220), (4, -160), (-4, -160)], "#9aa6b8", seed + 11, 2.4))
    out.append(shape([(-20, -232), (20, -232), (20, -220), (-20, -220)], "#9aa6b8", seed + 12, 2.4))
    out.append(stroke([(0, 60), (0, 140)], 3.0, seed + 13, col="#6c7890", taper=(0, 0.9)))
    out.append(glint(0, 138, 9))
    out.append(glint(-6, -100, 7))
    return Part("".join(out), (-40, -250, 40, 160), (0, 0))


def serum_box(seed=0):
    out = [shape([(-90, -60), (90, -60), (90, 50), (-90, 50)], "#7d4a33", seed, 4.0)]
    from ink import wood
    out.append(wood(-90, -60, 90, 50, seed + 1, plank=36))
    out.append(shape([(-60, -40), (60, -40), (60, 0), (-60, 0)], PALE, seed + 2, 2.6))
    out.append(stroke([(-50, -20), (50, -20)], 6, seed + 3, col="#d83a2e", taper=(0, 0)))
    out.append(stroke([(0, -36), (0, -4)], 6, seed + 4, col="#d83a2e", taper=(0, 0)))
    return Part("".join(out), (-110, -80, 110, 70), (0, 0))


def silhouette_family(seed=0):
    """Salk's wife and sons as featureless silhouettes (living people are never drawn)."""
    out = []
    for i, (x, h) in enumerate([(-160, 520), (0, 340), (120, 300), (230, 260)]):
        sil = [(x - h * 0.2, 0), (x - h * 0.22, -h * 0.55), (x - h * 0.1, -h * 0.68), (x - h * 0.12, -h * 0.9), (x, -h), (x + h * 0.12, -h * 0.9),
               (x + h * 0.1, -h * 0.68), (x + h * 0.22, -h * 0.55), (x + h * 0.2, 0)]
        out.append(blob(sil, BLUE_D, seed + i, 0.8, opacity=0.95))
        out.append(stroke(sil[2:7], 3.4, seed + 10 + i, col=GOLD, taper=(0.3, 0.3)))
    return Part("".join(out), (-300, -560, 320, 20), (0, 0))


def number_card(n, seed=0):
    """Big hand-inked numeral plate for the countdown."""
    out = [shape([(-260, -300), (260, -300), (260, 300), (-260, 300)], PALE, seed, 5.0)]
    out.append(shape([(-230, -270), (230, -270), (230, 270), (-230, 270)], [TEAL, BLUE, "#d83a2e", GOLD_D, "#7a3a8c"][n - 1], seed + 1, 4.0))
    for k in range(4):
        cx, cy = [(-200, -240), (200, -240), (200, 240), (-200, 240)][k]
        out.append(medallion(cx, cy, 22, seed + 2 + k, GOLD))
    for k in range(10):
        out.append(scroll(-180 + k * 40, 250, 12, seed + 10 + k, col=PALE, w=1.8, flip=1 if k % 2 else -1))
        out.append(scroll(-180 + k * 40, -250, 12, seed + 30 + k, col=PALE, w=1.8, flip=1 if k % 2 else -1))
    out.append(f'<text x="0" y="110" text-anchor="middle" font-family="DejaVu Serif" font-weight="bold" font-size="360" fill="{PALE}" stroke="none">{n}</text>')
    out.append(f'<text x="8" y="118" text-anchor="middle" font-family="DejaVu Serif" font-weight="bold" font-size="360" fill="{INK}" fill-opacity="0.35">{n}</text>')
    out.append(f'<text x="0" y="110" text-anchor="middle" font-family="DejaVu Serif" font-weight="bold" font-size="360" fill="{PALE}">{n}</text>')
    return Part("".join(out), (-280, -320, 280, 320), (0, 0))
