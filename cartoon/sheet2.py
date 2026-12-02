"""Design sheet for story 2."""
import sys
sys.path.insert(0, "/home/user/videoedition/cartoon")
from PIL import Image, ImageDraw, ImageFont
from ink import raster, INK, FINE, LILAC
import people as P
import sets2
import sets
import rig
from rig import T, S

FONT = "/home/user/videoedition/cartoon/assets/baloo-2-latin-800-normal.woff"
f_big, f_mid, f_sm = (ImageFont.truetype(FONT, s) for s in (64, 34, 24))
TX = (23, 11, 8)


def rp(p, s):
    x0, y0, x1, y1 = p.bbox
    return raster(p.svg, x0, y0, x1, y1, s, p.defs)


def full(who, head=None, s=0.5, w=560, h=880, expr="neutral", pose=None):
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    a = {"_parts": rig.person_parts(who, head), "expr": [(0, expr)]}
    a.update(pose or {})
    G = a["_parts"]["_geom"]
    rig.draw_person(c, T(w / 2, h - 40 - G["leg"] * s) @ S(s), 0.5, a)
    return c


def thumb(name, s=0.1):
    L = sets.SETS[name]()
    im = Image.new("RGBA", (int(sets.W * s), int(sets.H * s)), (0, 0, 0, 255))
    for k in ("sky", "back", "mid", "fore"):
        svg, defs = L[k]
        if svg:
            im.alpha_composite(raster(svg, 0, 0, sets.W, sets.H, s, defs))
    return im


def main(out):
    Wd = 2600
    sh = Image.new("RGBA", (Wd, 10000), (236, 222, 192, 255))
    d = ImageDraw.Draw(sh)
    d.text((60, 30), "CÓMO 22 HUÉRFANOS LLEVARON UNA VACUNA — hoja de diseño", font=f_big, fill=TX)
    x = 60
    for n, c in [("ULTRAMAR", P.BLUE), ("PIEL", P.SKIN), ("CREMA", P.PALE), ("ESMERALDA", P.TEAL), ("AZAFRÁN", P.GOLD)]:
        d.rounded_rectangle((x, 130, x + 250, 250), 18, fill=c, outline=TX, width=4)
        d.text((x, 258), f"{n} {c}", font=f_sm, fill=TX)
        x += 280
    for n, c in [("sombra piel", P.SKIN_SH), ("luz piel", P.SKIN_LT), ("ojo", LILAC), ("tinta", INK), ("tinta fina", FINE)]:
        d.rounded_rectangle((x, 160, x + 110, 240), 14, fill=c, outline=TX, width=3)
        d.text((x, 258), n, font=f_sm, fill=TX)
        x += 135
    y = 320
    rows = [
        ("salk", None, "JONAS SALK — flaco, frente alta, gafas redondas, bata con bolígrafos", 0.5),
        ("reed", None, "WALTER REED — robusto, bigote de morsa, sombrero de campaña, medallas", 0.5),
        ("lazear", None, "JESSE LAZEAR — joven y delgado, tirantes esmeralda, bigote fino", 0.5),
        ("noguchi", None, "HIDEYO NOGUCHI — bajito, traje de lino, chaleco y cadena de reloj", 0.55),
        ("seppala", None, "LEONHARD SEPPALA — enjuto, parka esmeralda con capucha de piel y franjas", 0.55),
        ("balmis", None, "FRANCISCO BALMIS — enorme, peluca empolvada, casaca ultramar con brocado", 0.45),
        ("zendal", None, "ISABEL ZENDAL — larga y delgada, cofia de encaje, chal de cuadros, falda floreada", 0.5),
        ("kid", "kid0", "LOS 22 HUÉRFANOS — cabezas grandes, cuello marinero, 4 variantes de pelo", 0.62),
    ]
    for who, hs, label, s in rows:
        d.text((60, y), label, font=f_mid, fill=TX)
        sh.alpha_composite(full(who, hs, s * 1.18, expr="neutral"), (20, y + 30))
        spec = P.SPECS[hs or who]
        for i, n in enumerate(["blink", "anger", "joy", "shock", "fear", "grief"]):
            im = rp(P.head(spec, n, seed=sum(map(ord, hs or who))), 0.7)
            sh.alpha_composite(im, (600 + i * 330, y + 60))
        y += 900
        if who == "kid":
            for i in range(1, 4):
                sh.alpha_composite(rp(P.head(P.SPECS[f"kid{i}"], ["joy", "neutral", "fear"][i - 1], seed=i * 31), 0.55), (560 + (i - 1) * 330, y - 300))
    d.text((60, y), "TOGO y perros · mosquito · jeringa · suero · familia Salk (siluetas) · cartela de cuenta atrás", font=f_mid, fill=TX)
    sh.alpha_composite(rp(P.husky(1, "stand", "neutral"), 0.75), (40, y + 60))
    sh.alpha_composite(rp(P.husky(1, "run", "joy", frame=1), 0.75), (520, y + 60))
    sh.alpha_composite(rp(P.husky(2, "run", "neutral", lead=False, frame=3), 0.6), (1000, y + 90))
    sh.alpha_composite(rp(P.mosquito(1), 1.0), (1420, y + 80))
    sh.alpha_composite(rp(P.syringe(1), 1.0), (1780, y + 40))
    sh.alpha_composite(rp(P.serum_box(1), 1.0), (1900, y + 160))
    sh.alpha_composite(rp(P.silhouette_family(1), 0.6), (2150, y + 20))
    sh.alpha_composite(rp(P.number_card(5), 0.5), (1450, y + 260))
    sh.alpha_composite(rp(P.number_card(1), 0.5), (1760, y + 260))
    y += 620
    d.text((60, y), "DECORADOS (cielo / fondo / medio / primer plano)", font=f_mid, fill=TX)
    for i, n in enumerate(["mar", "orfanato", "cocina", "cuba", "africa", "alaska", "nome", "mapa2", "telon"]):
        im = thumb(n, 0.106)
        xx = 60 + i * 280
        sh.alpha_composite(im, (xx, y + 60))
        d.text((xx, y + 66 + im.height), n, font=f_sm, fill=TX)
    sh = sh.crop((0, 0, Wd, y + 60 + int(sets.H * 0.106) + 60))
    sh.convert("RGB").save(out, quality=90)


if __name__ == "__main__":
    main(sys.argv[1])
