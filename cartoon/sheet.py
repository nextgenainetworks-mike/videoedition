"""Visual design sheet: cast, expressions, hands, sets, locked palette."""
import sys
sys.path.insert(0, "/home/user/videoedition/cartoon")
from PIL import Image, ImageDraw, ImageFont
from ink import raster, COBALT, SALMON, CREAM, MUSTARD, MOSS, SKIN_SH, SKIN_LT, LILAC, INK, FINE
import cast
import sets

FONT = "/home/user/videoedition/cartoon/assets/baloo-2-latin-800-normal.woff"
f_big = ImageFont.truetype(FONT, 64)
f_mid = ImageFont.truetype(FONT, 36)
f_sm = ImageFont.truetype(FONT, 24)
BG = (236, 222, 192, 255)


def rp(p, s):
    x0, y0, x1, y1 = p.bbox
    return raster(p.svg, x0, y0, x1, y1, s, p.defs)


def assemble_tito(s=0.55, head="neutral"):
    """Full-body Tito assembled from rig parts (same pivots as animation)."""
    from rig import compose_parts
    return compose_parts(cast_tito_layers(head), s)


def cast_tito_layers(head):
    return [
        (cast.tito_arm(False, 301, -1), (-150, -330), 8),
        (cast.tito_hand("open", False, 341, 1), (-150, -30), 0),
        (cast.tito_torso(), (0, 0), 0),
        (cast.tito_head(head), (0, -385), 0),
        (cast.tito_collar(), (0, -395), 0),
        (cast.tito_arm(False, 300, 1), (150, -330), -8),
        (cast.tito_hand("open", True, 340, -1), (150, -30), 0),
    ]


def paste_parts(layers, s, origin, canvas):
    for part, (px, py), rot in layers:
        im = rp(part, s)
        if rot:
            # rotate around the part pivot
            pv = ((part.pivot[0] - part.bbox[0]) * s, (part.pivot[1] - part.bbox[1]) * s)
            im = im.rotate(rot, resample=Image.BICUBIC, center=pv, expand=False)
        x = origin[0] + px * s - (part.pivot[0] - part.bbox[0]) * s
        y = origin[1] + py * s - (part.pivot[1] - part.bbox[1]) * s
        canvas.alpha_composite(im, (int(x), int(y)))


def set_thumb(name, s=0.2):
    L = sets.SETS[name]()
    im = Image.new("RGBA", (int(sets.W * s), int(sets.H * s)), (0, 0, 0, 255))
    for k in ("sky", "back", "mid", "fore"):
        svg, defs = L[k]
        if svg:
            im.alpha_composite(raster(svg, 0, 0, sets.W, sets.H, s, defs))
    return im


def main(out):
    Wd, Hd = 2400, 4300
    sh = Image.new("RGBA", (Wd, Hd), BG)
    d = ImageDraw.Draw(sh)
    d.text((60, 30), "EL CHUPACABRAS — hoja de diseño", font=f_big, fill=(23, 11, 8))
    # palette
    pal = [("COBALTO", COBALT), ("SALMÓN (piel)", SALMON), ("CREMA", CREAM), ("MOSTAZA", MUSTARD), ("MUSGO", MOSS)]
    x = 60
    for n, c in pal:
        d.rounded_rectangle((x, 130, x + 230, 250), 18, fill=c, outline=(23, 11, 8), width=4)
        d.text((x, 258), n + "  " + c, font=f_sm, fill=(23, 11, 8))
        x += 260
    x += 30
    for n, c in [("sombra piel", SKIN_SH), ("luz piel", SKIN_LT), ("blanco ojo", LILAC), ("tinta", INK), ("tinta fina", FINE)]:
        d.rounded_rectangle((x, 160, x + 120, 240), 14, fill=c, outline=(23, 11, 8), width=3)
        d.text((x, 258), n, font=f_sm, fill=(23, 11, 8))
        x += 150
    # --- Don Tito
    y0 = 330
    d.text((60, y0), "DON TITO — enorme. Pava de paja, bigote de morsa pálido, camisa a cuadros", font=f_mid, fill=(23, 11, 8))
    paste_parts(cast_tito_layers("neutral"), 0.62, (300, y0 + 620), sh)
    heads = ["neutral", "blink", "anger", "joy", "smug", "shock", "fear", "grief"]
    labels = ["neutral", "parpadeo", "ira", "alegría", "orgullo", "shock", "miedo", "pena"]
    for i, (hn, lb) in enumerate(zip(heads, labels)):
        im = rp(cast.tito_head(hn), 0.62)
        cx = 600 + (i % 4) * 440
        cy = y0 + 60 + (i // 4) * 380
        sh.alpha_composite(im, (cx, cy))
        d.text((cx + 120, cy + 340), lb, font=f_sm, fill=(23, 11, 8))
    hx = 600
    for kind, lit, side in [("open", True, 1), ("open", False, -1), ("fist", True, 1), ("splay", True, 1), ("point", False, 1), ("grip", True, -1)]:
        im = rp(cast.tito_hand(kind, lit, 340 + hx, side), 1.0)
        sh.alpha_composite(im, (hx, y0 + 830))
        hx += 230
    d.text((600, y0 + 1010), "manos: abierta luz / abierta sombra / puño / abierta tensa / señalar / agarre — anillo de oro", font=f_sm, fill=(23, 11, 8))
    # --- Mari & Jed
    y1 = y0 + 1080
    d.text((60, y1), "DOÑA MARI — bajita, redonda, rulos y pañuelo floreado", font=f_mid, fill=(23, 11, 8))
    paste_parts([(cast.mari_body(), (0, 0), 0), (cast.mari_head("neutral"), (0, -265), 0)], 0.62, (200, y1 + 620), sh)
    for i, hn in enumerate(["blink", "anger", "joy", "shock", "fear"]):
        sh.alpha_composite(rp(cast.mari_head(hn), 0.55), (420 + i * 220, y1 + 80))
    y2 = y1 + 760
    d.text((60, y2), "JED — cazador tejano, alto y flaco, cuello largo, linterna", font=f_mid, fill=(23, 11, 8))
    paste_parts([(cast.jed_arm(761, "rifle"), (-90, -450), 6), (cast.jed_body(), (0, 0), 0), (cast.jed_head("smug"), (0, -560), 0),
                 (cast.jed_arm(), (90, -450), -6)], 0.52, (200, y2 + 600), sh)
    for i, hn in enumerate(["neutral", "blink", "anger", "joy", "shock", "fear"]):
        sh.alpha_composite(rp(cast.jed_head(hn), 0.52), (400 + i * 190, y2 + 80))
    # creature, coyote, extras
    sh.alpha_composite(rp(cast.tech(), 0.6), (1600, y1 + 60))
    d.text((1610, y1 + 400), "técnica de laboratorio (extra)", font=f_sm, fill=(23, 11, 8))
    sh.alpha_composite(rp(cast.witness(), 0.6), (1980, y1 + 60))
    d.text((1950, y1 + 400), "testigo (solo silueta)", font=f_sm, fill=(23, 11, 8))
    y3 = y2 + 720
    d.text((60, y3), "EL CHUPACABRAS (imaginado) · COYOTE CON SARNA (real) · animales", font=f_mid, fill=(23, 11, 8))
    sh.alpha_composite(rp(cast.chupa(), 0.62), (60, y3 + 60))
    sh.alpha_composite(rp(cast.chupa(seed=901, pose="lunge", name="shock"), 0.5), (420, y3 + 90))
    sh.alpha_composite(rp(cast.coyote(), 0.7), (720, y3 + 120))
    sh.alpha_composite(rp(cast.sheep(dead=True), 0.7), (1200, y3 + 360))
    sh.alpha_composite(rp(cast.sheep(), 0.6), (1500, y3 + 160))
    sh.alpha_composite(rp(cast.goat(), 0.7), (1900, y3 + 150))
    # sets
    y4 = y3 + 560
    d.text((60, y4), "DECORADOS (cielo / fondo / medio / primer plano)", font=f_mid, fill=(23, 11, 8))
    names = ["loma", "pueblo", "pueblo_dia", "casa", "mapa", "desierto", "lab", "cine"]
    for i, n in enumerate(names):
        im = set_thumb(n, 0.105)
        x = 60 + i * 290
        sh.alpha_composite(im, (x, y4 + 60))
        d.text((x, y4 + 60 + im.height + 6), n, font=f_sm, fill=(23, 11, 8))
    sh = sh.crop((0, 0, Wd, y4 + 60 + int(sets.H * 0.105) + 60))
    sh.convert("RGB").save(out, quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
