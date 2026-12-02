"""Cut-out rigs: parts cached at 2x, posed with affine matrices and composited straight to output size."""
import math
import numpy as np
from PIL import Image
from ink import raster, stroke, fine, blob, shape, contour, ellipse_pts, glint, dot, INK, FINE, CREAM, MUSTARD, COBALT, SALMON, LILAC
import cast
import sets

PART_SCALE = 2.0
_CACHE = {}


class Img:
    def __init__(self, im, x0, y0, s):
        self.im, self.x0, self.y0, self.s = im, x0, y0, s


def part(key, builder, scale=PART_SCALE):
    if key not in _CACHE:
        p = builder()
        x0, y0, x1, y1 = p.bbox
        pad = 6
        im = raster(p.svg, x0 - pad, y0 - pad, x1 + pad, y1 + pad, scale, p.defs)
        _CACHE[key] = (Img(im, x0 - pad, y0 - pad, scale), p.pivot)
    return _CACHE[key]


def svg_part(key, svg, bbox, pivot=(0, 0), defs="", scale=PART_SCALE):
    return part(key, lambda: cast.Part(svg, bbox, pivot, defs), scale)


def set_layers(name, scale=1.0):
    key = ("set", name)
    if key not in _CACHE:
        L = sets.SETS[name]()
        out = {}
        for k in ("sky", "back", "mid", "fore"):
            svg, defs = L[k]
            out[k] = Img(raster(svg, 0, 0, sets.W, sets.H, scale, defs), 0, 0, scale) if svg else None
        _CACHE[key] = out
    return _CACHE[key]


# ---------------- matrices ----------------
def T(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)


def R(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def S(sx, sy=None):
    sy = sx if sy is None else sy
    return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], float)


def draw(canvas, img, M, opacity=1.0):
    """Draw cached image whose local coords map to screen via M (local->screen)."""
    P = M @ T(img.x0, img.y0) @ S(1 / img.s)
    w, h = img.im.size
    C = P @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], float)
    W, H = canvas.size
    bx0, by0 = max(int(math.floor(C[0].min())) - 1, 0), max(int(math.floor(C[1].min())) - 1, 0)
    bx1, by1 = min(int(math.ceil(C[0].max())) + 1, W), min(int(math.ceil(C[1].max())) + 1, H)
    if bx1 <= bx0 or by1 <= by0:
        return
    A = np.linalg.inv(P) @ T(bx0, by0)
    out = img.im.transform((bx1 - bx0, by1 - by0), Image.AFFINE, data=tuple(A[:2].flatten()), resample=Image.BICUBIC)
    if opacity < 1:
        a = out.getchannel("A").point(lambda v: int(v * opacity))
        out.putalpha(a)
    canvas.alpha_composite(out, (bx0, by0))


# ---------------- animation helpers ----------------
def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def track(keys, t, default=0.0):
    """keys: list of (time_s, value, mode). mode 'snap' = 1-frame snap + spring overshoot; 'ease' = eased blend
    from the previous key (over `dur` seconds if value is (v, dur))."""
    if not keys:
        return default
    prev = default
    val = default
    for i, k in enumerate(keys):
        tk, v, mode = k[0], k[1], (k[2] if len(k) > 2 else "snap")
        if t < tk:
            break
        dt = t - tk
        if mode == "snap":
            val = v + (v - prev) * 0.28 * math.exp(-dt / 0.13) * math.sin(2 * math.pi * 3.2 * dt)
        elif mode.startswith("ease"):
            dur = float(mode[4:] or 0.5)
            val = prev + (v - prev) * smooth(dt / dur)
        else:  # hold
            val = v
        prev = v
    return val


def pick(keys, t, default):
    cur = default
    for tk, v in keys:
        if t >= tk:
            cur = v
    return cur


def blink_on(t, seed, period=2.8):
    r = (math.sin(seed * 12.9898) * 43758.5453) % 1
    ph = (t + r * period) % period
    return ph < 0.13


# ---------------- rigs ----------------
TITO_HEADS = ["neutral", "blink", "anger", "joy", "smug", "shock", "fear", "grief"]


def tito_parts():
    P = {}
    for n in TITO_HEADS:
        P["head_" + n] = part(("tito_head", n), lambda n=n: cast.tito_head(n))
    P["torso"] = part(("tito_torso",), cast.tito_torso)
    P["collar"] = part(("tito_collar",), cast.tito_collar)
    P["armL"] = part(("tito_arm", 0, -1), lambda: cast.tito_arm(False, 301, -1))
    P["armR"] = part(("tito_arm", 0, 1), lambda: cast.tito_arm(False, 300, 1))
    P["armRup"] = part(("tito_arm", 1, 1), lambda: cast.tito_arm(True, 302, 1))
    P["armLup"] = part(("tito_arm", 1, -1), lambda: cast.tito_arm(True, 303, -1))
    for kind in ("open", "fist", "splay", "point", "grip"):
        P["handL_" + kind] = part(("tito_hand", kind, 0), lambda k=kind: cast.tito_hand(k, False, 341, 1))
        P["handR_" + kind] = part(("tito_hand", kind, 1), lambda k=kind: cast.tito_hand(k, True, 340, -1))
    return P


def place(canvas, P, key, M_parent, at=(0, 0), rot=0.0):
    img, piv = P[key]
    M = M_parent @ T(*at) @ R(rot) @ T(-piv[0], -piv[1])
    draw(canvas, img, M)
    return M_parent @ T(*at) @ R(rot)


def draw_tito(canvas, M, t, a, seed=1):
    """a: dict of tracks. Pivot = hips."""
    P = a.setdefault("_parts", tito_parts())
    g = lambda k, d=0.0: track(a.get(k, []), t, d)
    expr = pick(a.get("expr", []), t, "neutral")
    if expr not in ("shock", "joy") and blink_on(t, seed):
        expr = "blink"
    breath = math.sin(t * 2 * math.pi / 3.2) * 0.012 + g("heave") * math.sin(t * 2 * math.pi * 2.2) * 0.03
    sink = g("sink")
    Mb = M @ T(0, g("dy")) @ R(g("lean")) @ S(1, 1 + breath)
    # torso
    place(canvas, P, "torso", Mb)
    chuckle = g("chuckle") * math.sin(t * 2 * math.pi * 7) * 4
    neck = Mb @ T(g("hx"), -385 + sink * 30 + g("hy") + chuckle)
    place(canvas, P, "head_" + expr, neck, rot=g("hrot") + math.sin(t * 1.7 + seed) * 0.8)
    place(canvas, P, "collar", Mb, at=(0, -395 + sink * 30))
    for side in ("L", "R"):
        sx = -150 if side == "L" else 150
        up = pick(a.get("up" + side, []), t, False)
        key = "arm" + side + ("up" if up else "")
        Ma = place(canvas, P, key, Mb, at=(sx, -330 + sink * 40), rot=g("arm" + side, 6 if side == "L" else -6))
        hk = pick(a.get("hand" + side, []), t, "open")
        place(canvas, P, f"hand{side}_{hk}", Ma, at=(0, 292), rot=g("wrist" + side) + math.sin(t * 9) * g("tremble") * 6)


def mari_parts():
    P = {"body": part(("mari_body",), cast.mari_body)}
    for n in TITO_HEADS:
        P["head_" + n] = part(("mari_head", n), lambda n=n: cast.mari_head(n))
    return P


def draw_mari(canvas, M, t, a, seed=2):
    P = a.setdefault("_parts", mari_parts())
    g = lambda k, d=0.0: track(a.get(k, []), t, d)
    expr = pick(a.get("expr", []), t, "neutral")
    if expr not in ("shock", "joy") and blink_on(t, seed, 2.4):
        expr = "blink"
    breath = math.sin(t * 2 * math.pi / 2.6) * 0.015
    Mb = M @ T(0, g("dy")) @ R(g("lean")) @ S(1, 1 + breath)
    place(canvas, P, "body", Mb)
    chuckle = g("chuckle") * math.sin(t * 2 * math.pi * 7) * 4
    place(canvas, P, "head_" + expr, Mb, at=(g("hx"), -262 + g("hy") + chuckle), rot=g("hrot") + math.sin(t * 2.1 + 1) * 1.2)


def jed_parts():
    P = {"body": part(("jed_body",), cast.jed_body),
         "armF": part(("jed_arm", "flashlight"), lambda: cast.jed_arm(760, "flashlight")),
         "armG": part(("jed_arm", "rifle"), lambda: cast.jed_arm(761, "rifle"))}
    for n in TITO_HEADS:
        P["head_" + n] = part(("jed_head", n), lambda n=n: cast.jed_head(n))
    return P


def draw_jed(canvas, M, t, a, seed=3):
    P = a.setdefault("_parts", jed_parts())
    g = lambda k, d=0.0: track(a.get(k, []), t, d)
    expr = pick(a.get("expr", []), t, "neutral")
    if expr not in ("shock", "joy") and blink_on(t, seed, 3.1):
        expr = "blink"
    breath = math.sin(t * 2 * math.pi / 3.0) * 0.012 + g("heave") * math.sin(t * 2 * math.pi * 2.2) * 0.025
    Mb = M @ T(0, g("dy")) @ R(g("lean")) @ S(1, 1 + breath)
    place(canvas, P, "armG", Mb, at=(-86, -455), rot=g("armL", 8))
    place(canvas, P, "body", Mb)
    chuckle = g("chuckle") * math.sin(t * 2 * math.pi * 7) * 4
    place(canvas, P, "head_" + expr, Mb, at=(g("hx"), -555 + g("hy") + chuckle), rot=g("hrot") + math.sin(t * 1.9 + 2) * 1.0)
    place(canvas, P, "armF", Mb, at=(86, -455), rot=g("armR", -8))


def draw_single(canvas, M, t, a, key, builder):
    img, piv = part(key, builder)
    g = lambda k, d=0.0: track(a.get(k, []), t, d)
    bob = math.sin(t * 2 * math.pi / a.get("breath_period", 2.6) + a.get("phase", 0)) * a.get("bob", 0.012)
    Mx = M @ T(g("dx"), g("dy")) @ R(g("rot")) @ S(1 + g("sx"), 1 + bob + g("sy")) @ T(-piv[0], -piv[1])
    draw(canvas, img, Mx, a.get("opacity", 1.0) * (1 - g("fade")))


def draw_tech(canvas, M, t, a, seed=4):
    expr = pick(a.get("expr", []), t, "neutral")
    if expr not in ("shock", "joy") and blink_on(t, seed, 2.7):
        expr = "blink"
    draw_single(canvas, M, t, a, ("tech", expr), lambda: cast.tech(name=expr))


def draw_chupa(canvas, M, t, a, seed=5):
    pose = pick(a.get("pose", []), t, "stand")
    nm = pick(a.get("expr", []), t, "neutral")
    draw_single(canvas, M, t, dict(a, bob=0.02, breath_period=1.4), ("chupa", pose, nm),
                lambda: cast.chupa(seed=900, pose=pose, name=nm))


DRAWERS = {
    "tito": draw_tito, "mari": draw_mari, "jed": draw_jed, "tech": draw_tech, "chupa": draw_chupa,
    "coyote": lambda c, M, t, a, seed=0: draw_single(c, M, t, a, ("coyote",), cast.coyote),
    "sheep": lambda c, M, t, a, seed=0: draw_single(c, M, t, dict(a, phase=seed), ("sheep", 0, seed), lambda: cast.sheep(1100 + seed)),
    "deadsheep": lambda c, M, t, a, seed=0: draw_single(c, M, t, dict(a, bob=0), ("sheep", 1, seed), lambda: cast.sheep(1150 + seed, dead=True)),
    "goat": lambda c, M, t, a, seed=0: draw_single(c, M, t, a, ("goat",), cast.goat),
    "witness": lambda c, M, t, a, seed=0: draw_single(c, M, t, a, ("witness",), cast.witness),
    "cage": lambda c, M, t, a, seed=0: draw_single(c, M, t, dict(a, bob=0), ("cage", a.get("open", False)),
                                                    lambda: cast.Part(sets.cage(2150, a.get("open", False)), (-320, -320, 320, 20), (0, 0))),
}


# ---------------- props & ambient sprites ----------------
def vial_part():
    out = []
    out.append(shape([(-40, -260), (40, -260), (40, 60), (0, 100), (-40, 60)], "#dfe8f4", 1, 3.6))
    out.append(blob([(-36, -60), (36, -60), (36, 58), (0, 96), (-36, 58)], "#a5141c", 2, 0.4))
    out.append(blob([(-36, -60), (36, -60), (36, -44), (-36, -44)], "#d33a3a", 3, 0.3))
    out.append(shape([(-50, -300), (50, -300), (50, -258), (-50, -258)], "#6f7a8c", 4, 3.0))
    out.append(shape([(-34, -200), (34, -200), (34, -110), (-34, -110)], CREAM, 5, 2.6))
    # "1995" hand-lettered with the pen
    x = -26
    for k, d in enumerate("1995"):
        if d == "1":
            out.append(stroke([(x + 6, -186), (x + 8, -126)], 3.2, 10 + k))
        else:
            out.append(stroke([(x + 12, -150), (x + 2, -160), (x + 4, -184), (x + 12, -184), (x + 12, -150), (x + 8, -126), (x, -128)]
                              if d == "9" else [(x + 12, -186), (x + 2, -186), (x + 1, -160), (x + 12, -156), (x + 10, -130), (x, -128)],
                              3.0, 20 + k, taper=(0.15, 0.2)))
        x += 14
    out.append(glint(22, -230, 12))
    out.append(stroke([(-30, -250), (-30, 40)], 3.0, 30, col="#ffffff", opacity=0.6))
    return cast.Part("".join(out), (-70, -320, 70, 120), (0, 100))


def radio_waves(k):
    out = []
    for i in range(3):
        r = 60 + i * 50 + k * 16
        a = np.linspace(-0.9, 0.9, 9)
        pts = np.stack([np.cos(a) * r, np.sin(a) * r], 1)
        out.append(stroke(pts, 5 - i, 40 + i + k * 5, col=INK, opacity=max(0.15, 0.9 - i * 0.28 - k * 0.15)))
    return cast.Part("".join(out), (0, -260, 300, 260), (0, 0))


def bat(frame):
    up = frame % 2 == 0
    w = [(-60, -30 if up else 20), (-30, -6), (0, -4), (30, -6), (60, -30 if up else 20), (30, 4), (0, 14), (-30, 4)]
    return cast.Part(blob(w, "#120c1e", 7, 0.4) + contour(w, 2.2, 8), (-70, -40, 70, 30), (0, 0))


def cloud(seed):
    pts = []
    for i in range(14):
        a = i / 14 * 2 * math.pi
        pts.append((math.cos(a) * 260 * (1 + 0.15 * math.sin(a * 3 + seed)), math.sin(a) * 60 * (1 + 0.3 * abs(math.sin(a * 2)))))
    return cast.Part(blob(pts, "#41579a", seed, 2.0, opacity=0.8) + fine([p for p in pts[8:13]], 2.0, seed, opacity=0.4),
                     (-320, -100, 320, 100), (0, 0))


def map_dash(i, p0, p1):
    return cast.Part(stroke([p0, p1], 7, 500 + i, col="#a5141c", taper=(0.3, 0.3)), (min(p0[0], p1[0]) - 10, min(p0[1], p1[1]) - 10,
                                                                                         max(p0[0], p1[0]) + 10, max(p0[1], p1[1]) + 10), (0, 0))


def mote(seed):
    return cast.Part(dot(0, 0, 3.2, "#fff2d6", seed, opacity=0.9), (-6, -6, 6, 6), (0, 0))


def firefly(seed):
    return cast.Part(f'<circle cx="0" cy="0" r="14" fill="#f6e08a" fill-opacity="0.25"/>' + dot(0, 0, 4, "#fff6c0", seed), (-16, -16, 16, 16), (0, 0))


def seat_row(seed, y=0):
    out = []
    for k in range(8):
        x = -40 + k * 200
        seat = [(x, y), (x + 170, y), (x + 176, y + 330), (x - 6, y + 330)]
        out.append(shape(seat, "#2e2048", seed + k, 3.8))
        out.append(stroke([(x + 6, y + 4), (x + 85, y - 6), (x + 164, y + 4)], 4.0, seed + 20 + k, col="#e48f84", taper=(0.3, 0.3)))
    return cast.Part("".join(out), (-60, -20, 1560, 340), (0, 0))


# ================= story 2: generic person rig =================
def person_parts(who, head_spec=None):
    import people as PP
    hs = head_spec or who
    key = who if who in PP.OUTFITS else "kid"
    P = {}
    for n in TITO_HEADS:
        P["head_" + n] = part(("p_head", hs, n), lambda n=n: PP.head(PP.SPECS[hs], n, seed=sum(map(ord, hs))))
    P["torso"] = part(("p_body", key), lambda: PP.body(key, seed=sum(map(ord, key)) * 3))
    P["collar"] = part(("p_collar", key), lambda: PP.collar_part(key, seed=7))
    for side, sd in (("L", -1), ("R", 1)):
        P["arm" + side] = part(("p_arm", key, 0, side), lambda sd=sd: PP.arm(key, False, seed=11 + sd))
        P["arm" + side + "up"] = part(("p_arm", key, 1, side), lambda sd=sd: PP.arm(key, True, seed=13 + sd))
        for kind in ("open", "fist", "splay", "point", "grip"):
            P[f"hand{side}_{kind}"] = part(("p_hand", key, kind, side),
                                           lambda k=kind, sd=sd: PP.hand_part(key, k, lit=sd > 0, side=-sd, seed=17 + sd))
    P["_geom"] = PP.geom(PP.OUTFITS[key]["build"])
    return P


def draw_person(canvas, M, t, a, seed=1):
    P = a["_parts"]
    G = P["_geom"]
    g = lambda k, d=0.0: track(a.get(k, []), t, d)
    expr = pick(a.get("expr", []), t, "neutral")
    if expr not in ("shock", "joy") and blink_on(t, seed, 2.6 + (seed % 7) * 0.2):
        expr = "blink"
    breath = math.sin(t * 2 * math.pi / 3.0 + seed) * 0.012 + g("heave") * math.sin(t * 2 * math.pi * 2.2) * 0.03
    sink = g("sink")
    Mb = M @ T(0, g("dy")) @ R(g("lean")) @ S(1, 1 + breath)
    place(canvas, P, "torso", Mb)
    chuckle = g("chuckle") * math.sin(t * 2 * math.pi * 7) * 4
    nx, ny = G["neck"]
    place(canvas, P, "head_" + expr, Mb @ T(g("hx"), ny + sink * 30 + g("hy") + chuckle), rot=g("hrot") + math.sin(t * 1.7 + seed) * 0.8)
    place(canvas, P, "collar", Mb, at=(0, G["collar"][1] + sink * 30))
    for side in ("L", "R"):
        sx, sy = G["sh" + side]
        up = pick(a.get("up" + side, []), t, False)
        Ma = place(canvas, P, "arm" + side + ("up" if up else ""), Mb, at=(sx, sy + sink * 40), rot=g("arm" + side, 6 if side == "L" else -6))
        hk = pick(a.get("hand" + side, []), t, "open")
        Mh = place(canvas, P, f"hand{side}_{hk}", Ma, at=(0, G["arm_len"] - 8), rot=g("wrist" + side) + math.sin(t * 9) * g("tremble") * 6)
        pr = a.get("prop" + side)
        if pr:
            img, piv = pr["part"]
            ox, oy = pr.get("at", (0, 70))
            draw(canvas, img, Mh @ T(ox, oy) @ R(pr.get("rot", 0)) @ S(pr.get("s", 1.0)) @ T(-piv[0], -piv[1]))
