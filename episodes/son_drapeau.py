"""Kik vs Grip : « GUESS THE FLAG BY ITS SOUND », longue 16:9 (format Ballandia repris a la lettre, avec Kik et Grip).

Un point lumineux dessine le contour du drapeau en 5 secondes, la note monte quand le point monte.
3 choix, compte a rebours, puis le vrai drapeau, la bonne reponse en vert. 4 niveaux de 12, un bonus, le score.

  python3 son_drapeau.py test 3 15 21 ...    images de controle (dans /tmp/w/son)
  python3 son_drapeau.py go                  rendu complet
  python3 son_drapeau.py mini                miniature
Jamais un pays de pays_exclus.
"""
import json
import math
import os
import random
import subprocess
import sys

import functools

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "archives-code", "ff"))
import flag_disparait as FD  # noqa: E402
import flag_v2 as V  # noqa: E402

W, H, FPS, SR = 1920, 1080, 30, 44100
OUT = "/tmp/w/son"
VOIX = os.environ.get("VOIX_DIR") or os.path.join(HERE, "voix_son")
YEL, WHITE, BLACK, RED, GREEN = V.YEL, V.WHITE, V.BLACK, V.RED, V.GREEN
EXCLUS = {"IR", "IQ", "SY", "AF", "RU", "BY", "UA", "KP", "CN", "TW", "CU", "VE", "IL", "PS", "RS", "XK", "TR", "PK"}

NIVEAUX = [
    ("EASY", (60, 200, 90), [("JP", "CA", "DE"), ("CA", "CH", "BR"), ("US", "GB", "AU"), ("FR", "IT", "DE"),
                             ("BR", "PT", "AR"), ("CH", "DK", "AT"), ("GB", "US", "NZ"), ("DE", "BE", "ES"),
                             ("IT", "MX", "IE"), ("KR", "JP", "VN"), ("SE", "NO", "FI"), ("IN", "IE", "MX")]),
    ("MEDIUM", (255, 170, 0), [("GR", "FI", "UY"), ("AR", "UY", "GT"), ("MX", "IT", "IE"), ("DK", "NO", "CH"),
                               ("NO", "IS", "DK"), ("AU", "NZ", "FJ"), ("ZA", "KE", "JM"), ("JM", "ZA", "TZ"),
                               ("IE", "CI", "IT"), ("PT", "ES", "BR"), ("KE", "UG", "ZA"), ("PH", "CZ", "NA")]),
    ("HARD", (255, 110, 30), [("NP", "BT", "LK"), ("LK", "BT", "NP"), ("VN", "GH", "MA"), ("CY", "MT", "GR"),
                              ("BA", "SC", "DM"), ("KZ", "UZ", "PW"), ("PG", "TT", "VU"), ("BB", "BS", "AG"),
                              ("MN", "KG", "BT"), ("PW", "BD", "JP"), ("TT", "PG", "SB"), ("MZ", "AO", "ZW")]),
    ("IMPOSSIBLE", (226, 40, 60), [("KI", "FJ", "SC"), ("SC", "MV", "KI"), ("DM", "GD", "KN"), ("GD", "DM", "LC"),
                                   ("BT", "NP", "LK"), ("KN", "LC", "VC"), ("LC", "KN", "VC"), ("VC", "LC", "GD"),
                                   ("VU", "SB", "PG"), ("SB", "VU", "TV"), ("ER", "DJ", "GY"), ("KM", "MV", "MR")]),
]
BONUS = "RO"   # Roumanie... ou Tchad? Les deux drapeaux se ressemblent : la question reste ouverte en commentaires
NOMS = json.load(open(os.path.join(HERE, "flag_serie_data.json")))["noms"]
NOMS_COURTS = {"US": "USA", "GB": "UK", "CI": "IVORY COAST", "BA": "BOSNIA", "KN": "ST KITTS", "LC": "ST LUCIA",
               "VC": "ST VINCENT", "PG": "PAPUA N. GUINEA", "TT": "TRINIDAD", "AG": "ANTIGUA", "KR": "SOUTH KOREA",
               "ZA": "SOUTH AFRICA", "CZ": "CZECHIA", "SB": "SOLOMON IS.", "KM": "COMOROS", "MV": "MALDIVES",
               "MR": "MAURITANIA", "DJ": "DJIBOUTI", "GY": "GUYANA", "TV": "TUVALU", "VU": "VANUATU", "DM": "DOMINICA"}
for _n, _c, _q in NIVEAUX:
    for _t in _q:
        assert not (set(_t) & EXCLUS), _t


# « Hello » dit par chaque boule-drapeau, dans une langue du pays (verifie : PG, KI, KM, PW dans 2 sources)
HELLO = {"JP": "KONNICHIWA!", "CA": "HELLO! BONJOUR!", "US": "HOWDY!", "FR": "BONJOUR!", "BR": "OLÁ!",
         "CH": "GRÜEZI!", "GB": "HELLO!", "DE": "HALLO!", "IT": "CIAO!", "KR": "ANNYEONG!", "SE": "HEJ!",
         "IN": "NAMASTE!", "GR": "YASSOU!", "AR": "¡HOLA!", "MX": "¡HOLA!", "DK": "HEJ!", "NO": "HEI!",
         "AU": "G'DAY!", "ZA": "SAWUBONA!", "JM": "WAH GWAAN!", "IE": "DIA DHUIT!", "PT": "OLÁ!",
         "KE": "JAMBO!", "PH": "KUMUSTA!", "NP": "NAMASTE!", "LK": "AYUBOWAN!", "VN": "XIN CHÀO!",
         "CY": "YASSOU!", "BA": "ZDRAVO!", "KZ": "SÁLEM!", "PG": "GUDE!", "BB": "HELLO!",
         "MN": "SAIN UU!", "PW": "ALII!", "TT": "HELLO!", "MZ": "OLÁ!", "KI": "MAURI!",
         "SC": "BONZOUR!", "DM": "BONJOU!", "GD": "HELLO!", "BT": "KUZUZANGPO!", "KN": "HELLO!",
         "LC": "BONJOU!", "VC": "HELLO!", "VU": "HALO!", "SB": "HALO!", "ER": "SELAM!", "KM": "JEJE!"}
for _n, _c, _q in NIVEAUX:
    for _t in _q:
        assert _t[0] in HELLO, _t[0]


def nom(c):
    return NOMS_COURTS.get(c) or NOMS.get(c, c).upper()


# ------------------------------------------------------------------ contours des drapeaux
FW, FH = 800, 600                      # zone du drapeau dans le panneau
PX0, PY0, PX1, PY1 = 108, 175, 1068, 825
FX0, FY0 = (PX0 + PX1) // 2 - FW // 2, (PY0 + PY1) // 2 - FH // 2


def contours(code):
    """Les traits du drapeau (bords des zones de couleur), dans l'ordre de dessin : cadre, grandes zones, details."""
    im = FD.flag_img(code, FW).convert("RGB").resize((FW, FH), Image.LANCZOS)
    a = np.asarray(im)
    Z = a.reshape(-1, 3).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    cv2.setRNGSeed(7)
    _, lab, _ = cv2.kmeans(Z, 8, None, crit, 2, cv2.KMEANS_PP_CENTERS)
    lab = cv2.medianBlur(lab.reshape(FH, FW).astype(np.uint8), 5)
    regions = []
    for c in range(8):
        cs, _ = cv2.findContours((lab == c).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        regions += [(cv2.contourArea(cc), cc) for cc in cs if cv2.contourArea(cc) >= 120]
    regions.sort(key=lambda x: -x[0])
    drawn = np.zeros((FH, FW), np.uint8)
    segs = [np.array([(0, 0), (FW - 1, 0), (FW - 1, FH - 1), (0, FH - 1), (0, 0)])]
    for _, cc in regions:
        cur = []
        for x, y in cc[:, 0, :]:
            if x < 4 or y < 4 or x > FW - 5 or y > FH - 5 or drawn[y, x]:
                if len(cur) > 12:
                    segs.append(np.array(cur))
                cur = []
            else:
                cur.append((x, y))
        if len(cur) > 12:
            segs.append(np.array(cur))
        cv2.drawContours(drawn, [cc], -1, 1, 7)
    out = [segs[0]] + [cv2.approxPolyDP(s.reshape(-1, 1, 2).astype(np.int32), 1.2, False)[:, 0, :] for s in segs[1:]]
    return out, im


class Trace:
    """Le point qui parcourt les traits a vitesse constante."""

    def __init__(self, code):
        self.segs, self.img = contours(code)
        self.cum = []
        tot = 0.0
        for j, s in enumerate(self.segs):
            d = np.linalg.norm(np.diff(s.astype(np.float32), axis=0), axis=1)
            if j == 0:
                d = d * 0.3          # le cadre se trace vite, le temps va aux details du drapeau
            c = np.concatenate([[0], np.cumsum(d)])
            self.cum.append(tot + c)
            tot += c[-1]
        self.total = tot

    def jusqua(self, u):
        """Les morceaux deja dessines a la fraction u, et la position du point."""
        L = u * self.total
        parts, pt = [], None
        for s, c in zip(self.segs, self.cum):
            if L >= c[-1]:
                parts.append(s)
                pt = s[-1]
            elif L > c[0]:
                k = int(np.searchsorted(c, L))
                f = (L - c[k - 1]) / max(1e-6, c[k] - c[k - 1])
                p = s[k - 1] + (s[k] - s[k - 1]) * f
                parts.append(np.vstack([s[:k], p[None, :]]))
                pt = p
                break
            else:
                break
        return parts, pt


# ------------------------------------------------------------------ decors
def fond():
    im = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot(xx - W / 2, yy - H * 0.45) / (W * 0.75)
    for k, (a, b) in enumerate(((40, 26), (70, 52), (150, 105))):   # BGR : bleu nuit vers le centre plus clair
        pass
    c0, c1 = np.array([92, 52, 30], np.float32), np.array([42, 20, 10], np.float32)   # BGR
    im[:] = c0 * (1 - np.clip(r, 0, 1))[..., None] + c1 * np.clip(r, 0, 1)[..., None]
    ang = np.arctan2(yy - H * 0.45, xx - W / 2)
    rayons = (np.sin(ang * 14) > 0.55).astype(np.float32) * 10 * (1 - np.clip(r, 0, 1))
    im += rayons[..., None]
    rnd = random.Random(3)
    for _ in range(260):
        x, y = rnd.randrange(W), rnd.randrange(H)
        cv2.circle(im, (x, y), rnd.choice((1, 1, 2)), (255, 255, 255), -1, cv2.LINE_AA)
    im = cv2.GaussianBlur(im, (0, 0), 0.6)
    return np.clip(im, 0, 255).astype(np.uint8)


def to_pil(a):
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")


def texte(img, xy, t, size, col, ep=10, anchor="mm"):
    d = ImageDraw.Draw(img)
    d.text(xy, t, font=V.font(size), fill=col, anchor=anchor, stroke_width=ep, stroke_fill=BLACK)


def option_sp(lettre, t, etat="neutre", w=540, h=86):
    """Pastille d'un choix : neutre, bon (vert), faux (gris + croix)."""
    sp = Image.new("RGBA", (w + 70, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    fill = {"neutre": (28, 44, 92), "bon": (40, 175, 80), "faux": (40, 46, 70)}[etat]
    bord = {"neutre": (120, 150, 230), "bon": (200, 255, 210), "faux": (80, 86, 110)}[etat]
    d.rounded_rectangle((4, 4, w, h), radius=h // 2, fill=fill, outline=bord, width=4)
    col = (150, 156, 175) if etat == "faux" else WHITE
    taille = 48 if len(t) < 14 else 38
    d.text((w / 2 + 2, h / 2 + 6), f"{lettre}. {t}", font=V.font(taille), fill=col, anchor="mm", stroke_width=3, stroke_fill=BLACK)
    if etat in ("bon", "faux"):
        cx, cy = w + 8, 16
        d.ellipse((cx - 26, cy - 26 + 4, cx + 26, cy + 26 + 4), fill=(255, 255, 255) if etat == "bon" else (0, 0, 0, 0))
        if etat == "bon":
            d.ellipse((cx - 22, cy - 18, cx + 22, cy + 26), fill=(40, 175, 80))
            d.line((cx - 11, cy + 4, cx - 2, cy + 13, cx + 13, cy - 6), fill=WHITE, width=7)
        else:
            d.line((cx - 13, cy - 9, cx + 13, cy + 17), fill=RED, width=8)
            d.line((cx + 13, cy - 9, cx - 13, cy + 17), fill=RED, width=8)
    return sp


@functools.lru_cache(maxsize=256)
def boule_drapeau(code, r=62, bouche=False):
    """Boule-drapeau avec des yeux (notre version des countryballs). bouche=True : elle parle."""
    s = 2 * r + 20
    fl = FD.flag_img(code, 4 * r).convert("RGBA")
    k = s / min(fl.size)
    fl = fl.resize((round(fl.width * k), round(fl.height * k)), Image.LANCZOS)
    fl = fl.crop(((fl.width - s) // 2, (fl.height - s) // 2, (fl.width - s) // 2 + s, (fl.height - s) // 2 + s))
    m = Image.new("L", (s, s), 0)
    ImageDraw.Draw(m).ellipse((10, 10, s - 10, s - 10), fill=255)
    sp = fl.copy()
    sp.putalpha(m)
    d = ImageDraw.Draw(sp)
    d.ellipse((6, 6, s - 6, s - 6), outline=BLACK, width=7)
    for ex in (s * 0.38, s * 0.62):
        d.ellipse((ex - 13, s * 0.42 - 17, ex + 13, s * 0.42 + 17), fill=WHITE, outline=BLACK, width=4)
        d.ellipse((ex - 5, s * 0.42 - 6, ex + 7, s * 0.42 + 8), fill=BLACK)
    if bouche:
        d.ellipse((s * 0.43, s * 0.60, s * 0.57, s * 0.76), fill=(70, 10, 20), outline=BLACK, width=4)
    else:
        d.arc((s * 0.42, s * 0.56, s * 0.58, s * 0.68), 20, 160, fill=BLACK, width=5)
    return sp


@functools.lru_cache(maxsize=256)
def bulle_sp(t):
    """Bulle de BD blanche, queue a gauche vers la boule."""
    taille = 62
    while True:
        f = V.font(taille)
        tw = int(ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(t, font=f))
        if tw <= 340 or taille <= 36:
            break
        taille -= 2
    w, h, q = tw + 70, 110, 46
    sp = Image.new("RGBA", (w + q + 12, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    d.polygon([(q + 30, h - 30), (4, h + 30), (q + 70, h - 6)], fill=WHITE, outline=BLACK, width=7)
    d.rounded_rectangle((q, 6, q + w, h), radius=48, fill=WHITE, outline=BLACK, width=7)
    d.polygon([(q + 34, h - 34), (14, h + 20), (q + 66, h - 12)], fill=WHITE)
    d.text((q + w / 2, h / 2 + 4), t, font=f, fill=(20, 24, 60), anchor="mm")
    return sp


def compte_sp(n, frac, col):
    sp = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    d.ellipse((8, 8, 112, 112), fill=(18, 26, 52), outline=(60, 70, 110), width=6)
    d.arc((8, 8, 112, 112), -90, -90 + 360 * frac, fill=col, width=10)
    d.text((60, 66), str(n), font=V.font(52), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=BLACK)
    return sp


# ------------------------------------------------------------------ plan de la video
T_Q = 10.3          # une question
T_DESSIN = (0.7, 5.9)
T_REV = 6.15
T_HELLO = 1.45                         # apres la revelation, quand la boule dit bonjour
INTRO, T_BONUS, T_SCORE = 15.2, 13.0, 15.0     # intro : g1, k49, g2 puis le teaser du bonus (g14)
CARTES = [3.6, 3.8, 5.2, 5.2]
CHECK = {5: "STILL PERFECT?", 10: "YOU'RE A PRO!", 15: "IT GETS HARDER NOW!", 20: "STILL PERFECT?",
         25: "OVER HALFWAY!", 30: "ONLY LEGENDS GET THEM ALL", 35: "IMPOSSIBLE LEVEL IS COMING",
         40: "JUST 8 TO GO!", 45: "3 LEFT + THE BONUS FLAG"}
MUSIQUE = os.path.join(HERE, "musique", "son_motivation.mp3")
OUVERT = {5}                            # drapeaux laisses sans reponse : on demande aux gens de repondre en commentaire
HELLO_VOIX = json.load(open(os.path.join(HERE, "voix_son", "hello_index.json")))   # salutation -> fichier (voix de boule)      # duree de chaque carte de niveau (la phrase de Grip doit tenir)


def plan():
    """Liste des segments [(debut, fin, type, donnees)]."""
    seq, t, n = [], 0.0, 0
    seq.append((t, t + INTRO, "intro", {}))
    t += INTRO
    for k, (niv, col, qs) in enumerate(NIVEAUX):
        d = CARTES[k]
        seq.append((t, t + d, "carte", dict(k=k, niv=niv, col=col, cta=k == 2)))
        t += d
        for (rep, d1, d2) in qs:
            n += 1
            rnd = random.Random(n * 7 + 3)
            choix = [rep, d1, d2]
            rnd.shuffle(choix)
            th = max(T_HELLO, 0.35 + duree(f"k{n}.mp3") + 0.1)
            seq.append((t, t + T_Q, "q", dict(n=n, rep=rep, choix=choix, niv=niv, col=col, th=th, ouvert=n in OUVERT)))
            t += T_Q
            if n in CHECK:
                d = 5.6 if n in OUVERT else max(3.4, duree(f"c{n}.mp3") + 1.0) + (0.6 if n == 10 else 0)
                seq.append((t, t + d, "check", dict(n=n, col=col)))
                t += d
    seq.append((t, t + T_BONUS, "bonus", {}))
    t += T_BONUS
    seq.append((t, t + T_SCORE, "score", {}))
    t += T_SCORE
    return seq, t


# ------------------------------------------------------------------ rendu
class Rendu:
    def __init__(self):
        self.base = fond()
        self.traces = {}
        self.kik = {e: V.kik(e, 170) for e in ("happy", "determined", "shocked", "cheer")}
        self.kik_big = {e: V.kik(e, 330) for e in ("happy", "cheer", "determined")}
        self.grip = Image.open(os.path.join(HERE, "assets_zombie", "grip_sneakers_full.png")).convert("RGBA")
        self._grip = {}
        self.reps = []

    def trace(self, c):
        if c not in self.traces:
            self.traces[c] = Trace(c)
        return self.traces[c]

    def panneau(self, img, code, u, revele=0.0, aide=True):
        """Le panneau noir : contour en train d'etre dessine, puis le vrai drapeau."""
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((PX0 + 8, PY0 + 12, PX1 + 8, PY1 + 12), radius=26, fill=(0, 0, 0, 120))
        d.rounded_rectangle((PX0, PY0, PX1, PY1), radius=26, fill=(12, 16, 32), outline=(52, 66, 110), width=5)
        if code is None or u <= 0:
            if revele <= 0:
                texte(img, ((PX0 + PX1) / 2, (PY0 + PY1) / 2 + 10), "?", 190, (70, 84, 130), 0)
            if code is None:
                return
        tr = self.trace(code)
        if u > 0:
            lay = np.zeros((FH + 40, FW + 40, 3), np.uint8)
            parts, pt = tr.jusqua(min(1.0, u))
            for p in parts:
                if len(p) > 1:
                    cv2.polylines(lay, [np.round(p + 20).astype(np.int32).reshape(-1, 1, 2)], False, (255, 225, 175), 15, cv2.LINE_AA)
            glow = cv2.GaussianBlur(cv2.resize(lay, None, fx=0.25, fy=0.25), (0, 0), 3)
            glow = cv2.resize(glow, (FW + 40, FH + 40))
            core = np.zeros_like(lay)
            for p in parts:
                if len(p) > 1:
                    cv2.polylines(core, [np.round(p + 20).astype(np.int32).reshape(-1, 1, 2)], False, (255, 255, 255), 4, cv2.LINE_AA)
            if pt is not None and u < 1.0:
                cv2.circle(glow, (int(pt[0] + 20), int(pt[1] + 20)), 30, (255, 230, 190), -1, cv2.LINE_AA)
                glow = cv2.GaussianBlur(glow, (0, 0), 2)
                cv2.circle(core, (int(pt[0] + 20), int(pt[1] + 20)), 10, (255, 255, 255), -1, cv2.LINE_AA)
            tot = cv2.add(np.clip(glow * 1.25, 0, 255).astype(np.uint8), core)
            if revele > 0:
                tot = (tot * (1 - min(1.0, revele))).astype(np.uint8)
            rgb = Image.fromarray(cv2.cvtColor(tot, cv2.COLOR_BGR2RGB))
            mask = Image.fromarray(tot.max(axis=2))
            img.paste(rgb, (FX0 - 20, FY0 - 20), mask)
        if revele > 0:
            fl = tr.img.convert("RGBA")
            a = min(1.0, revele)
            if a < 1:
                fl = Image.blend(Image.new("RGBA", fl.size, (12, 16, 32, 255)), fl, a)
            img.paste(fl, (FX0, FY0))
            ImageDraw.Draw(img).rectangle((FX0, FY0, FX0 + FW, FY0 + FH), outline=BLACK, width=6)

    def haut(self, img, n, col, niv):
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((60, 36, W - 60, 50), radius=7, fill=(30, 40, 75))
        d.rounded_rectangle((60, 36, 60 + (W - 120) * n / 48, 50), radius=7, fill=col)
        for c in CHECK:
            x = 60 + (W - 120) * c / 48
            d.ellipse((x - 9, 34, x + 9, 52), fill=YEL if c <= n else (60, 70, 110), outline=BLACK, width=3)
        V.colle_sc(img, self.badge_bonus, W / 2, 95)
        d.rounded_rectangle((60, 70, 60 + 46 + 26 * len(niv), 120), radius=25, fill=col, outline=BLACK, width=4)
        d.text((60 + 23 + 13 * len(niv), 99), niv, font=V.font(34), fill=WHITE, anchor="mm", stroke_width=3, stroke_fill=BLACK)
        texte(img, (W - 70, 96), f"{n} / 48", 44, WHITE, 5, "rm")

    @property
    def badge_bonus(self):
        if not hasattr(self, "_badge"):
            self._badge = V.pilule_sp("BONUS FLAG AT THE END", 30, YEL, (40, 50, 100))
        return self._badge

    def rayons(self, r=620, n=18):
        if not hasattr(self, "_rayons"):
            sp = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
            d = ImageDraw.Draw(sp)
            for k in range(n):
                a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 0.45) / n
                d.polygon([(r, r), (r + r * math.cos(a0), r + r * math.sin(a0)), (r + r * math.cos(a1), r + r * math.sin(a1))],
                          fill=(255, 205, 40, 120))
            m = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(m).ellipse((0, 0, 2 * r, 2 * r), fill=255)
            m = m.filter(ImageFilter.GaussianBlur(120))
            a = np.array(sp)
            a[..., 3] = (a[..., 3].astype(np.float32) * np.array(m) / 255).astype(np.uint8)
            self._rayons = Image.fromarray(a)
        return self._rayons

    def confettis(self, img, n, dt):
        rnd = random.Random(n * 31)
        d = ImageDraw.Draw(img)
        cols = [(255, 215, 0), (255, 80, 90), (60, 200, 120), (70, 150, 255), (255, 140, 0), (255, 255, 255)]
        if n == 10:
            cols = [(255, 215, 0), (255, 235, 120), (255, 180, 0), (255, 255, 255)]
        for _ in range(150):
            x0 = rnd.uniform(-100, W + 100)
            d0 = rnd.uniform(0, 0.6)
            v = rnd.uniform(380, 700)
            u = dt - 0.25 - d0
            if u < 0:
                continue
            y = -40 + v * u + 60 * u * u
            if y > H + 40:
                continue
            x = x0 + 50 * math.sin(u * rnd.uniform(2, 5) + rnd.uniform(0, 6))
            a = u * rnd.uniform(4, 10) + rnd.uniform(0, 6)
            w, h = rnd.uniform(10, 18), rnd.uniform(6, 10) * abs(math.cos(a * 0.7)) + 2
            c, sn = math.cos(a), math.sin(a)
            pts = [(x + dx * c - dy * sn, y + dx * sn + dy * c) for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
            d.polygon(pts, fill=rnd.choice(cols))

    def check(self, img, t, dd, dt):
        n = dd["n"]
        ray = self.rayons().rotate(dt * 25, resample=Image.BILINEAR)
        V.colle_sc(img, ray, 1000, 420, V.pop(dt * 3) * (1.15 if n == 10 else 1.0))
        V.colle_sc(img, self.kik_big["cheer"], 400, 620 + 10 * math.sin(t * 2) - 18 * abs(math.sin(dt * 6)), V.pop(dt * 4))
        g = parle(self.reps, "grip", t)
        V.colle_sc(img, self.grip_sp(300), 1640, 640 + 10 * math.sin(t * 2 + 1) - (16 * abs(math.sin(t * 12)) if g else 0), V.pop(dt * 4 - 0.3))
        texte(img, (1000, 200), "CHECKPOINT", 64, WHITE, 7)
        sc = V.pop(dt * 4 - 0.3) * (1 + 0.04 * math.sin(t * 8))
        V.colle_sc(img, V.txt_sprite(f"{n}/{n}?", 230, YEL, 18), 1000, 420, sc)
        if dt > 0.9 and n in OUVERT:
            V.colle_sc(img, V.pilule_sp(f"COMMENT THE {n}TH FLAG!", 74, WHITE, RED), 1000, 630, V.pop((dt - 0.9) * 4))
            if dt > 1.8:
                V.colle_sc(img, V.pilule_sp("SUBSCRIBE", 64, WHITE, RED), 1000, 760, V.pop((dt - 1.8) * 4) * (1 + 0.05 * math.sin(t * 9)))
        elif dt > 0.9:
            if n == 10:
                V.colle_sc(img, V.pilule_sp("SUBSCRIBE", 96, WHITE, RED), 1000, 640, V.pop((dt - 0.9) * 4) * (1 + 0.05 * math.sin(t * 9)))
            else:
                V.colle_sc(img, V.pilule_sp(f"COMMENT \"{n}/{n}\"", 80, WHITE, RED), 1000, 640, V.pop((dt - 0.9) * 4))
        if dt > 1.5 and n in OUVERT:
            texte(img, (1000, 880), f"SUBSCRIBE IF YOU GOT {n}/{n}!", 54, WHITE, 6)
        elif dt > 1.5:
            texte(img, (1000, 820), CHECK[n], 60, WHITE, 7)
        self.confettis(img, n, dt)

    def hote(self, img, t, expr="determined"):
        sp = self.kik.get(expr, self.kik["determined"])
        k = parle(self.reps, "kik", t)
        V.colle_sc(img, sp, 150, 960 + 8 * math.sin(t * 2.2) - (14 * abs(math.sin(t * 13)) if k else 0),
                   1 + (0.05 * abs(math.sin(t * 13)) if k else 0))
        self.grip_coin(img, t)

    def grip_sp(self, w):
        if w not in self._grip:
            self._grip[w] = V.ombre_portee(self.grip.resize((w, round(w * self.grip.height / self.grip.width)), Image.LANCZOS), 8, 12, 8, 110)
        return self._grip[w]

    def grip_coin(self, img, t, x=1800, y=930, w=190):
        g = parle(self.reps, "grip", t)
        V.colle_sc(img, self.grip_sp(w), x, y + 8 * math.sin(t * 2.2 + 1) - (12 * abs(math.sin(t * 12)) if g else 0),
                   1 + (0.05 * abs(math.sin(t * 12)) if g else 0))

    def question(self, img, t, dd, dt):
        self.haut(img, dd["n"], dd["col"], dd["niv"])
        a, b = T_DESSIN
        u = (dt - a) / (b - a)
        ouvert = dd.get("ouvert")
        rev = (dt - T_REV) / 0.45 if dt >= T_REV and not ouvert else 0.0
        self.panneau(img, dd["rep"], max(0.0, u), rev)
        cx = 1500
        texte(img, (cx, 255), "LISTEN TO THE FLAG:", 50, WHITE, 6)
        texte(img, (cx, 320), "WHICH COUNTRY?", 62, YEL, 7)
        for i, c in enumerate(dd["choix"]):
            etat = "neutre"
            if dt >= T_REV + 0.35 and not ouvert:
                etat = "bon" if c == dd["rep"] else "faux"
            sc = V.pop((dt - 0.15 - i * 0.12) * 4)
            if c == dd["rep"] and etat == "bon":
                sc *= 1 + 0.05 * math.sin((dt - T_REV) * 10) * max(0, 1 - (dt - T_REV - 0.35) / 1.5)
            V.colle_sc(img, option_sp("ABC"[i], nom(c), etat), cx + 20, 470 + i * 118, sc)
        if a <= dt < T_REV:
            reste = b - dt
            n = max(1, min(5, int(math.ceil(reste / ((b - a) / 5)))))
            col = YEL if n > 2 else RED
            V.colle_sc(img, compte_sp(n, max(0.0, reste / (b - a)), col), cx, 880, 1 + 0.08 * max(0, 1 - ((dt - a) % ((b - a) / 5)) * 4))
        if ouvert and dt >= T_REV:
            u = dt - T_REV
            V.colle_sc(img, V.pilule_sp("COMMENT YOUR ANSWER!", 48, WHITE, RED), 1380, 860, V.pop(u * 4) * (1 + 0.05 * math.sin(t * 9)))
            texte(img, (1380, 945), "NO ANSWER THIS TIME...", 38, YEL, 5)
        elif dt >= T_REV + 0.35:
            u0 = dt - T_REV - 0.35
            th = dd["th"] - 0.35
            dit = parle(self.reps, "boule", t)
            bx, by = 1140, 905 - 14 * abs(math.sin(u0 * 7)) * (1 if dit else 0.3)
            sc = V.pop(u0 * 3.5) * (1 + (0.07 * abs(math.sin((u0 - th) * 11)) if dit else 0))
            V.colle_sc(img, boule_drapeau(dd["rep"], 92, dit and int((u0 - th) * 8) % 2 == 0), bx, by, sc,
                       rot=6 * math.sin(u0 * 3))
            if u0 >= th:
                V.colle_sc(img, bulle_sp(HELLO[dd["rep"]]), bx + 95 + bulle_sp(HELLO[dd["rep"]]).width / 2, by - 40,
                           V.pop((u0 - th) * 4))
        self.hote(img, t, "shocked" if ouvert and dt >= T_REV else
                  ("happy" if dt >= T_REV + 0.35 else ("shocked" if dt > b - 1.2 else "determined")))

    def intro(self, img, t, dt):
        texte(img, (W / 2, 120), "GUESS THE FLAG", 96, WHITE, 10)
        texte(img, (W / 2, 225), "BY ITS SOUND", 120, YEL, 12)
        texte(img, (W / 2, 312), "48 FLAGS · EASY TO IMPOSSIBLE", 46, WHITE, 6)
        # petit panneau central qui dessine le Danemark
        u = (dt - 2.0) / 4.5
        sub = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.panneau(sub, "DK", max(0.0, u), (dt - 7.0) / 0.5 if dt > 7.0 else 0.0)
        sub = sub.resize((int(W * 0.56), int(H * 0.56)), Image.LANCZOS)
        img.alpha_composite(sub, (int(W / 2 - (PX0 + PX1) / 2 * 0.56), int(640 - (PY0 + PY1) / 2 * 0.56)))
        kp = parle(self.reps, "kik", t)
        V.colle_sc(img, self.kik_big["happy"], 260, 640 + 10 * math.sin(t * 2) - (16 * abs(math.sin(t * 13)) if kp else 0), V.pop(dt * 3))
        g = self.grip.resize((300, round(300 * self.grip.height / self.grip.width)), Image.LANCZOS)
        gp = parle(self.reps, "grip", t)
        V.colle_sc(img, g, W - 260, 660 + 10 * math.sin(t * 2 + 1) - (16 * abs(math.sin(t * 12)) if gp else 0), V.pop(dt * 3 - 0.5))
        g14 = [a for a, f, q in self.reps if f == "g14.mp3" and a <= t]
        if g14 and t - g14[-1] > 0.2:
            u = t - g14[-1] - 0.2
            V.colle_sc(img, V.pilule_sp("STAY FOR THE BONUS FLAG!", 64, WHITE, RED), W / 2, 1000,
                       V.pop(u * 4) * (1 + 0.04 * math.sin(t * 9)))
        else:
            texte(img, (W / 2, 1010), "LISTEN · 3 COUNTRIES · 5 SECONDS", 48, YEL, 6)

    def carte(self, img, t, dd, dt):
        V.colle_sc(img, self.kik_big["cheer"], 420, 600 + 10 * math.sin(t * 2), V.pop(dt * 4))
        g = parle(self.reps, "grip", t)
        V.colle_sc(img, self.grip_sp(300), 1650, 640 + 10 * math.sin(t * 2 + 1) - (16 * abs(math.sin(t * 12)) if g else 0), V.pop(dt * 4 - 0.3))
        texte(img, (1000, 380), f"LEVEL {dd['k'] + 1}", 110, WHITE, 10)
        sc = V.pop(dt * 4 - 0.6)
        sp = V.txt_sprite(dd["niv"], 200 if len(dd["niv"]) < 8 else 160, dd["col"], 16)
        V.colle_sc(img, sp, 1000, 560, sc)
        q0 = dd["k"] * 12 + 1
        texte(img, (1000, 720), f"QUESTIONS {q0}-{q0 + 11}", 56, WHITE, 6)
        if dd["k"] == 2 and dt > 1.8:
            texte(img, (1000, 860), "IT GETS TOUGHER!", 64, YEL, 7)

    def bonus(self, img, t, dt):
        self.panneau(img, BONUS, max(0.0, (dt - 1.0) / 6.0))
        texte(img, (1500, 300), "BONUS!", 130, YEL, 12)
        texte(img, (1500, 420), "WHICH FLAG IS THIS?", 54, WHITE, 6)
        if dt > 7.5:
            texte(img, (1500, 560), "NO ANSWER THIS TIME...", 44, WHITE, 5)
            V.colle_sc(img, V.pilule_sp("COMMENT BELOW!", 64, WHITE, RED), 1500, 680, V.pop((dt - 7.8) * 4))
        self.hote(img, t, "determined")

    def score(self, img, t, dt):
        kp = parle(self.reps, "kik", t)
        V.colle_sc(img, self.kik_big["happy"], 380, 600 + 10 * math.sin(t * 2) - (16 * abs(math.sin(t * 13)) if kp else 0), V.pop(dt * 3))
        self.grip_coin(img, t, 1800, 900, 220)
        texte(img, (1240, 170), "HOW MANY DID YOU GET?", 84, YEL, 9)
        rangs = [("0-14", "TOURIST", WHITE), ("15-29", "TRAVELER", WHITE), ("30-45", "EXPLORER", WHITE), ("46-48", "FLAG GENIUS", YEL)]
        for i, (r, nm, c) in enumerate(rangs):
            sc = V.pop((dt - 0.6 - i * 0.35) * 4)
            V.colle_sc(img, V.pilule_sp(r, 44, WHITE, (40, 60, 120)), 960, 330 + i * 115, sc)
            if sc > 0.01:
                texte(img, (1100, 330 + i * 115), nm, 62, c, 7, "lm")
        if dt > 3.5:
            texte(img, (1240, 820), "COMMENT YOUR SCORE!", 72, WHITE, 8)
        if dt > 4.5:
            V.colle_sc(img, V.pilule_sp("SUBSCRIBE", 70, WHITE, RED), 1380, 950, V.pop((dt - 4.5) * 4) * (1 + 0.04 * math.sin(t * 9)))
            V.colle_sc(img, V.pilule_sp("LIKE", 70, WHITE, (40, 110, 255)), 1060, 950, V.pop((dt - 4.7) * 4))

    def image(self, t, seq):
        img = to_pil(self.base)
        for a, b, typ, dd in seq:
            if a <= t < b:
                dt = t - a
                getattr(self, {"q": "question", "intro": "intro", "carte": "carte", "bonus": "bonus", "score": "score",
                               "check": "check"}[typ])(img, t, *([dd, dt] if typ in ("q", "carte", "check") else [dt]))
                break
        return img.convert("RGB")


# ------------------------------------------------------------------ son
def ton(f, dur, vol=0.3, dec=8.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) * np.exp(-tt * dec) * vol).astype(np.float32)


def _sfx():
    rnd = np.random.default_rng(7)
    out = {}
    # « bonne reponse » : arpege brillant, timbre riche (s'entend bien sur un cell)
    br = np.zeros(int(0.9 * SR), np.float32)
    for k, f in enumerate((1047, 1319, 1568, 2093)):
        n0 = int(k * 0.07 * SR)
        tt = np.arange(int(0.6 * SR)) / SR
        w = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt))
        w *= np.exp(-tt * 6) * np.minimum(1, tt / 0.004)
        br[n0:n0 + len(w)] += (w * 0.22).astype(np.float32)
    out["bravo"] = br
    # pop de la boule : glissando vers le haut
    tt = np.arange(int(0.16 * SR)) / SR
    f = 260 * (1100 / 260) ** (tt / 0.12)
    out["pop"] = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 18) * 0.45).astype(np.float32)
    # applaudissements : petites claques de bruit filtre, denses puis qui s'eteignent
    ap = np.zeros(int(1.8 * SR), np.float32)
    for _ in range(90):
        t0 = rnd.beta(1.3, 3.0) * 1.6
        n = int(0.05 * SR)
        b = rnd.standard_normal(n).astype(np.float32)
        b = np.diff(b, prepend=0)                        # passe-haut simple
        b *= np.exp(-np.arange(n) / SR * rnd.uniform(60, 110))
        i = int(t0 * SR)
        ap[i:i + n] += b[:len(ap) - i] * rnd.uniform(0.03, 0.07) * (1 - t0 / 1.8)
    out["applaudit"] = ap

    def cuivre(f, dur, vol):
        tt = np.arange(int(dur * SR)) / SR
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * tt) * np.minimum(1, tt / 0.3)
        w = sum(np.sin(2 * np.pi * f * h * np.cumsum(vib) / SR) / h ** 1.2 for h in range(1, 9))
        env = np.minimum(1, tt / 0.02) * np.minimum(1, (dur - tt) / 0.08) * (0.75 + 0.25 * np.exp(-tt * 8))
        return (w * env * vol).astype(np.float32)

    def fanfare(notes):
        a = np.zeros(int(2.4 * SR), np.float32)
        for t0, f, dur in notes:
            c = cuivre(f, dur, 0.09) + cuivre(f * 1.5, dur, 0.03)
            i = int(t0 * SR)
            a[i:i + len(c)] += c[:len(a) - i]
        # coup de grosse caisse + cymbale sur la derniere note
        tl = notes[-1][0]
        tt = np.arange(int(0.5 * SR)) / SR
        kick = np.sin(2 * np.pi * 110 * (0.6 ** (tt * 8)) * tt * 3) * np.exp(-tt * 9) * 0.35
        cym = np.diff(rnd.standard_normal(int(1.4 * SR)), prepend=0) * np.exp(-np.arange(int(1.4 * SR)) / SR * 2.5) * 0.05
        i = int(tl * SR)
        a[i:i + len(kick)] += kick.astype(np.float32)[:len(a) - i]
        a[i:i + len(cym)] += cym.astype(np.float32)[:len(a) - i]
        return a

    out["fanfare"] = fanfare([(0.0, 392, 0.12), (0.14, 392, 0.12), (0.28, 392, 0.12), (0.44, 523, 0.9)])
    out["fanfare10"] = fanfare([(0.0, 523, 0.12), (0.14, 523, 0.12), (0.28, 523, 0.12), (0.44, 659, 0.2),
                                (0.66, 587, 0.12), (0.8, 659, 0.12), (0.96, 784, 1.1)])
    ov = np.zeros(int(3.2 * SR), np.float32)
    for _ in range(260):
        t0 = rnd.uniform(0, 2.6)
        n = int(0.05 * SR)
        b = np.diff(rnd.standard_normal(n).astype(np.float32), prepend=0)
        b *= np.exp(-np.arange(n) / SR * rnd.uniform(60, 110))
        i = int(t0 * SR)
        ov[i:i + n] += b[:len(ov) - i] * rnd.uniform(0.02, 0.05) * min(1, t0 / 0.3) * (1 - t0 / 3.2)
    out["ovation"] = ov
    return out


SFX = _sfx()


def piste(seq, total, rnd_trace):
    a = np.zeros(int((total + 1) * SR), np.float32)

    def add(t, s):
        i = int(t * SR)
        a[i:i + len(s)] += s[:max(0, len(a) - i)]

    for t0, t1, typ, dd in seq:
        if typ in ("q", "bonus") or typ == "intro":
            code = dd.get("rep") if typ == "q" else (BONUS if typ == "bonus" else "DK")
            d0, d1 = (t0 + T_DESSIN[0], t0 + T_DESSIN[1]) if typ == "q" else ((t0 + 1.0, t0 + 7.0) if typ == "bonus" else (t0 + 2.0, t0 + 6.5))
            tr = rnd_trace(code)
            n = int((d1 - d0) * SR)
            phase = 0.0
            out = np.zeros(n, np.float32)
            bloc = 441
            for k in range(0, n, bloc):
                u = k / n
                parts, pt = tr.jusqua(u)
                y = pt[1] if pt is not None else FH / 2
                f = 260 * 2 ** (2.0 * (1 - y / FH))
                tt = np.arange(bloc) / SR
                w = np.sin(phase + 2 * np.pi * f * tt) + 0.25 * np.sin(3 * (phase + 2 * np.pi * f * tt))
                out[k:k + bloc] = (w[:len(out[k:k + bloc])] * 0.16).astype(np.float32)
                phase = (phase + 2 * np.pi * f * bloc / SR) % (2 * np.pi)
            env = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.05 * SR))
            add(d0, out * env)
            if typ == "q":
                for k in range(5):
                    add(d0 + k * (d1 - d0) / 5, ton(1400 if k < 4 else 1800, 0.08, 0.18, 30))
                if dd.get("ouvert"):
                    add(t0 + T_REV + 0.1, np.concatenate([ton(294, 0.35, 0.3, 4), ton(262, 0.9, 0.3, 3)]))
                else:
                    add(t0 + T_REV + 0.3, SFX["bravo"])
                    add(t0 + T_REV + 0.45, SFX["applaudit"])
                    add(t0 + T_REV + 0.35, SFX["pop"])
        if typ == "check":
            add(t0 + 0.05, SFX["fanfare10"] if dd["n"] == 10 else SFX["fanfare"])
            add(t0 + 0.5, SFX["ovation"])
        if typ == "carte":
            for k, f in enumerate((523, 659, 784)):
                add(t0 + 0.4 + k * 0.09, ton(f, 0.5, 0.22, 5))
    return a


_DUR = {}


def duree(f):
    if f not in _DUR:
        p = os.path.join(VOIX, f)
        _DUR[f] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                       capture_output=True, text=True).stdout or 0) if os.path.exists(p) else 0.0
    return _DUR[f]


def repliques(seq):
    """[(debut, fichier, qui)] : Grip (g1..g13) pose les questions et annonce, Kik (k1..k50) donne les reponses."""
    out = []

    def suite(t, f, qui):
        out.append((t, f, qui))
        return t + duree(f) + 0.15

    for t0, t1, typ, dd in seq:
        if typ == "intro":
            t = suite(t0 + 0.4, "g1.mp3", "grip")
            t = suite(t, "k49.mp3", "kik")
            t = suite(t, "g2.mp3", "grip")
            suite(t + 0.2, "g14.mp3", "grip")
        elif typ == "carte":
            suite(t0 + 0.3, {1: "g4b.mp3", 2: "g5b.mp3"}.get(dd["k"], f"g{3 + dd['k']}.mp3"), "grip")
        elif typ == "check":
            f = f"c{dd['n']}.mp3"
            if dd["n"] in OUVERT and os.path.exists(os.path.join(VOIX, f"c{dd['n']}b.mp3")):
                f = f"c{dd['n']}b.mp3"        # « Comment the fifth flag! And subscribe if you got five out of five! »
            suite(t0 + 0.35, f, "grip")
        elif typ == "q":
            suite(t0 + 0.1, f"g{7 + (dd['n'] - 1) % 4}.mp3", "grip")
            if not dd.get("ouvert"):
                suite(t0 + T_REV + 0.35, f"k{dd['n']}.mp3", "kik")
                suite(t0 + T_REV + dd["th"], HELLO_VOIX[HELLO[dd["rep"]]], "boule")
        elif typ == "bonus":
            suite(t0 + 0.3, "g11.mp3", "grip")
        elif typ == "score":
            t = suite(t0 + 0.6, "g12.mp3", "grip")
            t = suite(t, "k50.mp3", "kik")
            suite(t, "g13.mp3", "grip")
    return out


def parle(reps, qui, t):
    for a, f, q in reps:
        if q == qui and a <= t < a + duree(f):
            return True
    return False


def voix_piste(seq, total):
    a = np.zeros(int((total + 1) * SR), np.float32)
    for t, f, _ in repliques(seq):
        p = os.path.join(VOIX, f)
        if not os.path.exists(p):
            continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        s = np.frombuffer(raw, np.float32) * 1.4
        i = int(t * SR)
        a[i:i + len(s)] += s[:max(0, len(a) - i)]
    return a


LIGNES = ["Every flag has its own sound. Listen, watch, and guess the country in five seconds!",
          "Level one. Easy!", "Level two. Medium!",
          "Level three. Hard! Halfway there... subscribe so you never miss a game!",
          "Level four. Impossible!",
          "Bonus! No answer this time. Which flag is this? Tell us in the comments!",
          "How many did you get? Comment your score, and subscribe for more!"]


def musique_piste(seq, total, reps):
    if not os.path.exists(MUSIQUE):
        print("pas de musique", MUSIQUE)
        return np.zeros(int((total + 1) * SR), np.float32)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MUSIQUE, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    m = np.frombuffer(raw, np.float32).copy()
    m /= max(1e-6, np.abs(m).max())
    n = int((total + 1) * SR)
    xf = int(2.0 * SR)                      # boucle avec fondu enchaine de 2 s
    out = np.zeros(n + len(m), np.float32)
    rampe = np.linspace(0, 1, xf, dtype=np.float32)
    pos = 0
    while pos < n:
        seg = m.copy()
        if pos > 0:
            seg[:xf] *= rampe
        seg[-xf:] *= rampe[::-1]
        out[pos:pos + len(seg)] += seg
        pos += len(m) - xf
    out = out[:n]
    # gain : 0.20 de base, 0.06 pendant le dessin (on doit entendre le son du drapeau), 0.10 sous les voix
    g = np.full(n // 441 + 1, 0.20, np.float32)
    def bas(a, b, v):
        g[int(a * 100):int(b * 100)] = np.minimum(g[int(a * 100):int(b * 100)], v)
    for t0, t1, typ, dd in seq:
        if typ == "q":
            bas(t0 + T_DESSIN[0] - 0.2, t0 + T_DESSIN[1] + 0.2, 0.06)
        elif typ == "bonus":
            bas(t0 + 0.8, t0 + 7.2, 0.06)
        elif typ == "intro":
            bas(t0 + 1.8, t0 + 6.7, 0.08)
    for a, f, q in reps:
        bas(a - 0.1, a + duree(f) + 0.1, 0.10)
    g = cv2.blur(g.reshape(1, -1), (25, 1)).ravel()      # transitions douces (0.25 s)
    env = np.repeat(g, 441)[:n]
    fin = int((total - 2.5) * SR)
    env[fin:] *= np.linspace(1, 0, n - fin, dtype=np.float32)
    return out * env


# compresseur + loudness YouTube : les effets et les hello ressortent sur un cell
FORT = "acompressor=threshold=-26dB:ratio=4:attack=5:release=150:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=9"


def rend(stills=None, out=None, fin=None):
    os.makedirs(OUT, exist_ok=True)
    seq, total = plan()
    R = Rendu()
    R.reps = repliques(seq)
    if stills:
        for t in stills:
            R.image(t, seq).save(f"{OUT}/s_{t:07.2f}.jpg", quality=88)
        print("total", round(total, 1))
        return
    son = piste(seq, total, R.trace) + voix_piste(seq, total) + musique_piste(seq, total, R.reps)
    son = np.clip(son / max(1.0, np.abs(son).max() / 0.95), -1, 1)
    wav = f"{OUT}/son.f32"
    son.astype(np.float32).tofile(wav)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                          "-pix_fmt", "yuv420p", "-af", FORT, "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-shortest", out], stdin=subprocess.PIPE)
    n = int((fin or total) * FPS)
    for i in range(n):
        p.stdin.write(R.image(i / FPS, seq).tobytes())
        if i % 900 == 0:
            print("image", i, "/", n, flush=True)
    p.stdin.close()
    p.wait()
    print("ok", out, round(total, 1))


def miniature(out=None):
    """Miniature 16:9 : panneau avec le contour du Canada en train d'etre dessine, ondes sonores, titre, Kik et Grip."""
    out = out or f"{OUT}/Miniature_Guess_The_Flag_By_Its_Sound.jpg"
    R = Rendu()
    img = to_pil(R.base)
    sub = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    R.panneau(sub, "CA", 0.78)
    sub = sub.crop((PX0 - 20, PY0 - 20, PX1 + 30, PY1 + 30))
    sub = sub.resize((int(sub.width * 0.95), int(sub.height * 0.95)), Image.LANCZOS).rotate(3, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(sub, (40, 250))
    d = ImageDraw.Draw(img)
    # ondes sonores autour du panneau
    rnd = random.Random(5)
    for i in range(26):
        x = 60 + i * 36
        hgt = 30 + 90 * abs(math.sin(i * 0.55)) + rnd.uniform(0, 30)
        d.rounded_rectangle((x, 200 - hgt / 2, x + 20, 200 + hgt / 2), radius=10, fill=(90, 200, 255), outline=BLACK, width=4)
    texte(img, (1430, 150), "GUESS THE FLAG", 112, WHITE, 12)
    texte(img, (1430, 290), "BY ITS SOUND", 150, YEL, 15)
    V.colle_sc(img, V.pilule_sp("48 FLAGS", 74, WHITE, RED), 1230, 430, 1, rot=-4)
    V.colle_sc(img, V.pilule_sp("EASY > IMPOSSIBLE", 50, WHITE, (40, 60, 140)), 1680, 440, 1, rot=3)
    V.colle_sc(img, R.kik_big["happy"].resize((360, round(360 * R.kik_big["happy"].height / R.kik_big["happy"].width))), 1230, 790)
    V.colle_sc(img, V.kik("shocked", 360), 1230, 790)
    V.colle_sc(img, R.grip_sp(330), 1660, 770)
    img.convert("RGB").save(out, quality=92)
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "test":
        rend(stills=[float(x) for x in sys.argv[2:]])
    elif cmd == "extrait":
        seq, total = plan()
        rend(out=f"{OUT}/extrait.mp4", fin=float(sys.argv[2]) if len(sys.argv) > 2 else 40)
    elif cmd == "audio":
        # refait seulement la piste son (ex. quand la musique arrive) et la colle sur la video deja rendue
        seq, total = plan()
        R = Rendu()
        R.reps = repliques(seq)
        son = piste(seq, total, R.trace) + voix_piste(seq, total) + musique_piste(seq, total, R.reps)
        son = np.clip(son / max(1.0, np.abs(son).max() / 0.95), -1, 1)
        son.astype(np.float32).tofile(f"{OUT}/son.f32")
        src = f"{OUT}/guess_the_flag_by_its_sound.mp4"
        dst = f"{OUT}/guess_the_flag_by_its_sound_musique.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{OUT}/son.f32",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", FORT, "-c:a", "aac", "-b:a", "160k", "-shortest", dst], check=True)
        print("ok", dst)
    elif cmd == "mini":
        print(miniature())
    elif cmd == "go":
        rend(out=f"{OUT}/guess_the_flag_by_its_sound.mp4")
    else:
        print(__doc__)
