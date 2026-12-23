#!/usr/bin/env python3
"""LAST ONE STANDING, LE TOURNOI : video longue 16:9 (environ 6 min). Aucun credit : code, bruitages et musique maison.

64 pays. 8 rounds de 8 pays : un seul survit a chaque round. Les 8 survivants jouent le quart de finale
(il en reste 4), puis la demi-finale (il en reste 2), puis la finale (1 champion).
Le round 1 est la meme partie que le Short « Last One Standing 01 ». Chaque round sort aussi en Short vertical.

  python3 los_tournoi.py plan        -> les parties choisies et qui gagne (rien n'est rendu)
  python3 los_tournoi.py stills      -> images de controle
  python3 los_tournoi.py go          -> la longue (recettes/a-publier/kik-long-7-last-one-standing.mp4)
  python3 los_tournoi.py shorts      -> les Shorts verticaux des rounds 2 a 8
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "archives-code/ff"))
import last_one_standing as L

W, H, FPS, SR = 1920, 1080, 30, 44100
CX, CY = 960, 540
R, BR = L.R, L.BR
OUT, WHITE, RED, YEL = L.OUT, L.WHITE, L.RED, L.YEL
GROUPES = [
    ("FAN FAVORITES", [("gb", "UK"), ("ph", "PHILIPPINES"), ("id", "INDONESIA"), ("de", "GERMANY"),
                       ("ca", "CANADA"), ("my", "MALAYSIA"), ("in", "INDIA"), ("br", "BRAZIL")]),
    ("WESTERN EUROPE", [("fr", "FRANCE"), ("es", "SPAIN"), ("it", "ITALY"), ("nl", "NETHERLANDS"),
                        ("pt", "PORTUGAL"), ("be", "BELGIUM"), ("ie", "IRELAND"), ("ch", "SWITZERLAND")]),
    ("NORTH & EAST EUROPE", [("se", "SWEDEN"), ("no", "NORWAY"), ("dk", "DENMARK"), ("fi", "FINLAND"),
                             ("pl", "POLAND"), ("at", "AUSTRIA"), ("gr", "GREECE"), ("hr", "CROATIA")]),
    ("ASIA-PACIFIC", [("jp", "JAPAN"), ("kr", "SOUTH KOREA"), ("vn", "VIETNAM"), ("th", "THAILAND"),
                      ("sg", "SINGAPORE"), ("au", "AUSTRALIA"), ("nz", "NEW ZEALAND"), ("bd", "BANGLADESH")]),
    ("NORTH & CENTRAL AMERICA", [("us", "USA"), ("mx", "MEXICO"), ("jm", "JAMAICA"), ("cr", "COSTA RICA"),
                                 ("pa", "PANAMA"), ("do", "DOMINICAN REP."), ("gt", "GUATEMALA"), ("hn", "HONDURAS")]),
    ("SOUTH AMERICA", [("ar", "ARGENTINA"), ("co", "COLOMBIA"), ("cl", "CHILE"), ("pe", "PERU"),
                       ("uy", "URUGUAY"), ("ec", "ECUADOR"), ("py", "PARAGUAY"), ("bo", "BOLIVIA")]),
    ("AFRICA", [("ma", "MOROCCO"), ("eg", "EGYPT"), ("ng", "NIGERIA"), ("za", "SOUTH AFRICA"),
                ("gh", "GHANA"), ("sn", "SENEGAL"), ("ke", "KENYA"), ("dz", "ALGERIA")]),
    ("WILD CARDS", [("sa", "SAUDI ARABIA"), ("ae", "UAE"), ("qa", "QATAR"), ("jo", "JORDAN"),
                    ("cz", "CZECHIA"), ("hu", "HUNGARY"), ("ro", "ROMANIA"), ("is", "ICELAND")]),
]
GROUPES_2 = [
    ("SMALL EUROPE", [("lu", "LUXEMBOURG"), ("mt", "MALTA"), ("cy", "CYPRUS"), ("ee", "ESTONIA"),
                      ("lv", "LATVIA"), ("lt", "LITHUANIA"), ("si", "SLOVENIA"), ("sk", "SLOVAKIA")]),
    ("SOUTH-EAST EUROPE", [("bg", "BULGARIA"), ("al", "ALBANIA"), ("mk", "NORTH MACEDONIA"), ("me", "MONTENEGRO"),
                           ("ba", "BOSNIA"), ("md", "MOLDOVA"), ("ad", "ANDORRA"), ("mc", "MONACO")]),
    ("CENTRAL & EAST ASIA", [("kz", "KAZAKHSTAN"), ("uz", "UZBEKISTAN"), ("mn", "MONGOLIA"), ("kh", "CAMBODIA"),
                             ("la", "LAOS"), ("bn", "BRUNEI"), ("mv", "MALDIVES"), ("bt", "BHUTAN")]),
    ("SOUTH & WEST ASIA", [("lk", "SRI LANKA"), ("np", "NEPAL"), ("om", "OMAN"), ("bh", "BAHRAIN"),
                           ("kw", "KUWAIT"), ("tl", "TIMOR-LESTE"), ("kg", "KYRGYZSTAN"), ("tj", "TAJIKISTAN")]),
    ("AFRICA NORTH & CENTRE", [("tn", "TUNISIA"), ("cm", "CAMEROON"), ("ci", "IVORY COAST"), ("tz", "TANZANIA"),
                               ("ug", "UGANDA"), ("ao", "ANGOLA"), ("zm", "ZAMBIA"), ("zw", "ZIMBABWE")]),
    ("AFRICA SOUTH & ISLANDS", [("rw", "RWANDA"), ("mz", "MOZAMBIQUE"), ("na", "NAMIBIA"), ("bw", "BOTSWANA"),
                                ("mg", "MADAGASCAR"), ("mu", "MAURITIUS"), ("cv", "CABO VERDE"), ("sc", "SEYCHELLES")]),
    ("CARIBBEAN & CO", [("sv", "EL SALVADOR"), ("ni", "NICARAGUA"), ("bz", "BELIZE"), ("tt", "TRINIDAD"),
                        ("bs", "BAHAMAS"), ("bb", "BARBADOS"), ("gy", "GUYANA"), ("sr", "SURINAME")]),
    ("PACIFIC ISLANDS", [("fj", "FIJI"), ("pg", "PAPUA NEW GUINEA"), ("ws", "SAMOA"), ("to", "TONGA"),
                         ("vu", "VANUATU"), ("sb", "SOLOMON ISLANDS"), ("ki", "KIRIBATI"), ("pw", "PALAU")]),
]
# tournoi 3 : les memes 64 pays que le tournoi 1, melanges dans 8 groupes mixtes (un pays de chaque region par groupe)
GROUPES_3 = [(f"GROUP {'ABCDEFGH'[j]}", [GROUPES[(j + i) % 8][1][i] for i in range(8)]) for j in range(8)]
TN = int(os.environ.get("TOURNOI", "1"))
if TN == 2:
    GROUPES = GROUPES_2
elif TN == 3:
    GROUPES = GROUPES_3
OUVERTURE = {1: "64 COUNTRIES", 2: "64 MORE COUNTRIES", 3: "THE REMATCH"}[TN]
SEED1 = 16 if TN == 1 else None  # tournoi 1, round 1 : la partie du Short « Last One Standing 01 »
PLAN = os.path.join(HERE, "los_tournoi_plan.json" if TN == 1 else f"los_tournoi{TN}_plan.json")
LONGUE = os.path.join(ROOT, f"recettes/a-publier/kik-long-{6 + TN}-last-one-standing{'' if TN == 1 else '-' + str(TN)}.mp4")


# ---------------------------------------------------------------- le plan du tournoi
def bonne(seed, reste, g0, ks0, tmin, tmax, saves_min=0):
    fr, ev, order = L.simule(seed, reste, g0, ks0)
    goals = [t for t, k, _ in ev if k == "goal"]
    if len(order) != L.N - reste:
        return None
    gaps = [b - a for a, b in zip([0] + goals, goals)]
    gapmax = 8.5 if (L.N == 8 and reste == 1) else tmax        # les 8 rounds : jamais plus de 8,5 s sans but
    if tmin <= goals[-1] <= tmax and max(gaps) <= gapmax and min(gaps) >= 1.2:
        if sum(1 for _, k, _ in ev if k == "save") >= saves_min:
            return fr, ev, order
    return None


def cherche(start, reste, g0, ks0, tmin, tmax, saves_min=0, pris=()):
    for seed in range(start, start + 600):
        if seed in pris:
            continue
        if bonne(seed, reste, g0, ks0, tmin, tmax, saves_min):
            return seed
    raise SystemExit("aucune partie trouvee")


def plan():
    """Choisit une partie bien rythmee pour chaque etape et note qui passe. Rien n'est arrange : le ballon decide."""
    if os.path.exists(PLAN):
        return json.load(open(PLAN))
    etapes, pris, gagnants = [], set(), []
    for k, (nom, pays) in enumerate(GROUPES):
        L.config(pays)
        seed = SEED1 if (k == 0 and SEED1) else cherche(20 + 40 * k + 2000 * (TN - 1), 1, 12.0, 26.0, 21, 31, 6, pris)
        pris.add(seed)
        order = L.simule(seed)[2]
        win = [i for i in range(8) if i not in order][0]
        gagnants.append(pays[win])
        etapes.append(dict(label=f"ROUND {k + 1}/8", sub=nom, pays=pays, seed=seed, reste=1, g0=12.0, ks0=26.0))
    L.config(gagnants)
    s = cherche(700 + 2000 * (TN - 1), 4, 12.0, 26.0, 9, 17, 3)
    order = L.simule(s, 4)[2]
    quatre = [gagnants[i] for i in range(8) if i not in order]
    etapes.append(dict(label="QUARTER-FINAL", sub="8 WINNERS · 4 GO THROUGH", pays=gagnants, seed=s, reste=4, g0=12.0, ks0=26.0))
    L.config(quatre)
    s = cherche(800 + 2000 * (TN - 1), 2, 15.0, 34.0, 9, 17, 3)
    order = L.simule(s, 2, 15.0, 34.0)[2]
    deux = [quatre[i] for i in range(4) if i not in order]
    etapes.append(dict(label="SEMI-FINAL", sub="4 LEFT · 2 GO THROUGH", pays=quatre, seed=s, reste=2, g0=15.0, ks0=34.0))
    L.config(deux)
    s = cherche(900 + 2000 * (TN - 1), 1, 20.0, 60.0, 10, 18, 5)
    order = L.simule(s, 1, 20.0, 60.0)[2]
    champ = [deux[i] for i in range(2) if i not in order][0]
    etapes.append(dict(label="THE FINAL", sub="1 GOAL DECIDES IT ALL", pays=deux, seed=s, reste=1, g0=20.0, ks0=60.0))
    p = dict(etapes=etapes, gagnants=gagnants, quatre=quatre, deux=deux, champion=champ)
    json.dump(p, open(PLAN, "w"), ensure_ascii=False, indent=1)
    return p


# ---------------------------------------------------------------- dessin 16:9
def fond():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(70 + 90 * k), int(160 + 60 * k), 255))
    for cx, cy, s in ((230, 930, 1.0), (1700, 900, 0.9), (1560, 120, 0.7), (330, 110, 0.6)):
        for dx, dy, rr in ((0, 0, 60), (55, 12, 46), (-52, 14, 42), (10, -30, 44)):
            d.ellipse((cx + (dx - rr) * s, cy + (dy - rr) * s, cx + (dx + rr) * s, cy + (dy + rr) * s), fill=WHITE)
    return im


def panneau_gauche(et, alive):
    im = Image.new("RGBA", (440, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 20, 424, 104), radius=30, fill=OUT)
    d.rounded_rectangle((22, 26, 418, 98), radius=25, fill=RED)
    L.texte(d, (220, 62), "LAST ONE STANDING", 46, YEL, 5)
    L.texte(d, (220, 158), et["label"], 70, YEL, 8)
    f = L.font(30)
    sub = et["sub"]
    while d.textlength(sub, font=f) > 396:
        f = L.font(f.size - 2)
    d.rounded_rectangle((16, 206, 424, 254), radius=24, fill=OUT)
    d.text((220, 230), sub, font=f, fill=WHITE, anchor="mm")
    pays = et["pays"]
    left = sum(alive)
    L.texte(d, (220, 298), f"{left} LEFT" if left > et["reste"] else ("WINNER!" if et["reste"] == 1 else "THROUGH!"), 50, WHITE, 7)
    step = min(88, 700 // len(pays))
    y0 = 350
    for i, (code, name) in enumerate(pays):
        y = y0 + i * step
        b = L.badge(code, 92, 69, out=not alive[i])
        im.alpha_composite(b, (20, y))
        fn = L.font(36)
        while d.textlength(name, font=fn) > 292:
            fn = L.font(fn.size - 2)
        if alive[i]:
            d.text((132, y + 42), name, font=fn, fill=WHITE, stroke_width=5, stroke_fill=OUT, anchor="lm")
        else:
            d.text((132, y + 42), name, font=fn, fill=(170, 170, 170), stroke_width=5, stroke_fill=OUT, anchor="lm")
            tw = d.textlength(name, font=fn)
            d.line((130, y + 44, 134 + tw, y + 44), fill=RED, width=6)
    return im


def panneau_droit(gagnants, hors=(), champion=None):
    """Les vainqueurs des 8 rounds ; `hors` = ceux qui sont tombes ensuite."""
    im = Image.new("RGBA", (440, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 20, 424, 104), radius=30, fill=OUT)
    L.texte(d, (220, 62), "ROUND WINNERS" if champion is None else "CHAMPION", 46, YEL, 0)
    for k in range(8):
        x, y = 34 + (k % 2) * 196, 130 + (k // 2) * 226
        if k < len(gagnants):
            code, name = gagnants[k]
            big = champion is not None and code == champion[0]
            b = L.badge(code, 168, 126, out=code in hors)
            im.alpha_composite(b, (x, y))
            if big:
                d.rounded_rectangle((x - 6, y - 6, x + 190, y + 148), radius=18, outline=YEL, width=8)
            fn = L.font(26)
            while d.textlength(name, font=fn) > 180:
                fn = L.font(fn.size - 2)
            d.text((x + 92, y + 168), name, font=fn, fill=WHITE if code not in hors else (190, 190, 190), stroke_width=4, stroke_fill=OUT, anchor="mm")
        else:
            d.rounded_rectangle((x, y, x + 184, y + 142), radius=16, fill=(0, 0, 0, 90), outline=OUT, width=5)
            L.texte(d, (x + 92, y + 70), "?", 80, (255, 255, 255), 0)
            d.text((x + 92, y + 168), f"ROUND {k + 1}", font=L.font(26), fill=WHITE, stroke_width=4, stroke_fill=OUT, anchor="mm")
    return im


def carte(titre, sous, drapeaux, question=None):
    """Carton au centre de l'arene : titre, un ou plusieurs drapeaux, une ligne dessous."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX - 400, 220, CX + 400, 800), radius=60, fill=OUT)
    d.rounded_rectangle((CX - 390, 230, CX + 390, 790), radius=52, fill=WHITE)
    L.texte(d, (CX, 300), titre, 70 if len(titre) < 20 else 54, YEL, 8)
    n = len(drapeaux)
    w = {1: 400, 2: 300, 4: 168}.get(n, 150)
    h = w * 3 // 4
    gap = 24
    x0 = CX - (n * (w + 16) + (n - 1) * gap) // 2
    for i, (code, _) in enumerate(drapeaux):
        b = L.badge(code, w, h)
        im.alpha_composite(b, (x0 + i * (w + 16 + gap), 520 - b.height // 2 + (0 if n == 1 else 10)))
    f = L.font(60)
    while d.textlength(sous, font=f) > 740:
        f = L.font(f.size - 2)
    d.text((CX, 735), sous, font=f, fill=RED, anchor="mm")
    if question:
        d.rounded_rectangle((CX - 400, 830, CX + 400, 920), radius=45, fill=OUT)
        d.text((CX, 875), question, font=L.font(48), fill=YEL, anchor="mm")
    return im


def titre_etape(et):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    L.texte(d, (CX, 470), et["label"], 150, YEL, 14)
    f = L.font(64)
    while d.textlength(et["sub"], font=f) > 700:
        f = L.font(f.size - 2)
    d.text((CX, 610), et["sub"], font=f, fill=WHITE, stroke_width=9, stroke_fill=OUT, anchor="mm")
    return im


# ---------------------------------------------------------------- son
def ton(f, dur, amp, decay=18.0):
    tt = np.arange(int(dur * SR)) / SR
    return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-decay * tt)).astype(np.float32)


def bruitages(buf, t0, events):
    def add(t, sig):
        i = int((t0 + t) * SR)
        buf[i:i + len(sig)] += sig[:max(0, len(buf) - i)]
    for t, kind, i in events:
        if kind == "bounce":
            add(t, ton(520 + 22 * i, 0.07, 0.26, 45))
        elif kind == "save":
            add(t, ton(240, 0.12, 0.45, 28) + ton(360, 0.12, 0.22, 28))
        else:
            tt = np.arange(int(0.45 * SR)) / SR
            add(t, (0.42 * np.sin(2 * np.pi * (900 * tt - 700 * tt * tt)) * np.exp(-5 * tt)).astype(np.float32))
            add(t + 0.08, ton(660, 0.5, 0.32, 6) + ton(880, 0.5, 0.22, 6))


def fanfare(buf, t, grand=False):
    def add(tt, sig):
        i = int(tt * SR)
        buf[i:i + len(sig)] += sig[:max(0, len(buf) - i)]
    for j, f in enumerate((523, 659, 784, 1047)):
        add(t + j * 0.13, ton(f, 0.5, 0.36, 5))
    if grand:
        add(t + 0.55, ton(523, 1.6, 0.25, 2) + ton(659, 1.6, 0.22, 2) + ton(784, 1.6, 0.22, 2) + ton(1047, 1.6, 0.18, 2))


# ---------------------------------------------------------------- montage
T_TITRE, T_HOLD, T_CARTE, T_FIN = 1.5, 0.8, 2.6, 6.0


def monte(p):
    """Liste des segments : (etape, frames, events, order) et le temps de debut de chacun."""
    segs, t = [], 2.0                                  # 2 s d'ouverture
    for k, et in enumerate(p["etapes"]):
        L.config([tuple(x) for x in et["pays"]])
        fr, ev, order = L.simule(et["seed"], et["reste"], et["g0"], et["ks0"])
        last = k == len(p["etapes"]) - 1
        d = T_TITRE + len(fr) / FPS + T_HOLD + (T_FIN if last else T_CARTE)
        segs.append(dict(et=et, fr=fr, ev=ev, order=order, t0=t, dur=d, k=k))
        t += d
    return segs, t


def rend(p, stills=None, out=LONGUE):
    segs, total = monte(p)
    bg = fond()
    kik = {e: L.K.kik_sprite(e, (0.0, 0.0)).crop((107, 127, 674, 694)).resize((2 * BR + 14, 2 * BR + 14), Image.LANCZOS)
           for e in ("determined", "cheer")}
    grip = L.K.grip_sprite("grumpy").crop((56, 81, 533, 873)).resize((54, 90), Image.LANCZOS)
    n = 2 * (R + 160)
    ox, oy = CX - n // 2, CY - n // 2
    gagnants = [tuple(x) for x in p["gagnants"]]
    champion = tuple(p["champion"])
    os.makedirs("/tmp/w/los_btn", exist_ok=True)
    import carton_subscribe_shim as CSH                 # bouton SUBSCRIBE (meme dessin que les Shorts)
    bouton = CSH.frames("/tmp/w/los_btn")
    cache = {}

    def statique(seg, alive, g):
        key = (seg["k"], tuple(alive))
        if key not in cache:
            et, k = seg["et"], seg["k"]
            L.config([tuple(x) for x in et["pays"]])
            im = bg.copy()
            ar = L.arene(alive, g)
            im.paste(ar, (ox, oy), ar)
            lp = panneau_gauche(et, alive)
            im.paste(lp, (0, 0), lp)
            if k < 8:
                rp = panneau_droit(gagnants[:k])
            else:
                hors = [c for c, _ in gagnants if c not in [x[0] for x in et["pays"]]]
                hors += [et["pays"][i][0] for i in range(len(alive)) if not alive[i]]
                rp = panneau_droit(gagnants, hors)
            im.paste(rp, (W - 440, 0), rp)
            if len(cache) > 40:
                cache.clear()
            cache[key] = im
        return cache[key]

    cartes = {}

    def image(fi):
        t = fi / FPS
        if t < 2.0:                                     # ouverture
            seg = segs[0]
            im = statique(seg, [True] * 8, seg["et"]["g0"]).copy()
            d = ImageDraw.Draw(im)
            L.texte(d, (CX, 430), OUVERTURE, 150 if len(OUVERTURE) < 14 else 112, YEL, 14)
            L.texte(d, (CX, 600), "1 CHAMPION", 150, WHITE, 14)
            L.texte(d, (CX, 730), "PICK YOURS IN THE COMMENTS!", 60, YEL, 9)
            return im
        seg = next(s for s in segs if s["t0"] <= t < s["t0"] + s["dur"] + 1e-6) if t < total else segs[-1]
        et, fr, k = seg["et"], seg["fr"], seg["k"]
        L.config([tuple(x) for x in et["pays"]])
        lt = t - seg["t0"]
        gi = int(round((lt - T_TITRE) * FPS))
        st = fr[max(0, min(gi, len(fr) - 1))]
        x, y, alive, keep, g, flash, gt = st
        if gi < 0:
            alive, x, y, flash = [True] * len(alive), 0.0, 0.0, None
            g = et["g0"]
        im = statique(seg, alive, g).copy()
        for i in range(len(alive)):
            if alive[i]:
                a = math.radians(keep[i])
                px, py = CX + (R - 26) * math.cos(a), CY + (R - 26) * math.sin(a)
                im.paste(grip, (round(px - 27), round(py - 45)), grip)
        expr = "determined"
        if flash and gi >= 0 and gt - flash[0] < 1.0 and gi < len(fr) - 1:
            expr = "cheer"
            L.texte(ImageDraw.Draw(im), (CX, CY - 150), et["pays"][flash[1]][1] + " IS OUT!", 84, WHITE, 10)
        if 0 <= gi < len(fr):
            dd = ImageDraw.Draw(im, "RGBA")
            for q in range(1, 5):
                pq = fr[max(0, gi - q)]
                rr = BR - q * 5
                dd.ellipse((CX + pq[0] - rr, CY + pq[1] - rr, CX + pq[0] + rr, CY + pq[1] + rr), fill=(255, 255, 255, 70 - q * 14))
        ks = kik[expr]
        im.paste(ks, (round(CX + x - ks.width / 2), round(CY + y - ks.height / 2)), ks)
        if gi < 0:                                      # titre de l'etape
            if k not in cartes:
                cartes[k] = titre_etape(et)
            im.paste(cartes[k], (0, 0), cartes[k])
        elif gi >= len(fr) + int(T_HOLD * FPS):
            key = ("fin", k)
            if key not in cartes:
                rest = [tuple(et["pays"][i]) for i in range(len(alive)) if alive[i]]
                if k < 8:
                    cartes[key] = carte(f"ROUND {k + 1} WINNER", rest[0][1] + " GOES THROUGH!", rest)
                elif k == 8:
                    cartes[key] = carte("SEMI-FINALISTS", "4 COUNTRIES LEFT", rest)
                elif k == 9:
                    cartes[key] = carte("THE FINAL", rest[0][1] + "  VS  " + rest[1][1], rest)
                else:
                    cartes[key] = carte("LAST ONE STANDING", rest[0][1] + " IS THE CHAMPION!", rest, "DID YOUR COUNTRY WIN? COMMENT!")
                    cartes[("fin2", k)] = carte("LAST ONE STANDING", rest[0][1] + " IS THE CHAMPION!", rest)
            bi = fi - (int(total * FPS) - 90) if k == 10 else -1
            cc = cartes[("fin2", k)] if bi >= 0 else cartes[key]
            im.paste(cc, (0, 0), cc)
            if bi >= 0:
                bt = bouton[min(bi, len(bouton) - 1)]
                im.paste(bt, (CX - 540, 745), bt)
        return im

    nf = int(total * FPS)
    if stills is not None:
        outs = []
        for j, tt in enumerate(stills):
            f = f"/tmp/w/tour_{j}.png"
            image(int((tt if tt >= 0 else total + tt) * FPS)).save(f)
            outs.append(f)
        return outs, total
    # son : musique maison + bruitages
    import flags_in_flag as F
    buf = (0.13 * F.parkour_music(total + 1)).astype(np.float32)
    buf = np.concatenate([buf, np.zeros(SR, dtype=np.float32)])
    for s in segs:
        bruitages(buf, s["t0"] + T_TITRE, s["ev"])
        fanfare(buf, s["t0"] + T_TITRE + len(s["fr"]) / FPS + T_HOLD, grand=s["k"] == 10)
    buf = np.clip(buf[:int(total * SR)], -0.95, 0.95)
    wavf = "/tmp/w/tournoi.wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for fi in range(nf):
        pr.stdin.write(image(fi).tobytes())
        if fi % 900 == 0:
            print("image", fi, "/", nf, flush=True)
    pr.stdin.close()
    pr.wait()
    os.replace(out + ".tmp.mp4", out)
    chap = [(0, "Intro")] + [(s["t0"], (s["et"]["label"].title() + ": " + s["et"]["sub"].title()) if s["k"] < 8 else s["et"]["label"].title()) for s in segs]
    return out, total, chap


if __name__ == "__main__":
    os.makedirs("/tmp/w", exist_ok=True)
    cmd = sys.argv[1]
    p = plan()
    if cmd == "plan":
        for e in p["etapes"]:
            print(e["label"], "|", e["sub"], "| partie", e["seed"])
        print("vainqueurs des rounds :", [x[1] for x in p["gagnants"]])
        print("demi-finalistes :", [x[1] for x in p["quatre"]], "| finalistes :", [x[1] for x in p["deux"]], "| champion :", p["champion"][1])
        print("duree :", round(monte(p)[1], 1), "s")
    elif cmd == "stills":
        print(rend(p, stills=[1.0, 3.0, 12.0, 30.0, 200.0, -90.0, -30.0, -2.0]))
    elif cmd == "go":
        print(rend(p))
    elif cmd == "shorts":
        outdir = os.path.join(ROOT, "recettes/a-publier")
        for k in range(1, 8):
            et = p["etapes"][k]
            L.config([tuple(x) for x in et["pays"]])
            base, dur, order, win = L.rend(et["seed"], out=f"/tmp/w/los_base_{k + 1:02d}.mp4")
            yt, tf = L.versions(base, dur)
            os.replace(yt, f"{outdir}/youtube/last-one-standing-{k + 1:02d}.mp4")
            os.replace(tf, f"{outdir}/tiktok/last-one-standing-tiktok-{k + 1:02d}.mp4")
            print(k + 1, et["sub"], round(dur, 1), win, flush=True)
