#!/usr/bin/env python3
"""Red Kop : photos « CAN YOU FIND 3 COUNTRIES? » (decision de Zak, 26 dec. 2026, 2 par jour).
Mecanique reprise d'un post CountryEggs (on prend l'idee, jamais l'image) : des tuiles de lettres, 3 pays caches,
les lettres se partagent entre les pays. Le 1er pays est dans l'ordre (facile), les autres sont melanges.
Controles : avec ces lettres, on ne peut former QUE les 3 pays voulus (aucun autre pays de la liste, aucun pays exclu).
python3 photos_lettres.py [n] -> out/lettres/lettres-XX.jpg + liste.json (reponses)"""
import collections, itertools, json, math, os, random, sys
import cairocffi as cairo
import rk
from rk import GOLD, INK, TITLE, WHITE

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "lettres")
W, H = 1080, 1350

PAYS = """BRAZIL INDIA PERU CHILE SPAIN ITALY MALI OMAN CHAD NIGER NIGERIA KENYA GHANA EGYPT JAPAN NEPAL LAOS TOGO
BENIN GABON MALTA QATAR FIJI SUDAN LIBYA TONGA SAMOA CANADA PANAMA MEXICO FRANCE GREECE POLAND NORWAY SWEDEN LATVIA
ANGOLA UGANDA RWANDA MOROCCO ALGERIA TUNISIA SENEGAL GERMANY IRELAND JORDAN KUWAIT BAHRAIN AUSTRIA DENMARK FINLAND
PORTUGAL ARGENTINA COLOMBIA ECUADOR BOLIVIA URUGUAY PARAGUAY JAMAICA HAITI CAMEROON ZAMBIA MALAWI SOMALIA ERITREA
LEBANON MONGOLIA THAILAND VIETNAM AUSTRALIA YEMEN GUINEA LIBERIA NAMIBIA BELGIUM ESTONIA ROMANIA HUNGARY ALBANIA
CROATIA SLOVAKIA SLOVENIA BULGARIA ICELAND MONACO CYPRUS NAURU PALAU TUVALU GAMBIA DJIBOUTI COMOROS ETHIOPIA
BOTSWANA LESOTHO MAURITIUS MALAYSIA INDONESIA BHUTAN BRUNEI GUYANA SURINAME BELIZE GRENADA DOMINICA TANZANIA
UZBEKISTAN ARMENIA GEORGIA MOLDOVA ANDORRA""".split()
# jamais en reponse, et on refuse une grille qui permettrait de les former (robot/config.json pays_exclus)
EXCLUS = "IRAN IRAQ SYRIA AFGHANISTAN RUSSIA BELARUS UKRAINE CHINA TAIWAN CUBA VENEZUELA ISRAEL PALESTINE SERBIA KOSOVO TURKEY TURKIYE PAKISTAN".split()
TOUS = PAYS + EXCLUS


def union(mots):
    c = collections.Counter()
    for m in mots:
        for k, v in collections.Counter(m).items():
            c[k] = max(c[k], v)
    return c


def formables(tuiles):
    return [p for p in TOUS if all(tuiles[k] >= v for k, v in collections.Counter(p).items())]


def chercher(n, taille=10, seed=7, deja=()):
    rnd = random.Random(seed)
    res, vus = [], set(deja)
    cands = [p for p in PAYS if 4 <= len(p) <= 7]
    for _ in range(400000):
        trio = rnd.sample(cands, 3)
        if any(p in vus for p in trio):
            continue
        u = union(trio)
        if sum(u.values()) != taille:
            continue
        f = formables(u)
        if sorted(f) != sorted(trio):
            continue
        trio.sort(key=len, reverse=True)  # le plus long en premier, dans l'ordre
        res.append(trio)
        vus.update(trio)
        if len(res) == n:
            break
    return res


def disposer(trio, seed):
    """Le 1er pays dans l'ordre au debut, le reste des lettres melange."""
    u = union(trio)
    premier = list(trio[0])
    reste = u.copy()
    for ch in premier:
        reste[ch] -= 1
    autres = [k for k, v in reste.items() for _ in range(v)]
    random.Random(seed).shuffle(autres)
    return premier + autres


def tuile(ctx, x, y, s, lettre):
    ctx.set_source_rgba(0, 0, 0, 0.35)
    rk.rrect(ctx, x - s / 2 + 6, y - s / 2 + 10, s, s, 26)
    ctx.fill()
    g = cairo.LinearGradient(0, y - s / 2, 0, y + s / 2)
    g.add_color_stop_rgb(0, 1, 1, 1)
    g.add_color_stop_rgb(1, 0.86, 0.89, 0.94)
    ctx.set_source(g)
    rk.rrect(ctx, x - s / 2, y - s / 2, s, s, 26)
    ctx.fill()
    ctx.set_source_rgb(0.72, 0.76, 0.84)
    ctx.set_line_width(5)
    rk.rrect(ctx, x - s / 2, y - s / 2, s, s, 26)
    ctx.stroke()
    rk.texte(ctx, lettre, x, y + 4, int(s * 0.62), INK, TITLE)


def boule(ctx, x, y, r, col):
    ctx.set_source_rgba(0, 0, 0, 0.3)
    ctx.arc(x + 6, y + 12, r, 0, 2 * math.pi)
    ctx.fill()
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 1, 1, 1)
    g.add_color_stop_rgb(1, 0.78, 0.81, 0.88)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(*col)
    ctx.set_line_width(8)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.stroke()
    rk.texte(ctx, "?", x, y + 6, int(r * 1.15), col, TITLE, stroke=0)


def image(lettres, n_pays, chemin, col):
    rk.polices()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(s)
    ctx.save()
    ctx.scale(W / rk.W, H / rk.H)  # fond Arena prevu pour 1080x1920
    rk.fond_anime(ctx, 0.8, col)
    ctx.restore()
    ctx.save()
    ctx.translate(W / 2, 190)
    ctx.rotate(-0.04)
    ctx.set_source_rgb(*col)
    rk.rrect(ctx, -470, -120, 940, 240, 40)
    ctx.fill()
    rk.texte(ctx, "CAN YOU FIND", 0, -48, 80, WHITE, TITLE, stroke=10)
    rk.texte(ctx, f"{n_pays} COUNTRIES?", 0, 52, 104, GOLD, TITLE, stroke=12)
    ctx.restore()
    cols = 5
    rows = math.ceil(len(lettres) / cols)
    sz, gap = 172, 22
    x0 = W / 2 - (cols * sz + (cols - 1) * gap) / 2 + sz / 2
    y0 = 470
    for i, l in enumerate(lettres):
        tuile(ctx, x0 + (i % cols) * (sz + gap), y0 + (i // cols) * (sz + gap), sz, l)
    yb = y0 + rows * (sz + gap) + 150
    for k in range(n_pays):
        boule(ctx, W / 2 + (k - (n_pays - 1) / 2) * 300, yb, 112, col)
    rk.texte(ctx, "Letters can be shared!", W / 2, H - 70, 46, WHITE, rk.BODY, stroke=6)
    s.write_to_png(chemin.replace(".jpg", ".png"))
    from PIL import Image
    Image.open(chemin.replace(".jpg", ".png")).convert("RGB").save(chemin, quality=92)
    os.remove(chemin.replace(".jpg", ".png"))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    os.makedirs(OUT, exist_ok=True)
    trios = chercher(n)
    couleurs = [rk.LVL_COL[k] for k in ("EASY", "MEDIUM", "HARD", "IMPOSSIBLE")]
    liste = []
    for i, trio in enumerate(trios, 1):
        lettres = disposer(trio, i)
        nom = f"lettres-{i:02d}"
        image(lettres, 3, os.path.join(OUT, nom + ".jpg"), couleurs[i % 4])
        liste.append({"nom": nom, "lettres": "".join(lettres), "reponses": trio})
        print(nom, "".join(lettres), trio)
    json.dump(liste, open(os.path.join(OUT, "liste.json"), "w"), indent=1)
