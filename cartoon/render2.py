"""Story 2 renderer: reuses the story-1 engine (camera, finish, captions, whips) with new actors, ambience, SFX + audio mux."""
import sys
import os
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
from rig import T, R, S, draw, track, pick, part
import sets
import sets2
import people as PP
import cast
import render as R1
from render import cam_at, layer_cam, Finish, Captions, radial_blur, hashf, OW, OH, DEPTH, TR, FONT
from ink import stroke, blob, shape, contour, ellipse_pts, glint, dot, fine, fur, wood, INK, FINE
import shots2
from shots2 import SHOTS, FPS, timeline
import sfx

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "vacunas")
PEOPLE = set(PP.OUTFITS) | {"kid"}


# ---------------- props ----------------
def P_deck():
    out = [shape([(-800, 0), (800, 0), (820, 700), (-820, 700)], "#9a5a32", 1, 4.4)]
    out.append(wood(-800, 0, 800, 700, 2, plank=70))
    out.append(blob([(-800, 0), (800, 0), (800, 40), (-800, 40)], "#5a2a18", 3, 0.4))
    out.append(shape([(-800, -260), (800, -260), (800, -220), (-800, -220)], "#7d3a22", 4, 3.6))
    for k in range(17):
        x = -780 + k * 100
        out.append(shape([(x - 9, -220), (x + 9, -220), (x + 9, 0), (x - 9, 0)], "#7d3a22", 5 + k, 2.6))
    out.append(glint(300, -250, 10))
    return cast.Part("".join(out), (-840, -280, 840, 720), (0, 0))


def P_flask():
    out = [shape([(-30, -120), (30, -120), (34, -60), (80, 40), (60, 90), (-60, 90), (-80, 40), (-34, -60)], "#dff1ff", 1, 3.6)]
    out.append(blob([(-70, 40), (70, 40), (58, 86), (-58, 86)], PP.GOLD, 2, 0.3, opacity=0.9))
    out.append(shape([(-26, -150), (26, -150), (26, -118), (-26, -118)], "#9a5a32", 3, 2.6))
    out.append(glint(-30, 0, 14))
    out.append(stroke([(-50, 30), (-20, -80)], 4, 4, col="#ffffff", opacity=0.7))
    return cast.Part("".join(out), (-100, -170, 100, 110), (0, 0))


def P_beret():
    b = ellipse_pts(0, 0, 90, 30, 14)
    out = shape(b, PP.BLUE, 1, 3.6) + fur(b, 30, 2, direction=0.1, length=7, w=1.2, col=PP.PALE, opacity=0.35)
    out += stroke([(0, -28), (4, -46)], 7, 3, col=PP.BLUE_D, taper=(0, 0.4))
    return cast.Part(out, (-110, -60, 110, 40), (0, 0))


def P_pen():
    out = shape([(-90, -6), (70, -6), (90, 0), (70, 6), (-90, 6)], "#2a1410", 1, 2.4) + glint(84, 0, 6)
    out += shape([(-60, -12), (-40, -12), (-40, 12), (-60, 12)], PP.GOLD, 2, 2.0)
    return cast.Part(out, (-100, -20, 100, 20), (0, 0))


def P_glow():
    return cast.Part('<circle cx="0" cy="0" r="46" fill="#ffd27a" fill-opacity="0.35"/><circle cx="0" cy="0" r="24" fill="#ffb35a" fill-opacity="0.5"/>'
                     + blob(ellipse_pts(0, 0, 12, 10, 9), "#d83a2e", 1, 0.3) + glint(-4, -4, 7), (-50, -50, 50, 50), (0, 0))


def P_flake():
    return cast.Part(stroke([(-10, -3), (10, 3)], 4, 1, col="#ffffff", opacity=0.9), (-14, -8, 14, 8), (0, 0))


def P_crack(seed):
    from ink import crack
    return cast.Part(crack(0, 0, seed, 220, 0.2, 3, 3.0, col="#3a5aa8"), (-260, -260, 260, 260), (0, 0))


PROPS = {"syringe": lambda: part(("syringe_h",), lambda: PP.syringe(5)),
         "flask": lambda: part(("flask",), P_flask)}


# ---------------- actors ----------------
def conv(keys, dur):
    return [(k[0] * dur,) + tuple(k[1:]) for k in keys]


def draw_actor(canvas, a, t, Mmid, dur, u):
    k = a["k"]
    tr = {key: (conv(v, dur) if isinstance(v, list) else v) for key, v in a.items()}
    g = lambda key, d=0.0: track(tr.get(key, []), t, d)
    flip = tr.get("flip", False)
    if isinstance(flip, list):
        flip = pick(flip, t, False)
    M = Mmid @ T(a["x"], a["y"]) @ S(a["s"] * (-1 if flip else 1), a["s"])
    if k in PEOPLE:
        if "_parts" not in a:
            a["_parts"] = rig.person_parts(k, a.get("head"))
        tr["_parts"] = a["_parts"]
        tr["expr"] = tr.get("expr") or [(0, "neutral")]
        for sd in ("L", "R"):
            pk = a.get("hold" + sd)
            if pk:
                tr["prop" + sd] = dict(part=PROPS[pk[0]](), at=pk[1], rot=pk[2], s=pk[3] if len(pk) > 3 else 1.0)
        rig.draw_person(canvas, M @ T(g("dx"), 0), t, tr, seed=sum(map(ord, a.get("head") or k)) % 13 + int(a["x"]) % 7)
        return
    Mx = M @ T(g("dx"), g("dy")) @ R(g("rot")) @ S(1 + g("sx"), 1 + g("sy"))
    op = a.get("opacity", 1.0) * (1 - g("fade"))
    if k == "card":
        img, piv = part(("card", a["n"]), lambda: PP.number_card(a["n"], seed=a["n"] * 11))
        draw(canvas, img, Mx, op)
    elif k == "deck":
        draw(canvas, part(("deck",), P_deck)[0], Mx)
    elif k == "flask":
        draw(canvas, part(("flask",), P_flask)[0], Mx @ R(math.sin(t * 3) * 4))
    elif k == "beret":
        draw(canvas, part(("beret",), P_beret)[0], Mx)
    elif k == "pen":
        draw(canvas, part(("pen",), P_pen)[0], Mx)
    elif k == "syringe":
        draw(canvas, part(("syringe",), lambda: PP.syringe(5))[0], Mx)
    elif k == "family":
        draw(canvas, part(("family",), lambda: PP.silhouette_family(3))[0], Mx @ S(1, 1 + 0.01 * math.sin(t * 2)), op)
    elif k == "cot":
        draw(canvas, part(("cot",), lambda: cast.Part(sets2.cot_net(), (-300, -500, 300, 140), (0, 0)))[0], Mx)
    elif k == "sled":
        draw(canvas, part(("sled",), lambda: cast.Part(sets2.sled(), (-300, -240, 320, 60), (0, 0)))[0], Mx @ T(0, 3 * math.sin(t * 17)))
    elif k == "hand":
        P = a.setdefault("_hp", rig.person_parts(a["who"]))
        img, piv = P[a["kind"]]
        draw(canvas, img, Mx @ R(math.sin(t * 11) * 4 * a.get("tremble", 0)) @ T(-piv[0], -piv[1]))
    elif k == "mosquito":
        f = int(t * 24) % 2
        img, _ = part(("mosq", f), lambda f=f: PP.mosquito(1, f))
        draw(canvas, img, Mx @ T(math.sin(t * 7) * 6, math.cos(t * 9) * 5))
    elif k == "swarm":
        for i in range(a["n"]):
            ang = t * (1.6 + 0.3 * (i % 3)) * (1 if i % 2 else -1) + i * 2.1
            rr = a["r"] * (0.5 + 0.5 * hashf(i, 3))
            f = int(t * 24 + i) % 2
            img, _ = part(("mosq", f), lambda f=f: PP.mosquito(1, f))
            draw(canvas, img, Mx @ T(math.cos(ang) * rr, math.sin(ang * 1.3) * rr * 0.6) @ S(0.45 * (1 if math.cos(ang) > 0 else -1), 0.45))
    elif k == "husky":
        run = a.get("run")
        fr = (int(t * 12) + a.get("phase", 0)) % 4 if run else 0
        nm = a.get("expr", "joy" if run else "neutral")
        img, piv = part(("husky", a.get("seed", 0), bool(a.get("lead")), fr, nm),
                        lambda: PP.husky(a.get("seed", 0), "run" if run else "stand", nm, lead=bool(a.get("lead")), frame=fr))
        bob = abs(math.sin(t * 12 * math.pi / 2)) * 10 if run else math.sin(t * 3) * 2
        draw(canvas, img, Mx @ T(0, -bob) @ T(-piv[0], -piv[1]))
    elif k == "pox":
        if t >= a["on"] * dur:
            # elbow of the raised right arm of a kid (shoulder (80,-190), arm rotated -60deg)
            pulse = 1 + 0.15 * math.sin(t * 9)
            draw(canvas, part(("glow",), P_glow)[0], M @ T(80 + 75, -245 + 40) @ S(pulse))
    elif k == "hop":
        n, dx = a["n"], a["step"]
        seg = u * (n - 1)
        i = min(int(seg), n - 2)
        f = seg - i
        x = i * dx + f * dx
        y = -150 - math.sin(math.pi * f) * 160
        draw(canvas, part(("glow",), P_glow)[0], M @ T(x / 1, y) @ S(1.4 + 0.2 * math.sin(t * 10)))


# ---------------- ambience ----------------
_FLAKES = None


def ambient(canvas, kind, t, Mcam, shot, u):
    if kind in ("bats", "birds", "clouds", "motes"):
        R1.ambient(canvas, kind, t, Mcam, shot, u)
    elif kind == "snow":
        for i in range(70):
            x = (hashf(i, 1) * 1700 - t * 420 * (0.6 + hashf(i, 2))) % 1700 - 100
            y = (hashf(i, 3) * 2600 + t * 160 * (0.5 + hashf(i, 4))) % 2600
            draw(canvas, part(("flake",), P_flake)[0], Mcam["fore"] @ T(x, y) @ S(1 + hashf(i, 5) * 1.5), 0.7)
    elif kind == "kick":
        for i in range(14):
            ph = (t * 2.2 + hashf(i, 1)) % 1
            x = 300 + hashf(i, 2) * 900 - ph * 300
            y = 2000 - math.sin(ph * math.pi) * 120
            draw(canvas, part(("flake",), P_flake)[0], Mcam["mid"] @ T(x, y) @ S(2.2), 1 - ph)
    elif kind == "spray":
        for i in range(10):
            ph = (t * 0.9 + hashf(i, 7)) % 1
            x = hashf(i, 8) * 1500
            y = 2150 - math.sin(ph * math.pi) * 180
            draw(canvas, part(("mote", 2), lambda: rig.mote(2))[0], Mcam["fore"] @ T(x, y) @ S(2.0), 1 - ph)
    elif kind == "spot":
        pass
    elif kind == "fan":
        f = int(t * 20) % 6
        img, _ = part(("fan", f), lambda f=f: cast.Part(sets2.fan_part(f), (-280, -320, 280, 90), (0, 0)))
        draw(canvas, img, Mcam["back"] @ T(760, 330))
    elif kind == "bell":
        img, _ = part(("bellswing",), lambda: cast.Part(shape([(-30, 0), (30, 0), (42, 80), (-42, 80)], PP.GOLD, 1, 3.4) + glint(-12, 20, 10),
                                                       (-60, -10, 60, 100), (0, 0)))
        draw(canvas, img, Mcam["back"] @ T(1240, 600) @ R(math.sin(t * 4) * 24))
    elif kind == "flag":
        img, _ = part(("flagc", int(t * 8) % 3), lambda f=int(t * 8) % 3: cast.Part(
            shape([(0, 0), (150, 10 + f * 8), (160, 60), (0, 80)], PP.TEAL, 10 + f, 3) + blob([(0, 28), (150, 34 + f * 6), (155, 52), (0, 52)], PP.PALE, 20 + f, 0.3),
            (-10, -10, 180, 100), (0, 0)))
        draw(canvas, img, Mcam["mid"] @ T(764, 990))
    elif kind == "aurora":
        pass
    elif kind == "ice":
        for i in range(3):
            if u > 0.2 + i * 0.25:
                draw(canvas, part(("icecrack", i), lambda i=i: P_crack(70 + i))[0], Mcam["mid"] @ T(300 + i * 380, 2120 + (i % 2) * 60))
    elif kind in ("path2", "path_ak"):
        route = sets2.ROUTE if kind == "path2" else sets2.ROUTE_AK
        segs = route_segments(kind, route)
        p0, p1 = shot.get("path", (0, 1))
        prog = p0 + (p1 - p0) * rig.smooth(min(u * 1.15, 1))
        n = int(len(segs) * prog)
        for i in range(n):
            img, _ = part(("dash", kind, i), lambda i=i: rig.map_dash(i, *segs[i]))
            draw(canvas, img, Mcam["back"])
        if 0 < n:
            img, _ = part(("ship_pin",), lambda: cast.Part(shape(ellipse_pts(0, 0, 22, 22, 12), "#d83a2e", 1, 3) + glint(-6, -6, 8), (-30, -30, 30, 30), (0, 0)))
            draw(canvas, img, Mcam["back"] @ T(*segs[n - 1][1]))


_SEGS = {}


def route_segments(key, pts):
    if key not in _SEGS:
        from ink import catmull
        C = catmull(pts, step=4)
        d = np.diff(C, axis=0)
        s = np.concatenate([[0], np.cumsum(np.hypot(d[:, 0], d[:, 1]))])
        segs = []
        for a0 in np.arange(0, s[-1] - 40, 40):
            i0, i1 = np.searchsorted(s, a0), np.searchsorted(s, a0 + 26)
            segs.append((tuple(C[i0]), tuple(C[min(i1, len(C) - 1)])))
        _SEGS[key] = segs
    return _SEGS[key]


# ---------------- frame ----------------
def render_frame(si, j, n, fin, capf, captions, gf):
    shot = SHOTS[si]
    dur = n / FPS
    shot["_dur"] = dur
    t = j / FPS
    u = j / max(n - 1, 1)
    c = list(cam_at(shot["cam"], u))
    c0 = shot["cam"][0][1:]
    if shot.get("roll"):
        c[3] += math.sin(t * 1.4) * shot["roll"]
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
            for amb in shot.get("amb", []):
                if amb in ("birds", "clouds"):
                    ambient(canvas, amb, t, Mcam, shot, u)
        if k == "back":
            for amb in shot.get("amb", []):
                if amb in ("fan", "bell", "path2", "path_ak"):
                    ambient(canvas, amb, t, Mcam, shot, u)
    for amb in shot.get("amb", []):
        if amb in ("flag", "ice"):
            ambient(canvas, amb, t, Mcam, shot, u)
    if shot.get("dof"):
        sm = np.asarray(canvas.resize((OW // 2, OH // 2), Image.BILINEAR)).astype(np.float32)
        sm = ndi.gaussian_filter(sm, (shot["dof"] / 2, shot["dof"] / 2, 0))
        canvas = Image.fromarray(np.clip(sm, 0, 255).astype(np.uint8)).resize((OW, OH), Image.BILINEAR)
    for a in shot["actors"]:
        draw_actor(canvas, a, t, Mcam["mid"], dur, u)
    for amb in shot.get("amb", []):
        if amb in ("motes", "kick"):
            ambient(canvas, amb, t, Mcam, shot, u)
    if L["fore"] is not None:
        sway = T(0, sets.H) @ np.array([[1, 0.012 * math.sin(t * 1.6), 0], [0, 1, 0], [0, 0, 1]]) @ T(0, -sets.H)
        bobm = T(0, 14 * math.sin(t * 1.3)) if shot["set"].startswith("mar") else np.eye(3)
        draw(canvas, L["fore"], Mcam["fore"] @ bobm @ sway)
    for amb in shot.get("amb", []):
        if amb in ("snow", "spray"):
            ambient(canvas, amb, t, Mcam, shot, u)
    rgb = canvas.convert("RGB")
    dim = track([(k[0] * dur, k[1], "ease0.8") for k in shot.get("dim", [])], t, 0.0) if shot.get("dim") else 0
    if dim > 0 or shot.get("dawn"):
        a = np.asarray(rgb).astype(np.float32)
        if dim > 0:
            a = a * (1 - dim) + np.array([30, 20, 60], np.float32) * dim
        if shot.get("dawn"):
            a = a * np.array([1.12, 0.98, 0.86], np.float32) + np.array([18, 6, 0], np.float32)
        rgb = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if wtype == "blur" and wk > 0:
        a = ndi.uniform_filter1d(np.asarray(rgb).astype(np.float32), size=max(3, int(150 * wk)), axis=1)
        rgb = Image.fromarray(a.astype(np.uint8))
    elif wtype == "zoom" and wk > 0:
        rgb = radial_blur(rgb, wk * 2.2)
    out = Image.fromarray(fin(np.asarray(rgb), gf))
    cap = capf(gf)
    if cap:
        captions(out, cap[0], cap[1])
    return out


_W = {}


def _init():
    _W["fin"] = Finish()
    _W["cap"] = Captions()
    frames, caps = timeline()
    _W["frames"] = frames
    _W["capf"] = R1.caption_lookup(caps)


def render_shot(si):
    if not _W:
        _init()
    a, b = _W["frames"][si]
    n = b - a
    path = os.path.join(OUT, "shots", f"shot_{si + 1:02d}.mp4")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path + ".done"):
        return path
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for j in range(n):
        p.stdin.write(render_frame(si, j, n, _W["fin"], _W["capf"], _W["cap"], a + j).tobytes())
    p.stdin.close()
    p.wait()
    open(path + ".done", "w").close()
    return path


def still(si, frac=0.55):
    if not _W:
        _init()
    a, b = _W["frames"][si]
    n = b - a
    j = min(max(int(n * frac), TR), n - TR - 1)
    return render_frame(si, j, n, _W["fin"], _W["capf"], _W["cap"], a + j)


def sfx_events():
    frames, _ = timeline()
    ev = []
    for i, s in enumerate(SHOTS):
        a, b = frames[i]
        st, dur = a / FPS, (b - a) / FPS
        if i > 0 and s["tin"] == "blur":
            ev.append((st, "whoosh"))
        for u, name in s.get("sfx", []):
            ev.append((st + u * dur, name))
    return sorted(ev)


def contact_sheet(path):
    from multiprocessing import Pool
    with Pool(4, initializer=_init) as pool:
        ims = pool.map(still, range(len(SHOTS)))
    cols, tw, th = 8, 280, 498
    rows = math.ceil(len(ims) / cols)
    sheet = Image.new("RGB", (cols * (tw + 14) + 14, rows * (th + 62) + 14), (236, 222, 192))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT, 38)
    for i, im in enumerate(ims):
        x, y = 14 + (i % cols) * (tw + 14), 14 + (i // cols) * (th + 62)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 48))
        d.text((x, y), f"{i + 1:02d}", font=f, fill=(23, 11, 8))
    sheet.save(path, quality=90)


def render_all(final):
    from multiprocessing import Pool
    with Pool(4, initializer=_init) as pool:
        paths = pool.map(render_shot, range(len(SHOTS)), chunksize=1)
    lst = os.path.join(OUT, "shots", "list.txt")
    with open(lst, "w") as fh:
        for pth in paths:
            fh.write(f"file '{os.path.abspath(pth)}'\n")
    silent = os.path.join(OUT, "silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    wav = sfx.mix(sfx_events(), shots2.AUDIO, shots2.TOTAL_S, os.path.join(OUT, "mix.wav"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", final], check=True)
    return final


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "still":
        _init()
        still(int(sys.argv[2]) - 1, float(sys.argv[4]) if len(sys.argv) > 4 else 0.55).save(sys.argv[3])
    elif cmd == "sheet":
        contact_sheet(sys.argv[2])
    elif cmd == "video":
        render_all(sys.argv[2])
    elif cmd == "sfx":
        print(len(sfx_events()), "events")
        sfx.mix(sfx_events(), shots2.AUDIO, shots2.TOTAL_S, sys.argv[2])
