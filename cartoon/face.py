"""Shared face + hand parts: hooded eyes, barbed brows, noses, mouths with teeth, facial hair, hands."""
import math
import numpy as np
from ink import (stroke, fine, contour, blob, shape, ellipse_pts, dot, catmull, clip, dots, ticks,
                 rng, INK, FINE, SALMON, SKIN_SH, SKIN_LT, LILAC, MOUTH, TONGUE, GUM, TOOTH)

EXPR = {
    "neutral": dict(eye="open", mouth="neutral", jaw=0, brow=0.0, look=(0, 0), flare=1.0),
    "blink":   dict(eye="blink", mouth="neutral", jaw=0, brow=-0.05, look=(0, 0), flare=1.0),
    "anger":   dict(eye="angry", mouth="snarl", jaw=8, brow=-1.0, look=(0, 0.1), flare=1.6),
    "joy":     dict(eye="happy", mouth="grin", jaw=14, brow=0.35, look=(0, 0), flare=1.15),
    "smug":    dict(eye="smug", mouth="smirk", jaw=0, brow=0.25, look=(0.45, -0.1), flare=1.1),
    "shock":   dict(eye="shock", mouth="shock", jaw=52, brow=1.0, look=(0, 0), flare=1.25),
    "fear":    dict(eye="fear", mouth="grimace", jaw=12, brow=0.8, look=(-0.4, 0), flare=1.2),
    "grief":   dict(eye="sad", mouth="frown", jaw=0, brow=0.7, look=(0, 0.5), flare=0.95),
}


def jaw_pts(pts, y0, drop, ramp=60.0, squeeze=0.06, cx=0.0):
    """Jaw-drop deformation: everything below y0 moves down, easing in over `ramp`."""
    P = np.array(pts, float)
    if drop == 0:
        return P
    k = np.clip((P[:, 1] - y0) / ramp, 0, 1)
    k = k * k * (3 - 2 * k)
    P[:, 1] += drop * k
    P[:, 0] = cx + (P[:, 0] - cx) * (1 - squeeze * k * drop / 50)
    return P


# ---------------- eyes ----------------
def eye(cx, cy, s, state, side, seed, look=(0, 0), skin=SALMON, bags=2):
    """Small hooded eye. side=-1 viewer-left, +1 viewer-right. inner corner is toward -side."""
    inn = -side
    out = []
    lx, ly = look
    if state == "blink":
        lid = [(cx - s * 1.15, cy - s * 0.05), (cx, cy + s * 0.35), (cx + s * 1.15, cy - s * 0.05)]
        out.append(stroke(lid, 5.0, seed, taper=(0.25, 0.3)))
        for i in range(3):
            x = cx + (i - 1) * s * 0.55
            out.append(fine([(x, cy + s * 0.3), (x + side * 2, cy + s * 0.62)], 1.8, seed + 10 + i))
        out.append(fine([(cx - s * 1.1, cy - s * 0.55), (cx, cy - s * 0.35), (cx + s * 1.1, cy - s * 0.55)], 1.8, seed + 3))
    elif state in ("shock", "fear"):
        r = s * 1.12
        out.append(blob(ellipse_pts(cx, cy, r, r * (1.0 if state == "shock" else 0.92), 14), LILAC, seed, 0.4))
        out.append(contour(ellipse_pts(cx, cy, r, r, 14), 2.2, seed, col=FINE, opacity=0.85))
        out.append(stroke([(cx - r * 1.05, cy - r * 0.35), (cx - r * 0.3, cy - r * 1.02), (cx + r * 0.4, cy - r * 1.0),
                           (cx + r * 1.08, cy - r * 0.3)], 3.4, seed + 1, taper=(0.3, 0.35)))
        pr = s * 0.09 if state == "shock" else s * 0.13
        out.append(dot(cx + lx * r * 0.5, cy + ly * r * 0.4, pr, INK, seed + 2))
    else:
        rx, ry = s * 1.05, s * 0.62
        white = ellipse_pts(cx, cy + s * 0.05, rx, ry, 14)
        out.append(blob(white, LILAC, seed, 0.3))
        pr = {"open": 0.27, "angry": 0.16, "smug": 0.26, "sad": 0.25, "happy": 0.2}.get(state, 0.25) * s
        out.append(dot(cx + lx * rx * 0.55, cy + s * 0.12 + ly * ry * 0.4, pr, INK, seed + 2))
        # lid line height at inner/mid/outer (relative to cy)
        lid = {"open": (-0.12, -0.32, -0.1), "angry": (0.32, 0.0, -0.32), "smug": (0.18, 0.12, 0.2),
               "sad": (-0.3, -0.12, 0.28), "happy": (0.45, 0.05, 0.45)}[state]
        xin, xout = cx + inn * s * 1.22, cx - inn * s * 1.22
        edge = [(xin, cy + lid[0] * s), (cx, cy + lid[1] * s), (xout, cy + lid[2] * s)]
        if state == "happy":
            edge = [(xin, cy + 0.45 * s), (cx, cy - 0.15 * s), (xout, cy + 0.45 * s)]
        cover = edge + [(xout + side * 0, cy - s * 1.25), (xin, cy - s * 1.25)]
        out.append(blob(cover, skin, seed + 4, 0.2))
        if state == "happy":
            low = [(xin, cy + 0.85 * s), (cx, cy + 0.15 * s), (xout, cy + 0.85 * s), (xout, cy + s * 1.4), (xin, cy + s * 1.4)]
            out.append(blob(low, skin, seed + 6, 0.2))
        # heavy upper lash line with a flick past the outer corner
        flick = (xout - inn * s * 0.35, edge[2][1] - s * 0.22)
        out.append(stroke(edge + [flick], 5.2, seed + 5, taper=(0.15, 0.3), press=0.5))
        # hood crease
        out.append(fine([(xin + side * s * 0.1, edge[0][1] - s * 0.45), (cx, edge[1][1] - s * 0.48),
                         (xout, edge[2][1] - s * 0.4)], 1.9, seed + 7))
        if state != "happy":
            out.append(fine([(xin + side * s * 0.25, cy + s * 0.62), (cx, cy + s * 0.75), (xout - side * s * 0.2, cy + s * 0.55)],
                            1.6, seed + 8))
    # stacked eye bags
    for b in range(bags):
        yy = cy + s * (1.05 + b * 0.45)
        out.append(fine([(cx - s * (0.9 - b * 0.1) * 1.0, yy - s * 0.15), (cx, yy + s * 0.12),
                         (cx + s * (0.95 - b * 0.1), yy - s * 0.18)], 1.7, seed + 20 + b))
    return "".join(out)


def brow(cx, cy, length, thick, side, seed, tilt=0.0, raise_=0.0, col="#e9dfcf", barbs=7, ink=True):
    """Solid barbed brow shape. tilt>0 inner end up (worry), tilt<0 inner end down (anger)."""
    inn = -side
    r = rng(seed)
    y = cy - raise_ * thick * 1.4
    xin, xout = cx + inn * length / 2, cx - inn * length / 2
    yin = y - tilt * thick * 1.3
    yout = y + tilt * thick * 0.3 - abs(raise_) * thick * 0.25
    mid = (cx, y - thick * 0.45 - raise_ * thick * 0.3)
    top, bot = [], []
    for i in range(barbs + 1):
        t = i / barbs
        bx = xin + (xout - xin) * t
        by = (1 - t) ** 2 * yin + 2 * (1 - t) * t * mid[1] + t * t * yout
        th = thick * (0.65 + 0.5 * math.sin(math.pi * (0.25 + 0.7 * t)))
        spike = (thick * 0.55 * r.uniform(0.6, 1.1)) if i % 2 else 0
        top.append((bx + (-inn) * spike * 0.6, by - th / 2 - spike))
        bot.append((bx, by + th / 2))
    pts = top + bot[::-1]
    s = blob(pts, col, seed, 0.3)
    if ink:
        s += contour(pts, 2.2, seed, col=INK, breaks=2, opacity=0.9)
    return s


def nose(cx, cy, s, seed, flare=1.0, skin=SALMON, pores=True, light_side=-1):
    """Lumpy bulbous nose with a shadow side and a raised highlight."""
    r = rng(seed)
    bridge = [(cx - s * 0.28, cy - s * 1.35), (cx + s * 0.28, cy - s * 1.35)]
    bulb = [(cx - s * 0.32, cy - s * 1.3), (cx - s * 0.55, cy - s * 0.3), (cx - s * 0.95 * flare, cy + s * 0.3),
            (cx - s * 0.75 * flare, cy + s * 0.72), (cx - s * 0.25, cy + s * 0.62), (cx, cy + s * 0.82),
            (cx + s * 0.25, cy + s * 0.62), (cx + s * 0.75 * flare, cy + s * 0.72), (cx + s * 0.95 * flare, cy + s * 0.3),
            (cx + s * 0.55, cy - s * 0.3), (cx + s * 0.32, cy - s * 1.3)]
    out = [blob(bulb, skin, seed, 0.6)]
    sh = -light_side
    shadow = [(cx + sh * s * 0.05, cy - s * 1.2), (cx + sh * s * 0.5, cy - s * 0.3), (cx + sh * s * 0.92 * flare, cy + s * 0.35),
              (cx + sh * s * 0.7 * flare, cy + s * 0.7), (cx + sh * s * 0.15, cy + s * 0.75), (cx + sh * s * 0.2, cy + s * 0.1)]
    out.append(blob(shadow, SKIN_SH, seed + 1, 0.4))
    hl = ellipse_pts(cx + light_side * s * 0.18, cy - s * 0.05, s * 0.2, s * 0.38, 9, rot=0.2 * light_side)
    out.append(blob(hl, SKIN_LT, seed + 2, 0.3))
    out.append(blob(ellipse_pts(cx + light_side * s * 0.08, cy - s * 0.8, s * 0.09, s * 0.3, 8), SKIN_LT, seed + 3, 0.2))
    # contour: lit side + bottom
    out.append(stroke([(cx + light_side * s * 0.3, cy - s * 1.25), (cx + light_side * s * 0.52, cy - s * 0.3),
                       (cx + light_side * s * 0.92 * flare, cy + s * 0.3), (cx + light_side * s * 0.72 * flare, cy + s * 0.72),
                       (cx + light_side * s * 0.25, cy + s * 0.64)], 3.6, seed + 4))
    out.append(stroke([(cx - light_side * s * 0.6, cy + s * 0.05), (cx - light_side * s * 0.95 * flare, cy + s * 0.35),
                       (cx - light_side * s * 0.7 * flare, cy + s * 0.72), (cx, cy + s * 0.84), (cx + light_side * s * 0.2, cy + s * 0.66)],
                      3.6, seed + 5))
    # nostrils
    for sd in (-1, 1):
        nx = cx + sd * s * 0.38 * flare
        out.append(blob(ellipse_pts(nx, cy + s * 0.55, s * 0.17 * flare, s * 0.1 * flare, 8, rot=-sd * 0.4), INK, seed + 6 + sd, 0.2))
        out.append(fine([(cx + sd * s * 0.62 * flare, cy + s * 0.05), (cx + sd * s * 0.82 * flare, cy + s * 0.4),
                         (cx + sd * s * 0.7 * flare, cy + s * 0.62)], 1.8, seed + 9 + sd))
    if pores:
        out.append(dots(bulb, int(14 * s / 30), seed + 12, r=1.1, opacity=0.55))
    return "".join(out)


def _teeth(curve, n, h, down, seed, cid):
    C = catmull(curve, step=1.5)
    d = np.diff(C, axis=0)
    s = np.concatenate([[0], np.cumsum(np.hypot(d[:, 0], d[:, 1]))])
    L = s[-1]
    out = []
    for i in range(n):
        a, b = L * i / n + 0.6, L * (i + 1) / n - 0.6
        ia, ib = np.searchsorted(s, a), min(np.searchsorted(s, b), len(C) - 1)
        p0, p1 = C[ia], C[ib]
        mid = (i + 0.5) / n
        hh = h * (0.7 + 0.45 * math.sin(math.pi * mid))
        sg = 1 if down else -1
        pts = [p0 - (0, sg * 3), p1 - (0, sg * 3), p1 + (0, sg * hh * 0.85), (p1 + p0) / 2 + (0, sg * hh), p0 + (0, sg * hh * 0.85)]
        out.append(blob(pts, TOOTH, seed + i, 0.25))
        out.append(fine([p1 + (0, 0), p1 + (0, sg * hh * 0.8)], 1.4, seed + 40 + i, opacity=0.6))
    return "".join(out)


def mouth(cx, cy, w, kind, seed, jaw=0, uid="m", skin=SALMON, lip=SKIN_SH):
    """Mouth incl. lip rim, dark interior, tongue and both rows of individual teeth."""
    out = []
    defs = ""
    if kind in ("neutral", "smirk", "frown"):
        if kind == "neutral":
            pts = [(cx - w / 2, cy + 2), (cx - w * 0.2, cy - 1), (cx + w * 0.2, cy), (cx + w / 2, cy + 3)]
        elif kind == "smirk":
            pts = [(cx - w / 2, cy + 4), (cx - w * 0.1, cy + 3), (cx + w * 0.3, cy - 3), (cx + w * 0.55, cy - 12)]
        else:
            pts = [(cx - w / 2, cy + 10), (cx - w * 0.2, cy - 2), (cx + w * 0.2, cy - 2), (cx + w / 2, cy + 10)]
        lowlip = [(cx - w * 0.3, cy + 7), (cx, cy + 13), (cx + w * 0.3, cy + 7)]
        out.append(blob([pts[0], *pts[1:], (cx + w * 0.3, cy + 9), (cx, cy + 14), (cx - w * 0.3, cy + 9)], lip, seed + 1, 0.3, opacity=0.75))
        out.append(stroke(pts, 4.2, seed, taper=(0.3, 0.3)))
        out.append(fine(lowlip, 1.8, seed + 2))
        if kind == "smirk":
            out.append(fine([(cx + w * 0.55, cy - 22), (cx + w * 0.68, cy - 8), (cx + w * 0.6, cy + 4)], 1.8, seed + 3))
        if kind == "frown":
            for sd in (-1, 1):
                out.append(fine([(cx + sd * w * 0.52, cy + 12), (cx + sd * w * 0.6, cy + 24)], 1.8, seed + 4 + sd))
        return "".join(out), defs
    if kind == "grin":
        top = cy - 6
        hgt = 22 + jaw * 0.55
        outer = [(cx - w * 0.6, top - 6), (cx - w * 0.2, top - 2), (cx + w * 0.2, top - 2), (cx + w * 0.6, top - 6),
                 (cx + w * 0.42, top + hgt * 0.65), (cx, top + hgt + 5), (cx - w * 0.42, top + hgt * 0.65)]
        inner = [(cx - w * 0.52, top - 2), (cx, top + 2), (cx + w * 0.52, top - 2), (cx + w * 0.36, top + hgt * 0.6),
                 (cx, top + hgt), (cx - w * 0.36, top + hgt * 0.6)]
    elif kind == "shock":
        top = cy - 6
        hgt = 30 + jaw
        outer = [(cx - w * 0.34, top - 3), (cx, top - 7), (cx + w * 0.34, top - 3), (cx + w * 0.4, top + hgt * 0.5),
                 (cx + w * 0.25, top + hgt + 4), (cx - w * 0.25, top + hgt + 4), (cx - w * 0.4, top + hgt * 0.5)]
        inner = [(cx - w * 0.28, top + 1), (cx, top - 2), (cx + w * 0.28, top + 1), (cx + w * 0.33, top + hgt * 0.5),
                 (cx + w * 0.2, top + hgt), (cx - w * 0.2, top + hgt), (cx - w * 0.33, top + hgt * 0.5)]
    elif kind == "snarl":
        top = cy - 8
        hgt = 20 + jaw * 0.6
        outer = [(cx - w * 0.6, top + 4), (cx - w * 0.3, top - 6), (cx + w * 0.3, top - 6), (cx + w * 0.6, top + 4),
                 (cx + w * 0.5, top + hgt + 4), (cx, top + hgt + 8), (cx - w * 0.5, top + hgt + 4)]
        inner = [(cx - w * 0.53, top + 5), (cx - w * 0.28, top - 1), (cx + w * 0.28, top - 1), (cx + w * 0.53, top + 5),
                 (cx + w * 0.44, top + hgt), (cx, top + hgt + 3), (cx - w * 0.44, top + hgt)]
    else:  # grimace
        top = cy - 4
        hgt = 16 + jaw * 0.5
        outer = [(cx - w * 0.62, top + 6), (cx, top - 4), (cx + w * 0.62, top + 6), (cx + w * 0.5, top + hgt + 6),
                 (cx, top + hgt + 2), (cx - w * 0.5, top + hgt + 6)]
        inner = [(cx - w * 0.55, top + 6), (cx, top), (cx + w * 0.55, top + 6), (cx + w * 0.45, top + hgt + 2),
                 (cx, top + hgt - 1), (cx - w * 0.45, top + hgt + 2)]
    out.append(blob(outer, lip, seed + 1, 0.4))
    out.append(blob(inner, MOUTH, seed + 2, 0.3))
    cid = f"{uid}_{seed}"
    defs += clip(cid, inner)
    g = [f'<g clip-path="url(#{cid})">']
    xs = np.array(inner)[:, 0]
    ys = np.array(inner)[:, 1]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    g.append(blob(ellipse_pts(cx + 2, y1 - 2, (x1 - x0) * 0.32, (y1 - y0) * 0.38, 10), TONGUE, seed + 3, 0.3))
    g.append(fine([(cx + 1, y1 - (y1 - y0) * 0.32), (cx + 2, y1 - 3)], 1.6, seed + 8, opacity=0.5))
    if kind == "grin":
        g.append(blob([(x0 - 4, y0 - 6), (x1 + 4, y0 - 6), (x1, y0 + 9), (cx, y0 + 13), (x0, y0 + 9)], GUM, seed + 4, 0.3))
        g.append(_teeth([(x0 + 4, y0 + 7), (cx, y0 + 11), (x1 - 4, y0 + 7)], 8, 12, True, seed + 10, cid))
        g.append(_teeth([(x0 + w * 0.14, y1 - 2), (cx, y1 + 2), (x1 - w * 0.14, y1 - 2)], 7, 8, False, seed + 30, cid))
    elif kind == "shock":
        g.append(_teeth([(x0 + 3, y0 + 1), (cx, y0 - 1), (x1 - 3, y0 + 1)], 6, 9, True, seed + 10, cid))
        g.append(_teeth([(x0 + w * 0.08, y1 + 1), (cx, y1 + 3), (x1 - w * 0.08, y1 + 1)], 6, 7, False, seed + 30, cid))
    else:
        g.append(_teeth([(x0 + 2, y0 + 1), (cx, y0 + 2), (x1 - 2, y0 + 1)], 9, (y1 - y0) * 0.52, True, seed + 10, cid))
        g.append(_teeth([(x0 + 4, y1), (cx, y1 + 2), (x1 - 4, y1)], 8, (y1 - y0) * 0.5, False, seed + 30, cid))
    g.append("</g>")
    out.append("".join(g))
    out.append(contour(inner, 3.2, seed + 5, breaks=2))
    out.append(fine([outer[-2], outer[-1] if kind != "grin" else outer[-1]], 1.6, seed + 6))
    if kind in ("grin", "snarl", "grimace"):
        for sd in (-1, 1):
            out.append(fine([(cx + sd * w * 0.62, top - 14), (cx + sd * w * 0.74, top + 2), (cx + sd * w * 0.66, top + 16)], 1.9, seed + 7 + sd))
    return "".join(out), defs


def barbed_hair(pts_top, pts_bot, col, seed, spike=8, every=2, ink=True, inkw=2.6):
    """Solid facial-hair / hair mass whose bottom edge is barbed."""
    r = rng(seed)
    t0 = np.asarray(pts_top[0], float)
    if np.linalg.norm(np.asarray(pts_bot[0], float) - t0) > np.linalg.norm(np.asarray(pts_bot[-1], float) - t0):
        pts_bot = list(pts_bot)[::-1]
    B = catmull(pts_bot, step=7)
    bb = []
    for i, p in enumerate(B):
        if i % every == 0 and 0 < i < len(B) - 1:
            bb.append((p[0] + r.uniform(-2, 2), p[1] + spike * r.uniform(0.6, 1.2)))
        else:
            bb.append((p[0], p[1]))
    pts = list(map(tuple, catmull(pts_top, step=7))) + bb[::-1]
    s = f'<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'Z" fill="{col}"/>'
    if ink:
        s += stroke(bb[::-1], inkw, seed + 1, dense=True, taper=(0.1, 0.1), wob=0.2)
        s += stroke(catmull(pts_top, step=4), inkw * 0.8, seed + 2, dense=True, taper=(0.15, 0.15))
    return s


# ---------------- hands ----------------
def _finger(base, ang, length, width, curl, seed, skin, nail=True):
    """Finger as padded polygon: bulges at pads, knuckle creases, short dark nail at tip."""
    pts = [np.array(base, float)]
    a = ang
    seglens = [0.42, 0.33, 0.25]
    for k, sl in enumerate(seglens):
        a += curl * (k + 1) * 0.45
        pts.append(pts[-1] + np.array([math.cos(a), math.sin(a)]) * length * sl)
    C = catmull(pts, step=1.5)
    d = np.diff(C, axis=0)
    s = np.concatenate([[0], np.cumsum(np.hypot(d[:, 0], d[:, 1]))])
    u = s / s[-1]
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    pad = 1 + 0.12 * np.sin(u * math.pi * 6 - 0.5)
    tipr = np.where(u > 0.86, np.sqrt(np.clip(1 - ((u - 0.86) / 0.14) ** 2, 0.02, 1)), 1)
    wd = width * pad * tipr * (1 - 0.15 * u)
    L = C + N * (wd / 2)[:, None]
    R = C - N * (wd / 2)[:, None]
    poly = np.vstack([L, R[::-1]])
    out = [f'<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in poly) + f'Z" fill="{skin}"/>']
    out.append(stroke(L, 2.8, seed, dense=True, taper=(0.05, 0.25)))
    out.append(stroke(R[::-1], 2.8, seed + 1, dense=True, taper=(0.25, 0.05)))
    tipc = (L[-1] + R[-1]) / 2
    out.append(stroke(np.vstack([L[-int(len(L) * 0.15):], R[::-1][:int(len(R) * 0.15)]]), 2.8, seed + 2, dense=True, taper=(0.3, 0.3)))
    for jt in (0.42, 0.75):
        i = int(jt * (len(C) - 1))
        c, n = C[i], N[i]
        out.append(fine([c + n * wd[i] * 0.38, c + n * wd[i] * 0.05], 1.5, seed + int(jt * 100)))
        out.append(fine([c - n * wd[i] * 0.05 + T[i] * 2, c - n * wd[i] * 0.32 + T[i] * 2], 1.5, seed + int(jt * 100) + 1))
    if nail:
        i0 = int(0.84 * (len(C) - 1))
        c0 = C[i0]
        nl = [c0 + N[i0] * wd[i0] * 0.3, tipc + N[-1] * wd[i0] * 0.25 - T[-1] * 1.2, tipc - N[-1] * wd[i0] * 0.25 - T[-1] * 1.2,
              c0 - N[i0] * wd[i0] * 0.3]
        out.append(blob(nl, "#3a1610", seed + 9, 0.2))
    return "".join(out)


def hand(kind, lit, seed, size=1.0, ring=None, side=1):
    """Hand with wrist pivot at (0,0), pointing down (+y). side flips thumb (1 = thumb on viewer-left)."""
    skin = SALMON if lit else SKIN_SH
    shade = SKIN_SH if lit else "#8f3a2e"
    S = size
    out = []
    if kind in ("open", "point", "splay", "grip"):
        palm = [(-26 * S, 0), (26 * S, 0), (32 * S, 30 * S), (30 * S, 58 * S), (0, 64 * S), (-30 * S, 58 * S), (-33 * S, 28 * S)]
        palm = [(x * side, y) for x, y in palm]
        out.append(blob(palm, skin, seed, 0.5))
        out.append(blob([(10 * S * side, 8 * S), (30 * S * side, 30 * S), (28 * S * side, 56 * S), (8 * S * side, 50 * S)], shade, seed + 1, 0.4, opacity=0.6))
        out.append(contour(palm, 3.2, seed, breaks=2))
        spread = {"open": 0.12, "point": 0.08, "splay": 0.3, "grip": 0.05}[kind]
        curls = {"open": [0.15] * 4, "point": [0.0, 1.25, 1.3, 1.3], "splay": [0.05] * 4, "grip": [1.1] * 4}[kind]
        lens = [58, 64, 60, 48]
        for i in range(4):
            bx = (-22 + i * 14.5) * S * side
            ang = math.pi / 2 + (i - 1.5) * spread * side
            out.append(_finger((bx, 56 * S), ang, lens[i] * S, 15 * S, curls[i] * side * -1 * (1 if kind != "point" else 1), seed + 20 + i * 7, skin))
            if ring and i == 2:
                out.append(blob([(bx - 9 * S * side, 70 * S), (bx + 9 * S * side, 70 * S), (bx + 9 * S * side, 77 * S), (bx - 9 * S * side, 77 * S)], ring, seed + 60, 0.3))
                out.append(contour([(bx - 9 * S * side, 70 * S), (bx + 9 * S * side, 70 * S), (bx + 9 * S * side, 77 * S), (bx - 9 * S * side, 77 * S)], 1.8, seed + 61))
        # thumb
        out.append(_finger((-28 * S * side, 18 * S), math.pi / 2 + 0.75 * side, 52 * S, 17 * S, -0.25 * side, seed + 70, skin))
        for k in range(4):  # knuckle bumps
            bx = (-22 + k * 14.5) * S * side
            out.append(fine([(bx - 5 * S, 52 * S), (bx, 49 * S), (bx + 5 * S, 52 * S)], 1.5, seed + 80 + k))
        out.append(fine([(-14 * S * side, 30 * S), (0, 36 * S), (16 * S * side, 32 * S)], 1.5, seed + 90))
    else:  # fist
        body = [(-30 * S, 0), (30 * S, 0), (40 * S, 30 * S), (40 * S, 70 * S), (0, 78 * S), (-38 * S, 72 * S), (-40 * S, 30 * S)]
        body = [(x * side, y) for x, y in body]
        out.append(blob(body, skin, seed, 0.5))
        out.append(blob([(8 * S * side, 6 * S), (38 * S * side, 30 * S), (38 * S * side, 68 * S), (10 * S * side, 70 * S)], shade, seed + 1, 0.4, opacity=0.55))
        out.append(contour(body, 3.4, seed, breaks=2))
        for i in range(4):  # curled finger rolls with knuckle bumps and nails peeking
            y = 30 * S + i * 11.5 * S
            x0, x1 = -38 * S * side, 36 * S * side
            roll = [(x0, y - 6 * S), ((x0 + x1) / 2, y - 7 * S), (x1, y - 4 * S), (x1 + 3 * S * side, y + 3 * S), ((x0 + x1) / 2, y + 6 * S), (x0, y + 5 * S)]
            out.append(blob(roll, skin if i % 2 == 0 else SKIN_LT if lit else skin, seed + 40 + i, 0.3))
            out.append(stroke([(x0 + 4 * side, y + 5 * S), ((x0 + x1) / 2, y + 6.5 * S), (x1 - 2 * side, y + 3 * S)], 2.4, seed + 50 + i))
            out.append(blob(ellipse_pts(x1 - 8 * S * side, y + 1 * S, 5 * S, 3.2 * S, 7), "#3a1610", seed + 55 + i, 0.2))
            out.append(fine([(x0 + 10 * S * side, y - 2 * S), (x0 + 14 * S * side, y + 1 * S)], 1.4, seed + 60 + i))
        if ring:
            y = 30 * S + 2 * 11.5 * S
            out.append(blob([(-6 * S * side, y - 6 * S), (4 * S * side, y - 6 * S), (4 * S * side, y + 6 * S), (-6 * S * side, y + 6 * S)], ring, seed + 66, 0.2))
        thumb = [(-40 * S * side, 26 * S), (-10 * S * side, 22 * S), (14 * S * side, 30 * S), (12 * S * side, 38 * S), (-20 * S * side, 38 * S), (-42 * S * side, 40 * S)]
        out.append(blob(thumb, skin, seed + 70, 0.3))
        out.append(contour(thumb, 2.6, seed + 71))
        out.append(blob(ellipse_pts(8 * S * side, 31 * S, 6 * S, 4 * S, 7), "#3a1610", seed + 72, 0.2))
    return "".join(out)
