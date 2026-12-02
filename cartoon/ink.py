"""Dip-pen ink + hand-cut fill primitives. Every line is a filled polygon (no SVG stroke)."""
import math
import subprocess
import io
import numpy as np
from PIL import Image

INK = "#170b08"
FINE = "#4d140a"
FINE_A = 0.72  # translucent dark red for finest marks

# ---------------- locked palette ----------------
COBALT = "#2c4a9e"
SALMON = "#e8735a"     # shared skin
CREAM = "#f3e5c6"
MUSTARD = "#d9a22c"
MOSS = "#56703c"
SKIN_SH = "#b44c3b"    # exactly one darker skin tone
SKIN_LT = "#f6a88e"    # exactly one lighter skin tone
LILAC = "#dccbee"      # eye whites
MOUTH = "#3b0c09"
TONGUE = "#d9606a"
GUM = "#ee8f95"
TOOTH = "#fbf3df"


def rng(seed):
    return np.random.default_rng(int(seed) & 0xFFFFFFFF)


def catmull(pts, closed=False, step=2.0):
    P = np.asarray(pts, float)
    if len(P) < 2:
        return P
    if len(P) == 2 and not closed:
        n = max(2, int(np.linalg.norm(P[1] - P[0]) / step))
        t = np.linspace(0, 1, n)[:, None]
        return P[0] * (1 - t) + P[1] * t
    if closed and len(P) == 4:  # quads stay straight-edged (architecture, planks, belts)
        out = []
        for i in range(4):
            a, b = P[i], P[(i + 1) % 4]
            n = max(2, int(np.linalg.norm(b - a) / step))
            t = np.linspace(0, 1, n, endpoint=False)[:, None]
            out.append(a * (1 - t) + b * t)
        out.append(P[:1])
        return np.vstack(out)
    if closed:
        Q = np.vstack([P[-1], P, P[0], P[1]])
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        L = np.linalg.norm(p2 - p1)
        n = max(2, int(L / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        t2, t3 = t * t, t * t * t
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(Q[-2][None])
    return np.vstack(out)


def _lf(r, s, period=(40, 140), n=3):
    """low-frequency noise along arclength s (array, px)."""
    acc = np.zeros_like(s)
    for _ in range(n):
        p = r.uniform(*period)
        acc += np.sin(2 * math.pi * s / p + r.uniform(0, 6.283))
    return acc / n


def _fmt(P):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in P) + "Z"


def _smooth01(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def stroke(pts, w=4.0, seed=0, col=INK, taper=(0.2, 0.28), press=0.45, wob=0.7,
           dense=False, closed=False, opacity=None, minw=0.0):
    """Variable-width tapered dip-pen stroke -> SVG <path>."""
    C = np.asarray(pts, float) if dense else catmull(pts, closed)
    if len(C) < 2:
        return ""
    d = np.diff(C, axis=0)
    seg = np.hypot(d[:, 0], d[:, 1])
    s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1]
    if L < 0.5:
        return ""
    u = s / L
    r = rng(seed)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    swell = 0.62 + press * np.sin(math.pi * u) ** 0.8 + 0.12 * _lf(r, s, (30, 90))
    tin = _smooth01(u / max(taper[0], 1e-3)) if taper[0] > 0 else 1.0
    tout = _smooth01((1 - u) / max(taper[1], 1e-3)) if taper[1] > 0 else 1.0
    wd = w * np.maximum(swell * tin * tout, minw)
    wobble = wob * _lf(r, s, (50, 160))
    Lp = C + N * (wd / 2 + wobble)[:, None]
    Rp = C - N * (wd / 2 - wobble)[:, None]
    poly = np.vstack([Lp, Rp[::-1]])
    op = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return f'<path d="{_fmt(poly)}" fill="{col}"{op}/>'


def fine(pts, w=1.8, seed=0, **kw):
    kw.setdefault("col", FINE)
    kw.setdefault("opacity", FINE_A)
    return stroke(pts, w, seed, **kw)


def contour(pts, w=4.0, seed=0, col=INK, breaks=2, overlap=0.035, **kw):
    """Closed outline drawn as a few overlapping tapered pen strokes."""
    C = catmull(pts, closed=True)
    n = len(C)
    r = rng(seed + 7)
    starts = np.sort(r.uniform(0, 1, breaks))
    out = []
    for i in range(breaks):
        a = starts[i]
        b = starts[(i + 1) % breaks] + (1 if i == breaks - 1 else 0)
        a -= overlap
        b += overlap
        idx = (np.arange(int(a * n), int(b * n)) % n)
        if len(idx) < 3:
            continue
        out.append(stroke(C[idx], w, seed + i * 31, col=col, dense=True,
                          taper=(0.08, 0.1), **kw))
    return "".join(out)


def blob(pts, fill, seed=0, jit=0.9, closed=True, opacity=None, extra=""):
    """Flat fill with a slightly hand-cut, jittered edge."""
    C = catmull(pts, closed=closed)
    r = rng(seed + 3)
    if jit > 0 and len(C) > 4:
        d = np.diff(np.vstack([C, C[:1]]), axis=0)
        s = np.concatenate([[0], np.cumsum(np.hypot(d[:, 0], d[:, 1]))])[:-1]
        T = np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        N = np.stack([-T[:, 1], T[:, 0]], 1)
        C = C + N * (jit * (_lf(r, s, (8, 40)) + 0.3 * r.standard_normal(len(s)) * 0.5))[:, None]
    op = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return f'<path d="{_fmt(C)}" fill="{fill}"{op}{extra}/>'


def shape(pts, fill, seed=0, w=4.0, jit=0.9, ink=INK, breaks=2, line=True, **kw):
    s = blob(pts, fill, seed, jit)
    if line and w > 0:
        s += contour(pts, w, seed, col=ink, breaks=breaks, **kw)
    return s


def ellipse_pts(cx, cy, rx, ry, n=14, rot=0.0, seed=None, lump=0.0):
    r = rng(seed) if seed is not None else None
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    k = 1 + (r.uniform(-lump, lump, n) if r is not None and lump else 0)
    x = np.cos(a) * rx * k
    y = np.sin(a) * ry * k
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)


def dot(x, y, r, col=FINE, seed=0, opacity=None):
    return blob(ellipse_pts(x, y, r, r * 0.9, 7, seed=seed, lump=0.15), col, seed, 0.0, opacity=opacity)


# ---------------- textures ----------------
def inside(poly, P):
    poly = np.asarray(poly, float)
    x, y = P[:, 0], P[:, 1]
    res = np.zeros(len(P), bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cond = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi)
        res ^= cond
        j = i
    return res


def scatter(poly, n, seed, margin=0.0):
    poly = catmull(poly, closed=True, step=6)
    r = rng(seed)
    lo, hi = poly.min(0), poly.max(0)
    P = r.uniform(lo, hi, (n * 4, 2))
    P = P[inside(poly, P)]
    return P[:n]


def ticks(poly, n, seed, length=7, angle=0.4, spread=0.35, w=1.6, col=FINE, curve=0.0, opacity=FINE_A):
    r = rng(seed)
    out = []
    for i, (x, y) in enumerate(scatter(poly, n, seed)):
        a = angle + r.uniform(-spread, spread)
        l = length * r.uniform(0.7, 1.25)
        dx, dy = math.cos(a) * l / 2, math.sin(a) * l / 2
        mx, my = -dy * curve, dx * curve
        out.append(stroke([(x - dx, y - dy), (x + mx, y + my), (x + dx, y + dy)], w, seed * 13 + i,
                          col=col, opacity=opacity, wob=0.15, taper=(0.4, 0.5)))
    return "".join(out)


def dots(poly, n, seed, r=1.2, col=FINE, opacity=0.6):
    R = rng(seed)
    return "".join(dot(x, y, r * R.uniform(0.6, 1.3), col, seed + i, opacity)
                   for i, (x, y) in enumerate(scatter(poly, n, seed)))


def dash_row(p0, p1, n, seed, length=8, w=1.8, col=FINE, opacity=FINE_A):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d) + 1e-9
    t = d / L
    r = rng(seed)
    out = []
    for i in range(n):
        c = p0 + d * (i + 0.5) / n + r.normal(0, 0.8, 2)
        l = length * r.uniform(0.7, 1.2)
        out.append(stroke([c - t * l / 2, c + t * l / 2], w, seed + i, col=col, opacity=opacity,
                          wob=0.1, taper=(0.35, 0.35)))
    return "".join(out)


def fur(poly, n, seed, direction=1.2, length=12, w=1.7, col=INK, opacity=0.85):
    return ticks(poly, n, seed, length, direction, 0.18, w, col, curve=0.25, opacity=opacity)


def crack(x, y, seed, length=60, angle=1.3, depth=3, w=2.2, col=INK):
    r = rng(seed)
    pts = [(x, y)]
    a = angle
    seglen = length / 5
    out = []
    for i in range(5):
        a += r.uniform(-0.6, 0.6)
        x += math.cos(a) * seglen
        y += math.sin(a) * seglen
        pts.append((x, y))
        if depth > 0 and r.random() < 0.35:
            out.append(crack(x, y, seed * 7 + i, length * 0.45, a + r.choice([-0.9, 0.9]), depth - 1, w * 0.7, col))
    out.insert(0, stroke(pts, w, seed, col=col, taper=(0.1, 0.6), wob=0.3))
    return "".join(out)


def masonry(x0, y0, x1, y1, seed, course=38, w=2.2, col=INK, opacity=0.8, brick=90):
    """Broken course lines + staggered joints."""
    r = rng(seed)
    out = []
    y = y0 + course * r.uniform(0.4, 1)
    row = 0
    while y < y1:
        x = x0
        while x < x1:
            l = r.uniform(40, 140)
            if r.random() < 0.8:
                out.append(stroke([(x, y + r.normal(0, 1.2)), (x + l * 0.5, y + r.normal(0, 1.5)),
                                   (min(x + l, x1), y + r.normal(0, 1.2))], w, seed + row * 97 + int(x),
                                  col=col, opacity=opacity, taper=(0.15, 0.2), wob=0.6))
            x += l + r.uniform(6, 22)
        jx = x0 + (row % 2) * brick / 2 + r.uniform(-8, 8)
        while jx < x1:
            if r.random() < 0.7:
                out.append(stroke([(jx, y - course + 4), (jx + r.normal(0, 1.5), y - 3)], w * 0.8,
                                  seed + row * 131 + int(jx), col=col, opacity=opacity, wob=0.2))
            jx += brick * r.uniform(0.85, 1.15)
        y += course * r.uniform(0.85, 1.15)
        row += 1
    return "".join(out)


def wood(x0, y0, x1, y1, seed, plank=46, horizontal=True, col=INK, w=2.2):
    r = rng(seed)
    out = []
    if horizontal:
        y = y0
        k = 0
        while y < y1:
            y2 = min(y + plank * r.uniform(0.85, 1.1), y1)
            out.append(stroke([(x0, y2), ((x0 + x1) / 2, y2 + r.normal(0, 1.5)), (x1, y2)], w, seed + k,
                              col=col, taper=(0.03, 0.03), wob=0.6))
            for j in range(int((x1 - x0) / 55) if y2 - y > 14 else 0):
                gx = r.uniform(x0, x1)
                gy = r.uniform(y + 6, y2 - 6)
                out.append(fine([(gx, gy), (gx + r.uniform(10, 24), gy + r.normal(0, 1.2))], 1.6, seed + k * 50 + j))
            y = y2
            k += 1
    else:
        x = x0
        k = 0
        while x < x1:
            x2 = min(x + plank * r.uniform(0.85, 1.1), x1)
            out.append(stroke([(x2, y0), (x2 + r.normal(0, 1.5), (y0 + y1) / 2), (x2, y1)], w, seed + k,
                              col=col, taper=(0.03, 0.03), wob=0.6))
            for j in range(int((y1 - y0) / 55) if x2 - x > 14 else 0):
                gy = r.uniform(y0, y1)
                gx = r.uniform(x + 6, x2 - 6)
                out.append(fine([(gx, gy), (gx + r.normal(0, 1.2), gy + r.uniform(10, 24))], 1.6, seed + k * 50 + j))
            x = x2
            k += 1
    return "".join(out)


def scroll(cx, cy, size, seed, col=FINE, w=2.0, flip=1):
    """Brocade scroll: a spiral with a leaf tick."""
    a = np.linspace(0, 3.6 * math.pi, 26)
    rr = size * (1 - a / (4.2 * math.pi))
    pts = np.stack([cx + flip * np.cos(a) * rr, cy + np.sin(a) * rr], 1)
    out = stroke(pts, w, seed, col=col, taper=(0.05, 0.5), opacity=0.85)
    out += stroke([(cx + flip * size, cy), (cx + flip * size * 1.6, cy - size * 0.6), (cx + flip * size * 2.1, cy - size * 0.2)],
                  w, seed + 1, col=col, opacity=0.85)
    return out


def medallion(cx, cy, r, seed, fill, col=FINE):
    out = blob(ellipse_pts(cx, cy, r, r, 16), fill, seed, 0.5)
    out += contour(ellipse_pts(cx, cy, r, r, 16), 2.0, seed, col=col, opacity=0.85)
    for i in range(8):
        a = i * math.pi / 4
        out += dot(cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62, r * 0.1, col, seed + i, 0.85)
    out += dot(cx, cy, r * 0.22, col, seed + 99, 0.85)
    return out


def plaid(clip_id, x0, y0, x1, y1, base, c1, c2, seed, pitch=44, angle=0.0):
    r = rng(seed)
    g = [f'<g clip-path="url(#{clip_id})"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{base}"/>']
    t = f' transform="rotate({math.degrees(angle):.1f} {(x0 + x1) / 2:.0f} {(y0 + y1) / 2:.0f})"'
    g.append(f"<g{t}>")
    span = max(x1 - x0, y1 - y0)
    X0, Y0 = (x0 + x1) / 2 - span, (y0 + y1) / 2 - span
    k = 0
    for v in np.arange(0, 2 * span, pitch):
        g.append(blob([(X0 + v, Y0), (X0 + v + pitch * 0.32, Y0), (X0 + v + pitch * 0.32, Y0 + 2 * span), (X0 + v, Y0 + 2 * span)],
                      c1, seed + k, 0.6, opacity=0.55))
        g.append(blob([(X0, Y0 + v), (X0 + 2 * span, Y0 + v), (X0 + 2 * span, Y0 + v + pitch * 0.32), (X0, Y0 + v + pitch * 0.32)],
                      c1, seed + k + 500, 0.6, opacity=0.55))
        g.append(stroke([(X0 + v + pitch * 0.7, Y0), (X0 + v + pitch * 0.7, Y0 + 2 * span)], 1.6, seed + k + 900, col=c2, opacity=0.8, wob=0.4, taper=(0, 0)))
        g.append(stroke([(X0, Y0 + v + pitch * 0.7), (X0 + 2 * span, Y0 + v + pitch * 0.7)], 1.6, seed + k + 1300, col=c2, opacity=0.8, wob=0.4, taper=(0, 0)))
        k += 1
    g.append("</g></g>")
    return "".join(g)


def clip(cid, pts):
    return f'<clipPath id="{cid}"><path d="{_fmt(catmull(pts, closed=True))}"/></clipPath>'


def glint(x, y, s=14, col="#fffbe8"):
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        rr = s if i % 2 == 0 else s * 0.18
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    return f'<path d="{_fmt(pts)}" fill="{col}"/>'


# ---------------- raster ----------------
def svg_doc(w, h, body, vb=None, defs=""):
    vb = vb or (0, 0, w, h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}"><defs>{defs}</defs>{body}</svg>')


def raster(body, x0, y0, x1, y1, scale=2.0, defs=""):
    """Rasterise local-coord art in box (x0,y0)-(x1,y1) at `scale` → RGBA PIL image."""
    W, H = int(round((x1 - x0) * scale)), int(round((y1 - y0) * scale))
    doc = svg_doc(W, H, body, (x0, y0, x1 - x0, y1 - y0), defs)
    png = subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H)], input=doc.encode(),
                         capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")
