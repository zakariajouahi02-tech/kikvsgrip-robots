#!/usr/bin/env python3
"""Kik vs Grip : la longue « Kik parie contre Grip » (11 regles, 16:9 natif), 24 dec. 2026.

  python3 flag_v3_longue_v2.py test   images de controle de chaque type de segment (planche)
  python3 flag_v3_longue_v2.py go     tout : intro, 3 rounds classiques, bascule, 7 rounds avec pari, mort subite, assemblage

Demande de Zak : la longue doit CHANGER en cours de route (sinon c'est 10 Shorts colles). Donc :
  rounds 1 a 3 classiques, puis Kik parie avant chaque regle (3 drapeaux, 1 survit), score a l'ecran, round 7 compte double,
  round 11 = mort subite, le perdant est « deleted ». Compteur FLAGS LEFT avec le vrai chiffre.

Verifications (contenu/LONGUE_V2_SCRIPT.md, depot prive) :
  ordre black, sun, bird, weapon, plant, triangle, circle, 3 stripes, yellow, blue : le compteur baisse a chaque round.
  Derniere regle WHITE (et pas RED : le Pakistan, pays exclu, n'a pas de rouge). Des 11 drapeaux restants, seul le Maroc
  n'a pas de blanc (Factbook + dessin officiel, regardes un par un). Compteur = drapeaux du jeu (sans pays_exclus).
Modules des regles : episodes/flag_v3_wide.py, inchanges (memes voix). Voix nouvelles : episodes/voix_v2_longue/ (Harry, Jessica).
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import flag_v3_longue as B  # noqa: E402
import v2_script as SC  # noqa: E402

F = B.F
W, H, FPS, SR, TEMPO = B.W, B.H, B.FPS, B.SR, B.TEMPO
B.OUT = OUT = "/tmp/w/longue2"
WIDE = B.WIDE
V2 = os.path.join(B.EPIS, "voix_v2_longue")
YEL, WHITE, BLACK, RED, GREEN = B.YEL, B.WHITE, B.BLACK, B.RED, B.GREEN
NAVY = (30, 50, 110)
NOMS = F.DATA["noms"]
TXT = dict(SC.GRIP + SC.KIK)

REGLES = [("BLACK", "black"), ("A SUN", "sun"), ("A BIRD", "bird"), ("A WEAPON", "weapon"), ("A PLANT", "plant"),
          ("A TRIANGLE", "triangle"), ("A CIRCLE", "circle"), ("3 STRIPES", "stripes"), ("YELLOW", "yellow"), ("BLUE", "blue")]
_CLES = [F.VARIANTES[v]["cle"] for _, v in REGLES]
_FIX = {"three": {"CI", "LV", "MG"}, "triangle3": {"BH", "QA"}}
_reste = set(NOMS) - F.EXCLUS
RESTE = [len(_reste)]
for _k in _CLES:
    _reste -= set(F.DATA[_k]) | _FIX.get(_k, set())
    RESTE.append(len(_reste))
FINALISTES = ["CH", "DK", "ID", "PL", "MC", "GE", "SG", "TO", "DZ", "MV", "MA"]     # ordre dit par Grip, le Maroc reste
assert _reste == set(FINALISTES), sorted(_reste)
assert RESTE == [179, 126, 116, 112, 109, 101, 89, 80, 50, 28, 11], RESTE
RESTE.append(1)
# paris : round -> (3 drapeaux, choix de Kik). Verifie : un seul des 3 passe la regle.
PARIS = {4: (["GT", "CH", "MZ"], 0), 5: (["MX", "IE", "GD"], 1), 6: (["NI", "EG", "JM"], 0), 7: (["UG", "DZ", "KR"], 1),
         8: (["AR", "ID", "IE"], 0), 9: (["EG", "JP", "PT"], 1), 10: (["IN", "CA", "PT"], 0)}
SCORE = {3: (0, 0)}                                   # (Kik, Grip) apres chaque round
for _n, (_c, _i) in PARIS.items():
    _regle = set(F.DATA[_CLES[_n - 1]]) | _FIX.get(_CLES[_n - 1], set())
    assert sum(c not in _regle for c in _c) == 1, (_n, _c)
    _gagne = _c[_i] not in _regle
    _k, _g = SCORE[_n - 1]
    SCORE[_n] = (_k + (2 if _n == 7 else 1), _g) if _gagne else (_k, _g + 1)
assert SCORE[10] == (4, 4), SCORE
NOM_COURT = {"KR": "SOUTH KOREA", "CH": "SWITZERLAND", "MV": "MALDIVES"}


def nom(c):
    return NOM_COURT.get(c, NOMS[c].upper())


# ------------------------------------------------------------------ outils
_cache = {}


def vx(n):
    d = B.VOIX if (n[0] == "r" and n[1:].isdigit()) else V2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{d}/{n}.mp3", "-af", f"atempo={TEMPO}", "-f", "f32le", "-ac", "1",
                          "-ar", str(SR), "-"], capture_output=True).stdout
    assert raw, n
    return np.frombuffer(raw, dtype=np.float32)


def seq(noms, t0=0.25, gap=0.16):
    """Enchaine des repliques : {nom: (debut, duree)} + pistes pour rend_segment + fin."""
    t, tl, pistes = t0, {}, []
    for n in noms:
        p = vx(n)
        d = len(p) / SR
        tl[n] = (t, d)
        pistes.append((t, p))
        t += d + gap
    return tl, pistes, t


def tph(tl, n, bout, dernier=False):
    """Instant ou la replique n arrive au mot « bout » (proportion des caracteres)."""
    txt = TXT[n]
    i = txt.rfind(bout) if dernier else txt.find(bout)
    assert i >= 0, (n, bout)
    t, d = tl[n]
    return t + d * i / len(txt)


def qui(tl, t):
    for n, (a, d) in tl.items():
        if a <= t <= a + d + 0.05:
            return "k" if n.startswith("k_") else "g"
    return ""


def put(im, sp, cx, cy, sc=1.0, rot=0, alpha=1.0):
    if sc <= 0.02 or alpha <= 0.02:
        return
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(sc - 1) > 0.01:
        sp = sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.BILINEAR)
    if alpha < 0.99:
        sp = sp.copy()
        sp.putalpha(sp.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(cx - sp.width / 2), int(cy - sp.height / 2)
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(sp.width, W - x), min(sp.height, H - y)
    if x1 <= x0 or y1 <= y0:
        return
    if (x0, y0, x1, y1) != (0, 0, sp.width, sp.height):
        sp = sp.crop((x0, y0, x1, y1))
    im.alpha_composite(sp, (x + x0, y + y0))


def grip(expr, b, h):
    k = ("g", expr, b, h)
    if k not in _cache:
        _cache[k] = F.grip(expr, b, h)
    return _cache[k]


def kik(expr, w):
    k = ("k", expr, w)
    if k not in _cache:
        _cache[k] = F.kik(expr, w)
    return _cache[k]


def carte(c, w):
    k = ("c", c, w)
    if k not in _cache:
        _cache[k] = F.ombre_portee(F.carte_drapeau(c, w, max(10, w // 15), max(6, w // 30)), 10, 12, 8, 130)
    return _cache[k]


def tampon(txt, size, col, rot=-12):
    k = ("t", txt, size, col, rot)
    if k not in _cache:
        _cache[k] = F.tampon(txt, size, col, rot)
    return _cache[k]


def persos(im, t, b, parle, g_expr="smug", k_expr="happy", gx=165, gy=800, kx=1755, ky=835, gh=380, kw=210, g_alpha=1.0):
    """Grip a gauche, Kik a droite. Celui qui parle ouvre la bouche (Kik : bouche ouverte = cheer) et saute un peu."""
    put(im, grip(g_expr, b if parle == "g" else 0, gh), gx, gy + 6 * math.sin(t * 5) - (10 * abs(math.sin(t * 9)) if parle == "g" else 0),
        alpha=g_alpha)
    ke = ("cheer" if b else k_expr) if parle == "k" else k_expr
    put(im, kik(ke, kw), kx, ky - (34 * abs(math.sin(t * 10)) if parle == "k" else 4 * math.sin(t * 4)))


def tableau(im, sc, cx, cy, size=44, u=1.0):
    k, g = sc
    put(im, F.pilule_sp(f"KIK {k}  -  {g} GRIP", size, WHITE, NAVY), cx, cy, F.pop(u))


def compteur(im, val, cx, cy, size=120, col=WHITE):
    put(im, F.txt_sprite("FLAGS LEFT", int(size * 0.36), WHITE, 8), cx, cy - size * 0.72)
    put(im, F.txt_sprite(str(val), size, col, 16), cx, cy)


def flash(im, t, d=0.12, a=210):
    if t < d:
        return Image.alpha_composite(im, Image.new("RGBA", (W, H), (255, 255, 255, int(a * (1 - t / d)))))
    return im


# ------------------------------------------------------------------ intro : l'Allemagne fond (image du Short viral BLACK)
def intro(stills=None):
    tl, pistes, fin = seq(["g_intro"])
    dur = fin + 0.35
    fw = 640
    fl0 = F.FD.flag_img("DE", fw).convert("RGBA")
    a0 = np.asarray(fl0)
    noir = (a0[..., 0] < 70) & (a0[..., 1] < 70) & (a0[..., 2] < 70)
    hh, ww = noir.shape
    yy, xx = np.mgrid[0:hh, 0:ww]
    bas_noir = int(np.max(np.where(noir.any(axis=1))[0])) + 1
    masque = Image.new("L", (ww, hh), 0)
    ImageDraw.Draw(masque).rounded_rectangle((0, 0, ww - 1, hh - 1), radius=30, fill=255)
    t_r = tph(tl, "g_intro", "Eleven rules")
    t_b = tph(tl, "g_intro", "Break just one")
    t_k = tph(tl, "g_intro", "From round four")
    t_d = tph(tl, "g_intro", "The loser")
    t_q = tph(tl, "g_intro", "So...")
    cx, cy = W / 2, 560

    def drapeau(t):
        niveau = (bas_noir + 30) * F.ease((t - 0.2) / 2.6) + 10 * np.sin(xx / 60.0 + t * 4) + 5 * np.sin(xx / 21.0 - t * 6)
        arr = a0.copy()
        arr[noir & (yy < niveau)] = (228, 232, 240, 255)
        fl = Image.fromarray(arr)
        fl.putalpha(masque)
        c = Image.new("RGBA", (ww + 48, hh + 48), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle((0, 0, ww + 47, hh + 47), radius=46, fill=WHITE)
        d.rounded_rectangle((8, 8, ww + 39, hh + 39), radius=40, fill=BLACK)
        c.alpha_composite(fl, (24, 24))
        return c

    def image(t, b):
        im = B.fond()
        put(im, drapeau(t), cx, cy, F.pop(t * 5))
        d = ImageDraw.Draw(im)
        bas = cy + hh / 2 + 20
        for k, (x, l) in enumerate(((-230, 80), (-110, 130), (20, 60), (140, 110), (250, 70))):
            u = min(max((t - 0.5 - 0.25 * k) / 1.6, 0), 1) if t < t_k else 0
            if u > 0:
                d.rounded_rectangle((cx + x - 10, bas - 8, cx + x + 10, bas + l * u), radius=10, fill=(20, 20, 26))
                d.ellipse((cx + x - 17, bas + l * u - 6, cx + x + 17, bas + l * u + 38), fill=(20, 20, 26), outline=WHITE, width=3)
        if t >= t_r:
            put(im, F.txt_sprite("11 RULES", 150, YEL, 18), W / 2, 100, F.pop((t - t_r) * 5) * (1 + 0.03 * math.sin(t * 8)))
        if t >= t_b:
            put(im, F.pilule_sp("BREAK ONE = YOUR FLAG IS GONE FOR GOOD", 46, WHITE, RED), W / 2, 228, F.pop((t - t_b) * 5))
        if t >= t_k:
            put(im, F.pilule_sp("FROM ROUND 4: KIK BETS AGAINST GRIP", 46, WHITE, NAVY), W / 2, 895, F.pop((t - t_k) * 5))
        if t_d <= t < t_q:
            put(im, tampon("LOSER = DELETED", 92, RED, -8), cx, cy, F.pop((t - t_d) * 5))
        if t >= t_q:
            put(im, F.pilule_sp("WILL A SINGLE FLAG SURVIVE?", 70, WHITE, GREEN), W / 2, 1000, F.pop((t - t_q) * 5) * (1 + 0.03 * math.sin(t * 9)))
        persos(im, t, b, "g", "smug", "shocked" if t < t_k else "determined")
        return flash(im, t)

    sons = [(0.0, B.whoosh()), (0.05, B.boum(0.4)), (t_r, B.ton(660, 0.2, 0.25, 12)), (t_b, B.boum(0.3)), (t_k, B.whoosh(0.3, 0.25)),
            (t_d, B.boum(0.55)), (t_q, B.ton(880, 0.3, 0.3, 9))]
    return B.rend_segment("seg_intro", dur, image, pistes, sons, stills=stills)


# ------------------------------------------------------------------ carton « ROUND n » avec le compteur chiffre
MOT = {7: "DOUBLE POINTS THIS ROUND!", 10: "THE LAST BET!", 11: "SUDDEN DEATH!"}


def carton(n, stills=None):
    v = f"r{n}" if n <= 9 else f"g_c{n}"
    tl, pistes, fin = seq([v], t0=0.2)
    dur = fin + 0.95
    avant, apres = (RESTE[n - 2], RESTE[n - 1]) if n >= 2 else (RESTE[0], RESTE[0])

    def image(t, b):
        im = B.fond()
        F.eclats(im, W / 2, 330, 400 + 12 * math.sin(t * 10), 16)
        put(im, F.txt_sprite(f"ROUND {n}", 270, YEL, 26), W / 2, 330, F.pop(t * 6) * (1 + 0.04 * math.sin(t * 12)), rot=int(3 * math.sin(t * 14)))
        put(im, F.pilule_sp(f"RULE {n}/11", 84, WHITE, RED), W / 2, 590, F.pop((t - 0.15) * 5))
        if MOT.get(n) and t >= 0.35:
            put(im, F.txt_sprite(MOT[n], 56, WHITE, 10), W / 2, 690, F.pop((t - 0.35) * 5))
        u = F.ease((t - 0.35) / 0.8)
        val = round(avant + (apres - avant) * u)
        compteur(im, val, W / 2, 860, 130, WHITE if u >= 1 or n == 1 else YEL)
        if n >= 2 and t >= 0.35:
            put(im, F.pilule_sp(f"-{avant - apres}", 54, WHITE, RED), W / 2 + 290, 850, F.pop((t - 0.35) * 5))
        dr = ImageDraw.Draw(im)
        for k in range(11):
            x = W / 2 - 5 * 78 + k * 78
            col = GREEN if k < n - 1 else (YEL if k == n - 1 else NAVY)
            r = 28 if k == n - 1 else 22
            dr.ellipse((x - r - 6, 1010 - r - 6, x + r + 6, 1010 + r + 6), fill=BLACK)
            dr.ellipse((x - r, 1010 - r, x + r, 1010 + r), fill=col)
            dr.text((x, 1012), str(k + 1), font=F.font(28 if k == n - 1 else 22), fill=BLACK if k <= n - 1 else WHITE, anchor="mm")
        persos(im, t, b, "g", "smug", "cheer" if n < 4 else "determined", gx=200, gy=640, kx=1720, ky=680, gh=420, kw=250)
        if n >= 4 and n <= 11:
            tableau(im, SCORE[min(n - 1, 10)], 1640, 90, 44)
        return flash(im, t)

    sons = [(0.0, B.whoosh(0.3, 0.3)), (0.04, B.boum()), (fin, B.ton(1175, 0.2, 0.25, 12))]
    if n >= 2:
        sons += [(0.35 + 0.08 * j, B.ton(900 - 40 * j, 0.06, 0.12, 30)) for j in range(9)]
    return B.rend_segment(f"seg_round_{n}", dur, image, pistes, sons, stills=stills)


# ------------------------------------------------------------------ bascule apres le round 3 : subscribe 1 + la regle du pari
def bascule(stills=None):
    tl, pistes, fin = seq(["g_twist", "g_regle"], gap=0.35)
    dur = fin + 0.5
    t_s = tph(tl, "g_twist", "Subscribe")
    t_c = tph(tl, "g_twist", "because now")
    t2 = tl["g_regle"][0]
    t_p = tph(tl, "g_regle", "Before every rule")
    t_ok = tph(tl, "g_regle", "Right,")
    t_ko = tph(tl, "g_regle", "Wrong,")
    t_l = tph(tl, "g_regle", "And the loser")

    def image(t, b):
        im = B.fond()
        if t < t2:
            put(im, F.txt_sprite("3 RULES DOWN", 150, YEL, 18), W / 2, 150, F.pop(t * 5))
            put(im, F.pilule_sp(f"{RESTE[0] - RESTE[3]} FLAGS GONE", 80, WHITE, RED), W / 2, 350, F.pop((t - 0.4) * 5))
            compteur(im, RESTE[3], W / 2, 580, 150)
            if t >= t_s:
                u = t - t_s
                put(im, F.pilule_sp("SUBSCRIBE", 100, WHITE, RED), W / 2, 800, F.pop(u * 4) * (1 - 0.06 * (0.5 + 0.5 * math.sin(u * 14))))
            if t >= t_c:
                put(im, F.txt_sprite("NOW THE GAME CHANGES...", 70, WHITE, 12), W / 2, 960, F.pop((t - t_c) * 5))
            persos(im, t, b, "g", "smug", "happy", gy=700, ky=740, gh=420, kw=250)
            return flash(im, t)
        u = t - t2
        F.eclats(im, W / 2, 170, 330 + 10 * math.sin(t * 10), 14)
        put(im, F.txt_sprite("KIK'S BET!", 190, YEL, 22), W / 2, 170, F.pop(u * 5) * (1 + 0.03 * math.sin(t * 10)))
        if t >= t_p:
            put(im, F.pilule_sp("KIK PICKS 1 FLAG THAT SURVIVES", 62, WHITE, NAVY), W / 2, 400, F.pop((t - t_p) * 5))
        if t >= t_ok:
            put(im, F.pilule_sp("RIGHT = +1 KIK", 70, WHITE, GREEN), W / 2 - 330, 560, F.pop((t - t_ok) * 5))
        if t >= t_ko:
            put(im, F.pilule_sp("WRONG = +1 GRIP", 70, WHITE, RED), W / 2 + 330, 560, F.pop((t - t_ko) * 5))
        if t >= t_l:
            put(im, tampon("LOSER GETS DELETED", 84, RED, -5), W / 2, 760, F.pop((t - t_l) * 5))
        tableau(im, (0, 0), W / 2, 965, 70, (u - 0.3) * 4)
        persos(im, t, b, "g", "smug", "determined", gy=760, ky=800, gh=400, kw=240)
        return flash(im, u, 0.15, 240)

    sons = [(0.0, B.whoosh()), (0.4, B.boum(0.4)), (t_s, B.ton(1568, 0.5, 0.25, 7) + B.ton(2093, 0.5, 0.12, 7)), (t2, B.whoosh(0.3, 0.3)),
            (t2 + 0.04, B.boum()), (t_ok, B.ton(1047, 0.25, 0.25, 10)), (t_ko, B.ton(220, 0.3, 0.3, 9)), (t_l, B.boum(0.55))]
    return B.rend_segment("seg_bascule", dur, image, pistes, sons, stills=stills)


# ------------------------------------------------------------------ carton de pari (avant le module)
def pari(n, stills=None):
    codes, choix = PARIS[n]
    toi = "g_toi1" if n % 2 == 0 else "g_toi2"
    tl, pistes, fin = seq([f"g_b{n}", f"k_b{n}", toi], gap=0.22)
    dur = fin + 0.45
    gb = f"g_b{n}"
    t_regle = tph(tl, gb, "Next rule")
    mots = {"KR": "South Korea"}
    t_c = [tph(tl, gb, mots.get(c, NOMS[c].split()[0]), dernier=True) for c in codes]
    t_k = tl[f"k_b{n}"][0]
    t_toi = tl[toi][0]
    t321 = [tph(tl, toi, "Three, two", True), tph(tl, toi, "two, one", True), tph(tl, toi, "one!", True)]
    xs = [500, 960, 1420]
    cyc = 540
    wc = 330
    hc = wc * 3 // 4

    def image(t, b):
        im = B.fond()
        put(im, F.txt_sprite("KIK'S BET", 120, YEL, 16), W / 2, 85, F.pop(t * 5))
        if n == 7:
            put(im, tampon("x2 DOUBLE POINTS", 50, RED, -7), 330, 110, F.pop((t - 0.1) * 5) * (1 + 0.04 * math.sin(t * 10)))
        if n == 10:
            put(im, tampon("LAST BET", 54, RED, -7), 330, 110, F.pop((t - 0.1) * 5))
        tableau(im, SCORE[n - 1], 1620, 80, 42)
        if t >= t_regle:
            put(im, F.pilule_sp(f"NEXT RULE: {REGLES[n - 1][0]}", 64, WHITE, RED), W / 2, 225, F.pop((t - t_regle) * 5))
        dr = ImageDraw.Draw(im)
        for i, c in enumerate(codes):
            if t < t_c[i]:
                continue
            x = xs[i]
            pris = i == choix and t >= t_k + 0.35
            s = F.pop((t - t_c[i]) * 6) * (1.1 + 0.02 * math.sin(t * 9) if pris else 1.0)
            if pris:
                g = 26 + 6 * math.sin(t * 10)
                dr.rounded_rectangle((x - wc * 0.53 - g, cyc - hc * 0.55 - g, x + wc * 0.53 + g, cyc + hc * 0.55 + g), 40, fill=YEL, outline=BLACK, width=8)
            put(im, carte(c, wc), x, cyc, s)
            dr = ImageDraw.Draw(im)
            bx, by = x - wc / 2 + 6, cyc + hc / 2 + 62
            dr.ellipse((bx - 44, by - 44, bx + 44, by + 44), fill=BLACK)
            dr.ellipse((bx - 36, by - 36, bx + 36, by + 36), fill=YEL)
            dr.text((bx, by + 3), str(i + 1), font=F.font(56), fill=BLACK, anchor="mm")
            nm = nom(c)
            put(im, F.txt_sprite(nm, 44 if len(nm) < 11 else 34, WHITE, 9), x + 40, cyc + hc / 2 + 62)
            if pris:
                put(im, F.pilule_sp("KIK'S PICK", 46, WHITE, NAVY), x, cyc - hc / 2 - 92, F.pop((t - t_k - 0.35) * 5))
        if t_c[2] + 0.5 <= t < t_toi:
            put(im, F.txt_sprite("ONLY ONE IS SAFE. WHICH ONE?", 62, WHITE, 11), W / 2, 880, F.pop((t - t_c[2] - 0.5) * 5))
        if t >= t_toi:
            put(im, F.pilule_sp("AND YOU? TYPE 1, 2 OR 3!", 60, WHITE, GREEN), W / 2 - 150, 930, F.pop((t - t_toi) * 5))
            for j, tt in enumerate(t321):
                if tt <= t < (t321[j + 1] if j < 2 else tt + 0.7):
                    put(im, F.txt_sprite(str(3 - j), 200, YEL, 20), W / 2 + 430, 920, F.pop((t - tt) * 7))
        p = qui(tl, t)
        persos(im, t, b, p, "smug", "determined")
        return flash(im, t)

    sons = [(0.0, B.whoosh(0.3, 0.3)), (0.04, B.boum(0.4))] + [(tt, B.ton(520 + 90 * i, 0.16, 0.25, 14)) for i, tt in enumerate(t_c)]
    sons += [(t_k + 0.35, B.ton(1047, 0.3, 0.28, 8) + B.ton(1319, 0.3, 0.14, 8))]
    sons += [(tt, B.ton(700 if j < 2 else 1100, 0.22, 0.3, 10)) for j, tt in enumerate(t321)]
    return B.rend_segment(f"seg_pari_{n}", dur, image, pistes, sons, stills=stills)


# ------------------------------------------------------------------ carton de resultat (apres le module)
def resultat(n, stills=None):
    codes, choix = PARIS[n]
    c = codes[choix]
    lignes = [f"g_r{n}", f"k_r{n}"] + (["g_sub2"] if n == 7 else []) + (["g_share"] if n == 9 else [])
    tl, pistes, fin = seq(lignes, gap=0.2)
    dur = fin + 0.5
    gagne = SCORE[n][0] > SCORE[n - 1][0]
    gr = f"g_r{n}"
    t_st = tph(tl, gr, "is safe" if gagne else "is out")
    t_sc = t_st + 0.55
    t_x = tl[lignes[2]][0] if len(lignes) > 2 else None
    pts = SCORE[n][0] - SCORE[n - 1][0]
    plus = f"+{pts} KIK" if gagne else "+1 GRIP"

    def image(t, b):
        im = B.fond()
        put(im, F.txt_sprite(f"KIK PICKED {nom(c)}", 80, WHITE, 12), W / 2, 90, F.pop(t * 5))
        put(im, carte(c, 540), W / 2, 420, F.pop(t * 5))
        if t >= t_st:
            put(im, tampon("SAFE!" if gagne else "OUT!", 150, GREEN if gagne else RED, -10), W / 2 + 40, 420, F.pop((t - t_st) * 5))
        if t_x is None or t < t_x:
            if t >= t_sc:
                put(im, F.pilule_sp(plus, 76, WHITE, GREEN if gagne else RED), W / 2, 790, F.pop((t - t_sc) * 5))
        elif n == 7:
            u = t - t_x
            put(im, F.pilule_sp("SUBSCRIBE", 90, WHITE, RED), W / 2, 780, F.pop(u * 4) * (1 - 0.06 * (0.5 + 0.5 * math.sin(u * 14))))
            put(im, F.txt_sprite("TEAM KIK OR TEAM GRIP? COMMENT!", 44, WHITE, 9), W / 2, 880, F.pop((u - 0.3) * 5))
        else:
            put(im, F.pilule_sp("SEND THIS TO A FRIEND", 76, WHITE, NAVY), W / 2, 780, F.pop((t - t_x) * 5))
            put(im, F.txt_sprite("...WHOSE FLAG IS ALREADY GONE", 44, WHITE, 9), W / 2, 880, F.pop((t - t_x - 0.3) * 5))
        tableau(im, SCORE[n] if t >= t_sc else SCORE[n - 1], W / 2, 985, 72, 1.0 if t < t_sc else (t - t_sc) * 4 + 0.36)
        if t < t_st:
            ge, ke = "squint", "determined"
        else:
            ge, ke = ("grumpy", "cheer") if gagne else ("smug", "shocked")
        persos(im, t, b, qui(tl, t), ge, ke, gy=760, ky=800, gh=410, kw=240)
        return flash(im, t)

    sons = [(0.0, B.whoosh(0.3, 0.3)), (t_st, B.boum(0.6))]
    sons += [(t_sc + j * 0.09, B.ton(f, 0.4, 0.24, 7)) for j, f in enumerate((659, 784, 1047) if gagne else (330, 262, 196))]
    if t_x is not None:
        sons += [(t_x, B.ton(1568, 0.5, 0.22, 7))]
    return B.rend_segment(f"seg_resultat_{n}", dur, image, pistes, sons, stills=stills)


# ------------------------------------------------------------------ mort subite : WHITE, le Maroc reste, Grip est deleted
GRILLE = [(610 + c * 270, 345 + r * 215) for r in range(3) for c in range(4)][:11]


def finale(stills=None):
    tl, pistes, t_parle = seq(["g_fin1", "k_fin1", "g_fin2", "g_fin3", "g_fin4", "k_fin2", "g_fin5", "k_fin3"], gap=0.28)
    t_fin = t_parle + 1.2
    dur = t_fin + 10.5                                   # 10 s de place libre pour l'ecran de fin
    t_k1 = tl["k_fin1"][0]
    t_g2 = tl["g_fin2"][0]
    t_w = tph(tl, "g_fin2", "white!")
    mots = ["Switzerland", "Denmark", "Indonesia", "Poland", "Monaco", "Georgia", "Singapore", "Tonga", "Algeria", "the Maldives"]
    t_out = [tph(tl, "g_fin3", m) + 0.25 for m in mots]
    t_g4 = tl["g_fin4"][0]
    t_k2 = tl["k_fin2"][0]
    t_g5 = tl["g_fin5"][0]
    t_del = tl["g_fin5"][0] + tl["g_fin5"][1] * 0.75
    t_k3 = tl["k_fin3"][0]
    t_com = tph(tl, "k_fin3", "Which round")
    t_sub = tph(tl, "k_fin3", "And subscribe")
    cw = 210
    gris = {}
    for c in FINALISTES[:10]:
        g = carte(c, cw).copy()
        g.putalpha(g.getchannel("A").point(lambda v: int(v * 0.3)))
        gris[c] = g
    st = tampon("OUT!", 60, RED, -12)

    def image(t, b):
        im = B.fond()
        p = qui(tl, t)
        if t < t_k2:                                     # ---- la grille des 11
            nb = 11 - sum(t >= x for x in t_out)
            if t < t_w:
                put(im, F.txt_sprite("ONLY 11 FLAGS LEFT", 96, YEL, 14), W / 2 + 60, 95, F.pop(t * 5))
            else:
                put(im, F.pilule_sp("LAST RULE: IF YOUR FLAG HAS WHITE... OUT!", 50, WHITE, RED), 1090, 95, F.pop((t - t_w) * 5))
                compteur(im, nb, 1760, 400, 120, RED if nb > 1 else GREEN)
            dr = ImageDraw.Draw(im)
            for k, c in enumerate(FINALISTES):
                x, y = GRILLE[k]
                sorti = k < 10 and t >= t_out[k]
                if c == "MA" and t >= t_g4:
                    g = 16 + 6 * math.sin(t * 10)
                    dr.rounded_rectangle((x - cw * 0.62 - g, y - cw * 0.47 - g, x + cw * 0.62 + g, y + cw * 0.47 + g), 30, fill=YEL, outline=BLACK, width=7)
                put(im, gris[c] if sorti else carte(c, cw), x, y, F.pop((t - 0.05 * k) * 6))
                dr = ImageDraw.Draw(im)
                nm = nom(c)
                dr.text((x, y + 98), nm, font=F.font(28 if len(nm) < 12 else 23), fill=WHITE if not sorti else (150, 160, 190), anchor="mm",
                        stroke_width=6, stroke_fill=BLACK)
                if sorti:
                    put(im, st, x + 10, y, F.pop((t - t_out[k]) * 6))
            if t_k1 <= t < t_w:
                put(im, F.pilule_sp("ONE FLAG SURVIVES!", 38, WHITE, GREEN), 1590, 668, F.pop((t - t_k1) * 5))
            if t_g2 <= t < t_w:
                put(im, F.pilule_sp("NOBODY SURVIVES!", 38, WHITE, RED), 240, 500, F.pop((t - t_g2) * 5))
            tableau(im, (4, 4), 230, 95, 40)
            persos(im, t, b, p, "panicked" if t >= t_g4 else "smug", "cheer" if t >= t_g4 else "determined", gx=170, gy=790, kx=1740, ky=840)
            if t >= t_w:
                im = flash(im, t - t_w, 0.18, 255)
            return im
        u = t - t_k2                                     # ---- le Maroc seul, Kik gagne, Grip est deleted
        F.eclats(im, 640, 470, 420 + 12 * math.sin(t * 10), 18)
        put(im, carte("MA", 560), 640, 470, F.pop(u * 5) * (1 + 0.015 * math.sin(t * 7)))
        put(im, F.txt_sprite("THE ONLY SURVIVOR", 84, YEL, 13), 640, 80, F.pop(u * 5))
        put(im, F.pilule_sp("MOROCCO: RED + GREEN, ZERO WHITE", 46, WHITE, GREEN), 640, 185, F.pop((u - 0.3) * 5))
        if t < t_fin:
            put(im, F.pilule_sp("KIK WINS!  5 - 4", 80, WHITE, NAVY), 640, 800, F.pop((u - 0.8) * 5))
            if t >= t_com:
                put(im, F.txt_sprite("WHICH ROUND DELETED YOUR FLAG?", 54, WHITE, 10), 640, 920, F.pop((t - t_com) * 5))
                put(im, F.pilule_sp("COMMENT THE NUMBER!", 48, WHITE, RED), 640, 1010, F.pop((t - t_com - 0.3) * 5))
            if t >= t_sub:
                us = t - t_sub
                put(im, F.pilule_sp("SUBSCRIBE", 96, WHITE, RED), 1500, 330, F.pop(us * 4) * (1 - 0.06 * (0.5 + 0.5 * math.sin(us * 14))))
                put(im, F.txt_sprite("THE REMATCH IS COMING!", 46, WHITE, 9), 1500, 440, F.pop((us - 0.3) * 5))
            ga = 1.0 if t < t_del else max(0.0, 1 - (t - t_del) / 1.1)
            chute = 0 if t < t_del else 260 * F.ease((t - t_del) / 1.1)
            tremble = 14 * math.sin(t * 40) if t_g5 <= t < t_del else 0
            put(im, grip("panicked", b if p == "g" else 0, 400), 1750 + tremble, 800 + chute, alpha=ga)
            if t >= t_del and ga > 0:
                put(im, tampon("DELETED", 96, RED, -10), 1700, 760, F.pop((t - t_del) * 6))
            kx = 1340 if t < t_k3 else 1340 + 180 * F.ease((t - t_k3) / 0.6)
            put(im, kik(("cheer" if b else "happy") if p == "k" else "cheer", 280), kx, 800 - 40 * abs(math.sin(t * 9)))
        else:
            ue = t - t_fin
            put(im, F.pilule_sp("KIK WINS!  5 - 4", 80, WHITE, NAVY), 640, 800)
            put(im, F.txt_sprite("WHICH ROUND DELETED YOUR FLAG? COMMENT!", 42, WHITE, 9), 640, 930)
            put(im, F.txt_sprite("WATCH NEXT", 84, YEL, 12), 1560, 150, F.pop(ue * 5))
        return flash(im, u, 0.2, 255) if t < t_fin else im

    sons = [(0.0, B.whoosh()), (t_w, B.boum(0.7)), (t_w + 0.05, B.whoosh(0.5, 0.35))]
    sons += [(x, B.ton(420 - 22 * k, 0.14, 0.28, 16) + B.boum(0.2)[:int(0.14 * SR)]) for k, x in enumerate(t_out)]
    sons += [(t_k2 + j * 0.09, B.ton(f, 0.5, 0.26, 6)) for j, f in enumerate((659, 784, 1047, 1319))]
    sons += [(t_del, B.boum(0.7)), (t_del + 0.1, B.whoosh(1.0, 0.3)), (t_sub, B.ton(1568, 0.5, 0.25, 7) + B.ton(2093, 0.5, 0.12, 7))]
    return B.rend_segment("seg_finale", dur, image, pistes, sons, fige=lambda t: t > t_fin + 0.9, stills=stills)


def module(n):
    out = f"{WIDE}/flag_v3_{REGLES[n - 1][1]}.mp4"
    if not os.path.exists(out):
        os.makedirs(WIDE, exist_ok=True)
        env = dict(os.environ, RULE_TAG=f"{n}/11")
        env.pop("KEEP_CTA", None)
        subprocess.run([sys.executable, os.path.join(B.EPIS, "flag_v3_wide.py"), REGLES[n - 1][1], "go"], check=True, env=env)
    return out


def go():
    os.makedirs(OUT, exist_ok=True)
    segs, chap, t = [], [], 0.0

    def ajoute(f, titre=None):
        nonlocal t
        if titre:
            chap.append(f"{int(t // 60)}:{int(t % 60):02d} {titre}")
        segs.append(f)
        t += B.duree(f)

    ajoute(intro(), "11 rules, 1 bet")
    for n in range(1, 4):
        ajoute(carton(n), f"Round {n}: {REGLES[n - 1][0].lower()}")
        ajoute(module(n))
    ajoute(bascule(), "Kik's bet")
    for n in range(4, 11):
        ajoute(carton(n), f"Round {n}: {REGLES[n - 1][0].lower()}")
        ajoute(pari(n))
        ajoute(module(n))
        ajoute(resultat(n))
    ajoute(carton(11), "Round 11: sudden death")
    ajoute(finale())
    with open(f"{OUT}/liste.txt", "w") as fh:
        for s in segs:
            fh.write(f"file '{s}'\n")
    out = f"{OUT}/kik-long-13-kik-bets-against-grip.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/liste.txt", "-c:v", "libx264", "-preset",
                    "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-ac", "1",
                    "-movflags", "+faststart", out], check=True)
    open(f"{OUT}/chapitres.txt", "w").write("\n".join(chap) + "\n")
    print("ok", out, round(B.duree(out), 1), "\n" + "\n".join(chap))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    os.makedirs(OUT, exist_ok=True)
    if cmd == "test":
        intro(stills=[9.0])
        pari(4, stills=[6.5, 10.2])
        pari(7, stills=[7.0])
        resultat(7, stills=[10.5])
        finale(stills=[11.5, 17.0, 33.3, 40.5])
    elif cmd == "seg":
        print(globals()[sys.argv[2]](*[int(x) for x in sys.argv[3:]]))
    elif cmd == "go":
        go()
