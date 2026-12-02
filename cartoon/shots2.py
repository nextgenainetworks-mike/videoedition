"""Story 2 shot list, locked to the narrator's word timings (Whisper). Shot start = 'at' seconds."""
import json
import os

FPS = 30
AUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "vo", "narracion.mp3")
WORDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "vo", "words.json")
TOTAL_S = 94.35
FIX = {"Lassere": "Lazear", "Jiveyo": "Hideyo", "Noam.": "Nome.", "Sendal,": "Zendal,", "paloma": "picadura", "paloma.": "picadura."}


def A(k, x, y, s, **kw):
    d = dict(k=k, x=x, y=y, s=s)
    d.update(kw)
    return d


def kids_row(x0, y, s, n=4, dx=170, expr=None, start=0):
    heads = ["kid0", "kid1", "kid2", "kid3"]
    out = []
    for i in range(n):
        e = expr or [(0, "neutral"), (0.3 + 0.07 * i, ["joy", "fear", "neutral", "smug"][(i + start) % 4]), (0.7, "blink")]
        out.append(A("kid", x0 + i * dx, y + (i % 2) * 18, s, head=heads[(i + start) % 4], expr=e, hrot=[(0.3 + 0.05 * i, (-1) ** i * 6, "snap")],
                     flip=bool(i % 2)))
    return out


def card_shot(n, at, who=None, whoexpr=None):
    acts = [A("card", 750, 1100, 1.15, n=n, sy=[(0, -0.95, "hold"), (0.06, 0, "snap")], sx=[(0, -0.95, "hold"), (0.06, 0, "snap")],
              rot=[(0, -14, "hold"), (0.06, -3, "snap"), (0.55, 2, "snap")])]
    if who:
        acts[0]["x"] = 750
        acts[0]["dx"] = [(0.0, 0), (0.35, -260, "snap")]
        acts.append(A(who[0], 1060, 1760 if who[0] != "noguchi" else 1640, who[1], expr=whoexpr, head=who[2] if len(who) > 2 else None,
                      dx=[(0, 900, "hold"), (0.35, 0, "snap")], hrot=[(0.35, -8, "snap"), (0.7, 4, "snap")], lean=[(0.35, -4, "snap"), (0.6, 0, "snap")]))
    return dict(at=at, set="telon", tin="zoom", cam=[(0, 750, 1350, 1.0, 0), (1, 750, 1300, 1.12, 1.0)], amb=["motes", "spot"],
                sfx=[(0.0, "whoosh"), (0.06, "hit"), (0.35, "chime")] + ([(0.35, "pop")] if who else []), actors=acts,
                desc=f"CARTELA · número {n} entra de golpe sobre el telón" + (f" · entra {who[0].capitalize()}" if who else ""))


SHOTS = [
    dict(at=0.0, set="mar", tin="none", desc="WIDE · galeón de noche en olas que se mueven · cámara baja de la luna al barco",
         cam=[(0, 980, 700, 0.9, 0), (1, 760, 1380, 1.0, -0.6)], amb=["clouds", "spray"], sfx=[(0, "waves"), (0.4, "creak")], actors=[]),
    dict(at=2.76, set="mar_deck", tin="zoom", dof=6, desc="CLOSE-UP · un huérfano mira la marca viva de la vacuna en su brazo · push-in",
         cam=[(0, 760, 1560, 1.35, 0), (1, 760, 1540, 1.55, 0.6)], amb=["spray"], sfx=[(0.3, "chime")],
         actors=[A("deck", 750, 1900, 1.0),
                 A("kid", 760, 1980, 1.25, head="kid0", expr=[(0, "neutral"), (0.25, "fear"), (0.6, "joy")], upR=[(0.25, True)],
                   armR=[(0, -6), (0.25, -60, "snap")], hrot=[(0.25, 8, "snap")]),
                 A("pox", 760, 1980, 1.25, arm=True, on=0.25)]),
    dict(at=4.68, set="mar_deck", tin="zoom", desc="MEDIUM · Balmis, orgulloso, alza un frasco junto a los niños en la borda · reacción de los niños",
         cam=[(0, 820, 1520, 1.0, 0), (1, 860, 1500, 1.06, -0.5)], amb=["spray"], sfx=[(0.35, "glint")],
         actors=[A("deck", 750, 1900, 1.0), *kids_row(240, 2020, 0.72, 3, 190),
                 A("balmis", 1080, 1880, 0.68, expr=[(0, "neutral"), (0.3, "smug"), (0.7, "joy")], upR=[(0.3, True)], armR=[(0.3, -150, "snap")],
                   handR=[(0.3, "grip")], chuckle=[(0.3, 1, "hold")], holdR=("flask", (0, 120), 180, 0.9))]),
    dict(at=6.6, set="orfanato", tin="blur", desc="WIDE · patio vacío del orfanato, Zendal se hunde de pena junto a la puerta · gorra en el suelo · pull-back",
         cam=[(0, 760, 1500, 1.2, 0), (1, 760, 1450, 1.0, 0)], amb=["birds"], sfx=[(0.1, "bell"), (0.6, "door")],
         actors=[A("zendal", 460, 1760, 0.6, expr=[(0, "neutral"), (0.3, "grief")], sink=[(0.3, 1, "ease1.0")], hy=[(0.3, 14, "ease1.0")]),
                 A("beret", 900, 2000, 0.8, rot=[(0, -20)])]),
    dict(at=8.56, set="telon", tin="blur", desc="TÍTULO · cinco cartelas caen en fila (5 a 1) sobre el telón",
         cam=[(0, 750, 1300, 0.95, 0), (1, 750, 1280, 1.02, 0.6)], amb=["motes", "spot"],
         sfx=[(0.05, "hit"), (0.18, "hit"), (0.31, "hit"), (0.44, "hit"), (0.57, "hit")],
         actors=[A("card", 330 + i * 210, 1150 + (i % 2) * 120, 0.4, n=5 - i, dy=[(0, -1600, "hold"), (0.05 + i * 0.13, 0, "snap")],
                   rot=[(0, 0), (0.05 + i * 0.13, (-1) ** i * 6, "snap")]) for i in range(5)]),
    dict(at=10.88, set="telon", tin="zoom", desc="TÍTULO · las cartelas se ordenan de menor a mayor sacrificio · push hacia el 5",
         cam=[(0, 750, 1300, 1.0, 0), (1, 400, 1180, 1.5, -1)], amb=["motes", "spot"], sfx=[(0.2, "whoosh"), (0.7, "sting")],
         actors=[A("card", 330 + i * 210, 1150 + (i % 2) * 120, 0.4 + 0.03 * (4 - i), n=5 - i, rot=[(0, (-1) ** i * 6), (0.3, 0, "snap")]) for i in range(5)]),
    card_shot(5, 13.38, ("salk", 0.62), [(0, "neutral"), (0.35, "smug"), (0.7, "joy")]),
    dict(at=15.74, set="cocina", tin="blur", desc="MEDIUM · Salk se pincha a sí mismo: miedo, luego aprieta los dientes · push-in",
         cam=[(0, 700, 1500, 1.15, 0), (1, 700, 1450, 1.3, 0.6)], amb=["motes"], sfx=[(0.45, "sting"), (0.45, "pop")],
         actors=[A("salk", 700, 1900, 0.85, expr=[(0, "neutral"), (0.25, "fear"), (0.45, "anger"), (0.75, "smug")],
                   upR=[(0.25, True)], armR=[(0.25, -110, "snap"), (0.45, -95, "snap")], handR=[(0.25, "grip")], armL=[(0.25, 40, "snap")],
                   lean=[(0.45, -3, "snap")], holdR=("syringe", (0, 60), 90, 0.8))]),
    dict(at=19.08, set="cocina", tin="zoom", desc="WIDE · Salk se gira hacia su familia (siluetas a contraluz), jeringa en alto",
         cam=[(0, 800, 1520, 1.08, 0), (1, 800, 1540, 1.15, -0.5)], amb=["motes"], sfx=[(0.3, "whoosh")],
         actors=[A("family", 1150, 2000, 0.95, sy=[(0.3, 0.03, "snap"), (0.5, 0, "snap")]),
                 A("salk", 480, 1900, 0.72, flip=True, expr=[(0, "neutral"), (0.3, "grief"), (0.7, "neutral")], hrot=[(0.3, 10, "snap")],
                   upR=[(0.2, True)], armR=[(0.2, -120, "snap")], handR=[(0.2, "grip")], holdR=("syringe", (0, 60), 90, 0.8))]),
    dict(at=20.8, set="cocina", tin="zoom", dof=7, desc="INSERT · la jeringa y la gradilla de frascos con brillo · push-in",
         cam=[(0, 520, 1380, 1.6, 0), (1, 520, 1360, 1.9, 1.0)], amb=["motes"], sfx=[(0.2, "glint"), (0.6, "drip")],
         actors=[A("syringe", 560, 1300, 1.4, rot=[(0, -10), (0.5, 8, "snap")])]),
    dict(at=23.04, set="cocina", tin="blur", dof=5, desc="CLOSE-UP · Salk teme por su familia; las siluetas detrás, desenfocadas",
         cam=[(0, 760, 1300, 1.25, 0), (1, 760, 1280, 1.4, -0.7)], amb=["motes"], sfx=[(0.1, "heartbeat"), (0.55, "heartbeat")],
         actors=[A("family", 1250, 1950, 0.95, opacity=0.8),
                 A("salk", 700, 1880, 1.15, expr=[(0, "neutral"), (0.2, "fear"), (0.55, "grief"), (0.85, "fear")], sink=[(0.55, 0.6, "ease0.6")],
                   hrot=[(0.2, -6, "snap")])]),
    card_shot(4, 26.02),
    dict(at=28.8, set="cuba", tin="zoom", desc="WIDE · campamento de Cuba · Reed, orgulloso, presenta a los voluntarios; Lazear saluda",
         cam=[(0, 760, 1560, 0.95, 0), (1, 720, 1560, 1.03, 0.5)], amb=["birds", "flag"], sfx=[(0, "jungle"), (0.4, "trumpet")],
         actors=[A("reed", 470, 1820, 0.66, expr=[(0, "neutral"), (0.3, "smug"), (0.7, "joy")], chuckle=[(0.3, 1, "hold")], hrot=[(0.3, -6, "snap")],
                   armR=[(0.3, -95, "snap")], handR=[(0.3, "point")]),
                 A("lazear", 1080, 1800, 0.64, expr=[(0, "neutral"), (0.4, "joy"), (0.8, "smug")], upR=[(0.4, True)], armR=[(0.4, -160, "snap")],
                   handR=[(0.4, "open")], flip=True)]),
    dict(at=31.3, set="cuba", tin="zoom", dof=8, desc="INSERT · un mosquito aterriza en el antebrazo y clava el aguijón · push-in",
         cam=[(0, 760, 1500, 1.6, 0), (1, 770, 1490, 2.0, 1.2)], amb=[], sfx=[(0, "buzz"), (0.55, "sting")],
         actors=[A("hand", 700, 1380, 2.2, who="lazear", kind="handR_open", rot=[(0, -80)], tremble=0.3),
                 A("mosquito", 820, 1480, 1.4, dx=[(0, 500, "hold"), (0.05, 0, "ease0.9")], dy=[(0, -400, "hold"), (0.05, 0, "ease0.9")],
                   rot=[(0.5, 20, "snap")])]),
    dict(at=33.68, set="cuba", tin="zoom", desc="MEDIUM · enjambre alrededor de Lazear junto al catre con mosquitera · miedo, se rasca",
         cam=[(0, 760, 1560, 1.12, 0), (1, 780, 1540, 1.2, -0.8)], amb=["flag"], sfx=[(0, "buzz"), (0.4, "slap"), (0.75, "slap")],
         actors=[A("cot", 1050, 1900, 0.9),
                 A("lazear", 600, 1820, 0.8, expr=[(0, "neutral"), (0.2, "fear"), (0.45, "anger"), (0.7, "fear")], upL=[(0.4, True)],
                   armL=[(0.4, 150, "snap"), (0.55, 20, "snap"), (0.75, 150, "snap")], handL=[(0.4, "splay")], tremble=[(0.2, 1, "hold")]),
                 A("swarm", 640, 1250, 1.0, n=9, r=260)]),
    dict(at=36.8, set="cuba", tin="blur", dof=4, desc="CLOSE-UP · Lazear se apaga de pena; Reed, detrás, baja la cabeza · la luz cae",
         cam=[(0, 720, 1450, 1.25, 0), (1, 720, 1430, 1.38, 0.6)], amb=[], sfx=[(0.2, "sting_low")], dim=[(0.3, 0.0), (1.0, 0.35)],
         actors=[A("reed", 1150, 1840, 0.8, expr=[(0, "neutral"), (0.35, "grief")], sink=[(0.35, 1, "ease1.2")], hy=[(0.35, 12, "ease1.2")]),
                 A("lazear", 600, 1900, 1.05, expr=[(0, "fear"), (0.25, "grief"), (0.6, "blink"), (0.75, "grief")], sink=[(0.25, 1, "ease1.4")],
                   lean=[(0.25, 4, "ease1.4")])]),
    card_shot(3, 39.66, ("noguchi", 0.72), [(0, "neutral"), (0.35, "joy"), (0.7, "smug")]),
    dict(at=42.1, set="africa", tin="zoom", desc="WIDE · laboratorio de Accra, ventilador girando · Noguchi al microscopio, decidido",
         cam=[(0, 760, 1450, 0.95, 0), (1, 800, 1460, 1.03, -0.5)], amb=["fan", "motes"], sfx=[(0, "fan"), (0.3, "glint")],
         actors=[A("noguchi", 850, 1650, 0.78, expr=[(0, "neutral"), (0.35, "anger"), (0.7, "smug")], armR=[(0.35, -70, "snap")], handR=[(0.35, "point")],
                   hrot=[(0.35, 6, "snap")])]),
    dict(at=44.48, set="africa", tin="zoom", dof=5, desc="CLOSE-UP · Noguchi trabaja; un mosquito le pica en el cuello · shock",
         cam=[(0, 860, 1250, 1.4, 0), (1, 860, 1240, 1.55, 0.8)], amb=["motes"], sfx=[(0.1, "buzz"), (0.55, "sting")],
         actors=[A("noguchi", 860, 1650, 1.1, expr=[(0, "neutral"), (0.25, "smug"), (0.55, "shock"), (0.85, "fear")], lean=[(0.55, -6, "snap")],
                   hy=[(0.55, -20, "snap")], armL=[(0.55, 110, "snap")], handL=[(0.55, "splay")]),
                 A("mosquito", 1000, 1100, 0.9, dx=[(0, 400, "hold"), (0.1, 0, "ease0.9")], dy=[(0, -300, "hold"), (0.1, 0, "ease0.9")])]),
    dict(at=47.94, set="africa", tin="blur", dof=3, desc="MEDIUM · Noguchi, con fiebre, se hunde junto a la mesa · la luz se apaga despacio",
         cam=[(0, 760, 1450, 1.1, 0), (1, 760, 1480, 1.2, -0.6)], amb=["fan", "motes"], sfx=[(0.1, "heartbeat"), (0.6, "heartbeat")],
         dim=[(0.2, 0.0), (1.0, 0.4)],
         actors=[A("noguchi", 760, 1700, 0.9, expr=[(0, "fear"), (0.3, "grief"), (0.6, "blink"), (0.8, "grief")], sink=[(0.2, 1, "ease1.5")],
                   lean=[(0.2, 7, "ease1.5")], hy=[(0.2, 20, "ease1.5")])]),
    dict(at=50.28, set="africa", tin="zoom", dof=6, desc="INSERT · cuaderno abierto, placas de Petri y la pluma que rueda · push-in",
         cam=[(0, 560, 1460, 1.7, 0), (1, 570, 1470, 2.0, 1.0)], amb=["motes"], sfx=[(0.3, "drop")], actors=[A("pen", 470, 1450, 1.0, rot=[(0, 0), (0.3, 70, "ease0.6")],
                                                                                                                      dx=[(0.3, 60, "ease0.6")])]),
    card_shot(2, 51.88),
    dict(at=53.08, set="alaska", tin="blur", desc="WIDE · Alaska de noche con aurora boreal y ventisca · grúa bajando",
         cam=[(0, 760, 800, 0.9, 0), (1, 760, 1380, 1.0, 0.4)], amb=["snow", "aurora"], sfx=[(0, "wind"), (0.5, "chime")], actors=[]),
    dict(at=55.62, set="nome", tin="blur", desc="WIDE · Nome al anochecer · un niño enfermo tose, la campana de la iglesia se balancea",
         cam=[(0, 760, 1400, 0.96, 0), (1, 720, 1440, 1.04, -0.5)], amb=["snow", "bell"], sfx=[(0.1, "bell"), (0.5, "cough")],
         actors=[A("kid", 620, 1880, 0.95, head="kid1", expr=[(0, "neutral"), (0.3, "fear"), (0.55, "grief"), (0.8, "fear")], sink=[(0.3, 0.8, "ease0.6")],
                   lean=[(0.5, 6, "snap"), (0.62, 0, "snap")])]),
    dict(at=58.22, set="alaska", tin="blur", desc="WIDE · el tiro de perros cruza a la carrera arrastrando a Seppala · paneo de seguimiento",
         cam=[(0, 500, 1650, 0.98, 0), (1, 1000, 1640, 1.05, 0.6)], amb=["snow"], sfx=[(0, "wind"), (0.25, "bark"), (0.6, "bark"), (0.4, "sled")],
         actors=[*[A("husky", 900 - i * 300, 1980 + (i % 2) * 20, 0.75, run=True, lead=(i == 0), seed=i, dx=[(0, -500), (1, 600, "ease3")]) for i in range(4)],
                 A("sled", -330, 2040, 1.1, dx=[(0, -500), (1, 600, "ease3")]),
                 A("seppala", -400, 1760, 0.7, expr=[(0, "anger"), (0.5, "smug")], dx=[(0, -500), (1, 600, "ease3")], armR=[(0, -60)], handR=[(0, "grip")])]),
    dict(at=61.24, set="mapa_alaska", tin="zoom", desc="INSERT · mapa de Alaska: la línea roja recorre las 674 millas hasta Nome",
         cam=[(0, 600, 1100, 1.1, 0), (1, 900, 1000, 1.3, 1.0)], amb=["path_ak"], sfx=[(0.1, "scribble")], path=(0.0, 1.0), actors=[]),
    dict(at=63.58, set="alaska", tin="zoom", dof=4, desc="CLOSE-UP · patas de los huskies golpeando la nieve, sale polvo de nieve",
         cam=[(0, 760, 1880, 1.7, 0), (1, 780, 1880, 1.9, -1)], amb=["snow", "kick"], sfx=[(0, "sled"), (0.3, "bark")],
         actors=[A("husky", 760, 1920, 1.3, run=True, lead=False, seed=2), A("husky", 340, 1960, 1.3, run=True, lead=False, seed=3, phase=2)]),
    dict(at=64.88, set="alaska", tin="blur", dof=5, desc="CLOSE-UP · Seppala, con escarcha, aprieta los dientes; la caja de suero atada al trineo",
         cam=[(0, 760, 1350, 1.3, 0), (1, 760, 1330, 1.45, 0.8)], amb=["snow"], sfx=[(0, "wind"), (0.6, "chime")],
         actors=[A("sled", 760, 2150, 1.4), A("seppala", 760, 1850, 1.15, expr=[(0, "fear"), (0.3, "anger"), (0.7, "neutral")], heave=[(0.3, 1, "hold")],
                                                   hrot=[(0.3, -5, "snap")])]),
    dict(at=67.52, set="alaska", tin="zoom", desc="CLOSE-UP · Togo a la carrera, lengua fuera, mirada fija · paneo rápido",
         cam=[(0, 820, 1650, 1.35, 0), (1, 860, 1640, 1.5, -1)], amb=["snow", "kick"], sfx=[(0.1, "bark"), (0.5, "whoosh")],
         actors=[A("husky", 760, 1900, 1.6, run=True, lead=True, seed=0, expr="joy")]),
    dict(at=69.94, set="alaska", tin="zoom", desc="WIDE · Togo y Seppala cruzan el hielo que se agrieta bajo el trineo",
         cam=[(0, 760, 1620, 1.0, 0), (1, 760, 1600, 1.1, 0.8)], amb=["snow", "ice"], sfx=[(0.2, "crack"), (0.6, "crack")],
         actors=[A("husky", 900, 1900, 0.65, run=True, lead=True, seed=0, dx=[(0, -200), (1, 200, "ease1.8")]),
                 A("sled", 470, 1950, 0.95, dx=[(0, -200), (1, 200, "ease1.8")]),
                 A("seppala", 400, 1720, 0.62, expr=[(0, "fear"), (0.4, "anger"), (0.75, "joy")], dx=[(0, -200), (1, 200, "ease1.8")],
                   armR=[(0, -60)], handR=[(0, "grip")])]),
    card_shot(1, 71.74),
    dict(at=74.42, set="orfanato", tin="blur", desc="MEDIUM · Balmis en el patio, sin nevera: sostiene el frasco vacío · los niños miran",
         cam=[(0, 760, 1500, 1.0, 0), (1, 760, 1480, 1.08, -0.6)], amb=["birds"], sfx=[(0.3, "glint")],
         actors=[A("balmis", 450, 1760, 0.66, expr=[(0, "neutral"), (0.3, "anger"), (0.65, "smug")], upR=[(0.3, True)], armR=[(0.3, -140, "snap")],
                   handR=[(0.3, "grip")], holdR=("flask", (0, 120), 180, 0.9)),
                 *kids_row(880, 1860, 0.68, 3, 190, start=1)]),
    dict(at=76.3, set="orfanato", tin="zoom", desc="MEDIUM · la vacuna pasa de brazo en brazo: un brillo salta de un niño al siguiente",
         cam=[(0, 600, 1560, 1.1, 0), (1, 900, 1560, 1.1, 0.6)], amb=["birds"], sfx=[(0.1, "chime"), (0.4, "chime"), (0.7, "chime")],
         actors=[*kids_row(260, 1900, 0.72, 5, 230, start=0), A("hop", 260, 1900, 0.72, n=5, step=230)]),
    dict(at=79.2, set="mar_deck", tin="blur", desc="WIDE · cubierta del galeón: los niños en fila con Zendal · el mar se balancea",
         cam=[(0, 760, 1560, 0.96, 0), (1, 760, 1540, 1.04, 0.6)], amb=["spray"], sfx=[(0, "waves"), (0.5, "creak")], roll=1.5,
         actors=[A("deck", 750, 1900, 1.0), *kids_row(160, 2010, 0.66, 4, 180, start=2),
                 A("zendal", 1230, 1820, 0.6, expr=[(0, "neutral"), (0.4, "joy"), (0.8, "smug")], flip=True, hrot=[(0.4, -6, "snap")])]),
    dict(at=81.98, set="mapa2", tin="zoom", desc="INSERT · mapa: la ruta en rojo cruza el Atlántico, América y llega a Asia",
         cam=[(0, 1050, 800, 1.0, 0), (0.5, 700, 1000, 1.0, 0), (1, 500, 1100, 1.1, 1.0)], amb=["path2"], path=(0.0, 1.0),
         sfx=[(0.1, "scribble"), (0.9, "chime")], actors=[]),
    dict(at=84.88, set="orfanato", tin="blur", dof=5, desc="CLOSE-UP · Zendal abraza a un niño, sonríe y luego se le borra la sonrisa",
         cam=[(0, 760, 1350, 1.2, 0), (1, 760, 1330, 1.35, -0.6)], amb=["birds"], sfx=[(0.3, "chime")],
         actors=[A("zendal", 720, 1700, 0.95, expr=[(0, "joy"), (0.4, "smug"), (0.75, "neutral")], armR=[(0, -40)], hrot=[(0.4, 6, "snap")]),
                 A("kid", 1040, 1950, 0.95, head="kid2", flip=True, expr=[(0, "joy"), (0.5, "blink"), (0.6, "joy")])]),
    dict(at=88.04, set="mar_deck", tin="zoom", dof=4, desc="CLOSE-UP · Zendal en la borda mirando atrás, con pena · el barco se aleja",
         cam=[(0, 760, 1350, 1.25, 0), (1, 760, 1360, 1.35, 0.6)], amb=["spray"], sfx=[(0.1, "sting_low")],
         actors=[A("deck", 750, 1900, 1.0), A("zendal", 760, 1820, 1.0, expr=[(0, "neutral"), (0.3, "grief")], sink=[(0.3, 1, "ease0.8")])]),
    dict(at=89.3, set="mar", tin="blur", desc="WIDE · el galeón al amanecer navega hacia el horizonte · grúa subiendo",
         cam=[(0, 760, 1400, 1.0, 0), (1, 900, 1000, 0.92, -0.5)], amb=["spray", "clouds"], sfx=[(0, "waves"), (0.4, "choir")], dawn=True, actors=[]),
    dict(at=91.66, set="orfanato", tin="zoom", desc="WIDE · patio vacío del orfanato · la puerta se cierra, la boina queda en el suelo · última campanada",
         cam=[(0, 760, 1450, 1.0, 0), (1, 760, 1520, 1.12, 0)], amb=["birds"], sfx=[(0.2, "door"), (0.5, "bell")],
         actors=[A("beret", 760, 1980, 0.9, rot=[(0, -20)])]),
]


def load_words():
    w = json.load(open(WORDS))
    out = []
    for x in w:
        t = FIX.get(x["w"], x["w"])
        out.append((x["s"], x["e"], t))
    return out


FUNC = {"en", "sus", "a", "de", "la", "el", "y", "con", "por", "si", "se", "los", "las", "una", "un", "su", "del", "al", "que", "como"}


def chunks():
    """1-3 word caption chunks: break at punctuation/pauses, never end a chunk on a function word."""
    W = load_words()
    res, cur = [], []
    i = 0
    while i < len(W):
        s, e, t = W[i]
        cur.append((s, e, t))
        nxt = W[i + 1][0] if i + 1 < len(W) else None
        chars = sum(len(c[2]) for c in cur)
        brk = t[-1] in ",.?!:" or (nxt is not None and nxt - e > 0.3) or len(cur) == 3 or chars >= 16
        if brk and t[-1] not in ",.?!:" and t.lower() in FUNC and len(cur) > 1:
            cur.pop()          # push trailing function word into the next chunk
            i -= 1
        elif brk and t.lower() in FUNC and len(cur) == 1 and nxt is not None:
            brk = False
        if brk:
            res.append([cur[0][0], cur[-1][1], " ".join(c[2] for c in cur)])
            cur = []
        i += 1
    if cur:
        res.append([cur[0][0], cur[-1][1], " ".join(c[2] for c in cur)])
    for k in range(len(res) - 1):
        res[k][1] = min(res[k + 1][0], res[k][1] + 0.5)
    return res


def timeline():
    frames = []
    for i, s in enumerate(SHOTS):
        a = round(s["at"] * FPS)
        b = round((SHOTS[i + 1]["at"] if i + 1 < len(SHOTS) else TOTAL_S) * FPS)
        frames.append((a, b))
    caps = [(round(s * FPS), round(e * FPS), t) for s, e, t in chunks()]
    return frames, caps
