"""Frame engine: camera + parallax, rigs, ambient motion, whips, film finish, captions, encode."""
import sys
import os
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
from rig import T, R, S, draw, track, pick, part, svg_part
import sets
import cast
from ink import glint, blob, stroke, catmull, INK, CREAM
from shots import SHOTS, FPS, timeline

OW, OH = 1080, 1920
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "baloo-2-latin-800-normal.woff")
DEPTH = {"sky": 0.3, "back": 0.62, "mid": 1.0, "fore": 1.3}
TR = 3  # whip frames on each side of a cut (6 total)


# ---------------- camera ----------------
def cam_at(keys, u):
    if u <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if u <= b[0]:
            w = rig.smooth((u - a[0]) / (b[0] - a[0]))
            return tuple(x + (y - x) * w for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]


def layer_cam(c, c0, f):
    x, y, z, r = c
    x0, y0, z0, _ = c0
    xf, yf = x0 + (x - x0) * f, y0 + (y - y0) * f
    zf = z0 * (z / z0) ** f if z0 > 0 else z
    zf = max(zf, 0.78)
    # clamp inside the set (with a little margin for rotation)
    hw, hh = OW / 2 / zf * 1.03, OH / 2 / zf * 1.03
    xf = min(max(xf, hw), sets.W - hw) if sets.W > 2 * hw else sets.W / 2
    yf = min(max(yf, hh), sets.H - hh) if sets.H > 2 * hh else sets.H / 2
    return T(OW / 2, OH / 2) @ R(r) @ S(zf) @ T(-xf, -yf)


# ---------------- ambient ----------------
def hashf(i, k=0):
    return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1


def ambient(canvas, kind, t, Mcam, shot, u):
    if kind in ("bats", "birds"):
        for i in range(3):
            x = (hashf(i) * 1500 + t * (140 + 60 * i) * (1 if i % 2 else -1)) % 1900 - 200
            y = 300 + hashf(i, 2) * 600 + math.sin(t * 3 + i) * 30
            img, piv = rig.part(("bat", int(t * 8 + i) % 2), lambda f=int(t * 8 + i) % 2: rig.bat(f))
            draw(canvas, img, Mcam["sky"] @ T(x, y) @ S(0.6 + 0.2 * hashf(i, 3)))
    elif kind == "clouds":
        for i in range(2):
            x = (hashf(i, 5) * 1500 + t * 25 * (i + 1)) % 2100 - 300
            img, _ = rig.part(("cloud", i), lambda i=i: rig.cloud(40 + i))
            draw(canvas, img, Mcam["sky"] @ T(x, 760 + i * 200))
    elif kind == "fireflies":
        for i in range(14):
            x = 100 + hashf(i, 7) * 1300 + math.sin(t * 0.9 + i) * 40
            y = 1550 + hashf(i, 8) * 700 + math.cos(t * 1.3 + i * 2) * 30
            a = 0.5 + 0.5 * math.sin(t * 4 + i * 1.7)
            img, _ = rig.part(("firefly",), lambda: rig.firefly(3))
            draw(canvas, img, Mcam["mid"] @ T(x, y), opacity=a)
    elif kind == "moths":
        for i in range(6):
            a = t * (3 + i * 0.4) + i
            x, y = 1300 + math.cos(a) * (50 + 12 * i), 990 + math.sin(a * 1.3) * (40 + 8 * i)
            img, _ = rig.part(("mote", 1), lambda: rig.mote(1))
            draw(canvas, img, Mcam["mid"] @ T(x, y) @ S(1.4))
    elif kind == "motes":
        for i in range(34):
            x = (hashf(i, 9) * 1500 + t * 12 * (1 + hashf(i, 4))) % 1500
            y = (hashf(i, 10) * 2400 - t * 18 * (0.5 + hashf(i, 6))) % 2400
            img, _ = rig.part(("mote", 2), lambda: rig.mote(2))
            draw(canvas, img, Mcam["mid"] @ T(x, y), opacity=0.35 + 0.4 * math.sin(t * 2 + i) ** 2)
    elif kind == "waves":
        k = int(t * 8) % 3
        img, _ = rig.part(("waves", k), lambda: rig.radio_waves(k))
        draw(canvas, img, Mcam["mid"] @ T(716, 1330))
    elif kind == "shutters":
        wins = sets.WINDOWS.get(2100, [])
        for i, (wx, wy) in enumerate(wins):
            tc = (0.08 + 0.16 * i) * shot["_dur"]
            if t < tc:
                continue
            sx = track([(tc, 1.0, "snap")], t, 0.0)
            img, _ = rig.part(("shutter",), shutter_part)
            draw(canvas, img, Mcam["back"] @ T(wx, wy) @ S(max(sx, 0.02), 1))
    elif kind == "path":
        p0, p1 = shot["path"]
        prog = p0 + (p1 - p0) * rig.smooth(min(u * 1.15, 1))
        segs = map_segments()
        n = int(len(segs) * prog)
        for i in range(n):
            img, _ = rig.part(("dash", i), lambda i=i: rig.map_dash(i, *segs[i]))
            draw(canvas, img, Mcam["back"])
        if 0 < n < len(segs):
            img, _ = rig.part(("pin",), pin_part)
            draw(canvas, img, Mcam["back"] @ T(*segs[n - 1][1]) @ S(0.35))
    elif kind == "beam":
        img, _ = rig.part(("beam",), beam_part, scale=0.5)
        draw(canvas, img, Mcam["mid"], opacity=0.75 + 0.25 * math.sin(t * 23) * math.sin(t * 7.1))
    elif kind == "flicker":
        img, _ = rig.part(("glow",), glow_part, scale=0.5)
        draw(canvas, img, Mcam["back"], opacity=0.25 + 0.2 * abs(math.sin(t * 13.0) * math.sin(t * 5.3)))


def shutter_part():
    out = blob([(0, 0), (110, 0), (110, 170), (0, 170)], "#22386f", 1, 0.4)
    out += stroke([(4, 4), (106, 166)], 7, 2) + stroke([(106, 4), (4, 166)], 7, 3)
    out += stroke([(0, 85), (110, 85)], 9, 4, col="#7d4a33")
    return cast.Part(out, (-8, -8, 118, 178), (0, 0))


def pin_part():
    out = stroke([(0, 0), (0, -120)], 7, 5)
    out += blob(rig.ellipse_pts(0, -140, 34, 34, 12), "#a5141c", 6, 0.4) + rig.contour(rig.ellipse_pts(0, -140, 34, 34, 12), 3, 7)
    out += glint(-10, -152, 10)
    return cast.Part(out, (-50, -190, 50, 10), (0, 0))


def beam_part():
    pts = [(560, 2600), (940, 2600), (1250, 250), (250, 260)]
    return cast.Part(blob(pts, "#fbe9cf", 1, 2, opacity=0.16) + blob([(680, 2600), (820, 2600), (1000, 400), (500, 410)], "#fff4e0", 2, 2, opacity=0.1),
                     (0, 0, sets.W, sets.H), (0, 0))


def glow_part():
    return cast.Part(blob([(260, 260), (1240, 240), (1250, 1140), (250, 1150)], "#fff6e8", 1, 1), (0, 0, sets.W, sets.H), (0, 0))


_SEGS = None


def map_segments():
    global _SEGS
    if _SEGS is None:
        pts = [(1040, 940), (930, 1010), (760, 1000), (600, 960), (500, 900), (430, 780), (420, 680), (520, 820), (640, 1000),
               (720, 1250), (760, 1550), (730, 1800), (690, 2050)]
        C = catmull(pts, step=4)
        d = np.diff(C, axis=0)
        s = np.concatenate([[0], np.cumsum(np.hypot(d[:, 0], d[:, 1]))])
        L, step = s[-1], 46
        segs = []
        for a in np.arange(0, L - step, step):
            i0, i1 = np.searchsorted(s, a), np.searchsorted(s, a + step * 0.62)
            segs.append((tuple(C[i0]), tuple(C[min(i1, len(C) - 1)])))
        _SEGS = segs
    return _SEGS


# ---------------- actors ----------------
def conv(keys, dur):
    out = []
    for k in keys:
        out.append((k[0] * dur,) + tuple(k[1:]))
    return out


def draw_actor(canvas, a, t, Mmid, dur):
    k = a["k"]
    tr = {key: (conv(v, dur) if isinstance(v, list) else v) for key, v in a.items()}
    flip = tr.get("flip", False)
    if isinstance(flip, list):
        flip = pick(flip, t, False)
    M = Mmid @ T(a["x"], a["y"]) @ S(a["s"] * (-1 if flip else 1), a["s"])
    tr.setdefault("_store", a.setdefault("_store", {}))
    if k in ("tito", "mari", "jed"):
        if "_parts" in a:
            tr["_parts"] = a["_parts"]
        rig.DRAWERS[k](canvas, M, t, tr, seed=hash(k) % 97)
        a["_parts"] = tr["_parts"]
    elif k in ("tech", "chupa", "coyote", "sheep", "deadsheep", "goat", "witness", "cage"):
        rig.DRAWERS[k](canvas, M, t, tr, seed=a.get("seed", 0))
    elif k == "hand":
        P = rig.tito_parts() if "_tp" not in a else a["_tp"]
        a["_tp"] = P
        img, piv = P[a["kind"]]
        g = lambda key, d=0.0: track(tr.get(key, []), t, d)
        Mh = M @ T(g("dx"), g("dy")) @ R(g("rot") + math.sin(t * 11) * 5 * a.get("tremble", 0)) @ T(-piv[0], -piv[1])
        draw(canvas, img, Mh)
    elif k == "pin":
        img, _ = rig.part(("pin",), pin_part)
        draw(canvas, img, M @ T(0, track(tr.get("dy", []), t, 0)))
    elif k == "vial":
        img, piv = rig.part(("vial",), rig.vial_part)
        draw(canvas, img, M @ R(track(tr.get("rot", []), t, 0)) @ T(-piv[0], -piv[1]))
    elif k == "flash":
        a0, a1 = a["on"]
        if a0 * dur <= t <= a1 * dur:
            img, _ = rig.part(("flash",), lambda: cast.Part(
                '<circle cx="0" cy="0" r="120" fill="#ffe7a8" fill-opacity="0.45"/>' + glint(0, 0, 90, "#fff6d8"), (-130, -130, 130, 130), (0, 0)))
            draw(canvas, img, M)
    elif k == "seats":
        img, _ = rig.part(("seats",), lambda: rig.seat_row(900))
        draw(canvas, img, M)


# ---------------- finish ----------------
class Finish:
    def __init__(self):
        r = np.random.default_rng(7)
        small = ndi.gaussian_filter(r.standard_normal((300, 180)).astype(np.float32), 6)
        small /= small.std() + 1e-6
        self.mottle = ndi.zoom(small, (2400 / 300, 1400 / 180), order=1)
        yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
        rr = ((xx - OW / 2) / (OW / 2)) ** 2 * 0.6 + ((yy - OH / 2) / (OH / 2)) ** 2 * 0.5
        self.vig = (1 - 0.24 * np.clip(rr, 0, 1.4)).astype(np.float32)[..., None]
        self.grain = [r.normal(0, 0.016, (OH, OW)).astype(np.float32) for _ in range(6)]
        self.lift = np.array([0.08, 0.045, 0.03], np.float32)

    def __call__(self, rgb, fi):
        x = rgb.astype(np.float32) / 255
        x = ndi.gaussian_filter(x, (0.65, 0.65, 0))                     # soften ink ~1px
        x = x + 0.6 * (x - ndi.gaussian_filter(x, (2.5, 2.5, 0)))        # unsharp r5 60% -> pale rim
        Y = x @ np.array([0.299, 0.587, 0.114], np.float32)
        cb, cr = x[..., 2] - Y, x[..., 0] - Y
        cb, cr = ndi.gaussian_filter(cb, 1.8), ndi.gaussian_filter(cr, 1.8)  # chroma softer than luma
        x = np.stack([Y + cr, Y - (0.299 * cr + 0.114 * cb) / 0.587, Y + cb], -1)
        x[..., 0] = np.roll(x[..., 0], 1, axis=1)                         # ~2px channel offset
        x[..., 2] = np.roll(x[..., 2], -1, axis=1)
        oy, ox = int(200 + 120 * math.sin(fi / 140)), int(100 + 80 * math.cos(fi / 170))
        x *= (1 + 0.035 * self.mottle[oy:oy + OH, ox:ox + OW])[..., None]  # drifting mottling
        lum = x.mean(-1)
        hi = np.clip(lum - 0.72, 0, 1)
        small = ndi.gaussian_filter(hi[::4, ::4], 7)
        bloom = ndi.zoom(small, 4, order=1)[:OH, :OW]
        x += 0.35 * bloom[..., None] * np.array([1.0, 0.92, 0.8], np.float32)  # warm bloom
        x *= np.array([1.035, 1.0, 0.94], np.float32)                       # warmth
        x = self.lift + x * (1 - self.lift)                                  # lifted deep-brown blacks
        x *= self.vig
        x += self.grain[fi % 6][..., None]  # luminance-only grain
        return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


class Captions:
    def __init__(self):
        self.cache = {}

    def font_for(self, text):
        if text not in self.cache:
            size = 104
            while True:
                f = ImageFont.truetype(FONT, size)
                w = f.getbbox(text, stroke_width=10)[2]
                if w <= 960 or size < 60:
                    break
                size -= 4
            self.cache[text] = f
        return self.cache[text]

    def __call__(self, im, text, age):
        d = ImageDraw.Draw(im)
        f = self.font_for(text)
        dim = age < 3
        fill = (128, 113, 13) if dim else (255, 226, 26)
        stroke_c = (20, 9, 6) if not dim else (16, 8, 5)
        d.text((OW // 2, 1590), text, font=f, fill=fill, anchor="mm", stroke_width=10, stroke_fill=stroke_c)
        return im


# ---------------- frame ----------------
def radial_blur(img, k):
    """zoom-whip blur: average of scaled copies about the centre."""
    acc = np.asarray(img, np.float32)
    n = 5
    for i in range(1, n):
        s = 1 + 0.03 * k * i
        w, h = int(OW * s), int(OH * s)
        z = img.resize((w, h), Image.BILINEAR).crop(((w - OW) // 2, (h - OH) // 2, (w - OW) // 2 + OW, (h - OH) // 2 + OH))
        acc += np.asarray(z, np.float32)
    return Image.fromarray((acc / n).astype(np.uint8))


def render_frame(si, j, n, fin, caps_fn, captions, global_f):
    shot = SHOTS[si]
    dur = n / FPS
    shot["_dur"] = dur
    t = j / FPS
    u = j / max(n - 1, 1)
    c = list(cam_at(shot["cam"], u))
    c0 = shot["cam"][0][1:]
    # whip transitions
    nxt = SHOTS[si + 1] if si + 1 < len(SHOTS) else None
    wk, wtype, wdir = 0.0, None, 1
    if nxt and nxt["tin"] != "none" and j >= n - TR:
        wk, wtype, wdir = (j - (n - TR) + 1) / TR, nxt["tin"], 1
    elif shot["tin"] != "none" and j < TR and si > 0:
        wk, wtype, wdir = (TR - j) / TR, shot["tin"], -1
    if wtype == "blur":
        c[0] += wdir * (wk ** 2) * 260 / c[2]
    elif wtype == "zoom":
        c[2] *= 1 + 0.3 * wk ** 2 * (1 if wdir > 0 else 0.6)
    Mcam = {k: layer_cam(c, c0, f) for k, f in DEPTH.items()}
    L = rig.set_layers(shot["set"])
    canvas = Image.new("RGBA", (OW, OH), (20, 12, 10, 255))
    for k in ("sky", "back", "mid"):
        if L[k] is not None:
            draw(canvas, L[k], Mcam[k])
        if k == "sky":
            for amb in shot["amb"]:
                if amb in ("bats", "birds", "clouds"):
                    ambient(canvas, amb, t, Mcam, shot, u)
        if k == "back":
            for amb in shot["amb"]:
                if amb in ("shutters", "path", "flicker"):
                    ambient(canvas, amb, t, Mcam, shot, u)
    if shot.get("dof"):
        arr = np.asarray(canvas)
        sm = Image.fromarray(arr).resize((OW // 2, OH // 2), Image.BILINEAR)
        sm = np.asarray(sm).astype(np.float32)
        sm = ndi.gaussian_filter(sm, (shot["dof"] / 2, shot["dof"] / 2, 0))
        canvas = Image.fromarray(np.clip(sm, 0, 255).astype(np.uint8)).resize((OW, OH), Image.BILINEAR)
    for amb in shot["amb"]:
        if amb in ("fireflies", "moths", "waves", "beam"):
            ambient(canvas, amb, t, Mcam, shot, u)
    for a in shot["actors"]:
        draw_actor(canvas, a, t, Mcam["mid"], dur)
    if "motes" in shot["amb"]:
        ambient(canvas, "motes", t, Mcam, shot, u)
    if L["fore"] is not None:
        sway = T(0, sets.H) @ np.array([[1, 0.012 * math.sin(t * 1.6), 0], [0, 1, 0], [0, 0, 1]]) @ T(0, -sets.H)
        draw(canvas, L["fore"], Mcam["fore"] @ sway)
    rgb = canvas.convert("RGB")
    if wtype == "blur" and wk > 0:
        a = np.asarray(rgb).astype(np.float32)
        a = ndi.uniform_filter1d(a, size=max(3, int(150 * wk)), axis=1)
        rgb = Image.fromarray(a.astype(np.uint8))
    elif wtype == "zoom" and wk > 0:
        rgb = radial_blur(rgb, wk * 2.2)
    out = Image.fromarray(fin(np.asarray(rgb), global_f))
    cap = caps_fn(global_f)
    if cap:
        captions(out, cap[0], cap[1])
    return out


def caption_lookup(caps):
    def f(gf):
        for a, b, txt in caps:
            if a <= gf < b:
                return txt, gf - a
        return None
    return f


_W = {}


def _worker_init():
    _W["fin"] = Finish()
    _W["cap"] = Captions()
    frames, caps = timeline()
    _W["frames"], _W["capf"] = frames, caption_lookup(caps)


def render_shot(si):
    if not _W:
        _worker_init()
    a, b = _W["frames"][si]
    n = b - a
    path = os.path.join(OUT, "shots", f"shot_{si + 1:02d}.mp4")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path + ".done"):
        return path
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for j in range(n):
        im = render_frame(si, j, n, _W["fin"], _W["capf"], _W["cap"], a + j)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    open(path + ".done", "w").close()
    return path


def still(si, frac=0.55):
    if not _W:
        _worker_init()
    a, b = _W["frames"][si]
    n = b - a
    j = min(max(int(n * frac), TR), n - TR - 1)
    return render_frame(si, j, n, _W["fin"], _W["capf"], _W["cap"], a + j)


def contact_sheet(path, fracs=None):
    from multiprocessing import Pool
    with Pool(4, initializer=_worker_init) as pool:
        ims = pool.map(still, range(len(SHOTS)))
    cols, tw, th = 6, 300, 533
    rows = math.ceil(len(ims) / cols)
    sheet = Image.new("RGB", (cols * (tw + 16) + 16, rows * (th + 70) + 16), (236, 222, 192))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT, 40)
    for i, im in enumerate(ims):
        x, y = 16 + (i % cols) * (tw + 16), 16 + (i // cols) * (th + 70)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 54))
        d.text((x, y + 2), f"{i + 1:02d}", font=f, fill=(23, 11, 8))
    sheet.save(path, quality=90)
    os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
    for i, im in enumerate(ims):
        im.save(os.path.join(OUT, "stills", f"still_{i + 1:02d}.png"))


def render_all(final):
    from multiprocessing import Pool
    with Pool(4, initializer=_worker_init) as pool:
        paths = pool.map(render_shot, range(len(SHOTS)), chunksize=1)
    lst = os.path.join(OUT, "shots", "list.txt")
    with open(lst, "w") as fh:
        for pth in paths:
            fh.write(f"file '{os.path.abspath(pth)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", final], check=True)
    return final


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "still":
        _worker_init()
        still(int(sys.argv[2]) - 1, float(sys.argv[4]) if len(sys.argv) > 4 else 0.55).save(sys.argv[3])
    elif cmd == "sheet":
        contact_sheet(sys.argv[2])
    elif cmd == "video":
        render_all(sys.argv[2])
