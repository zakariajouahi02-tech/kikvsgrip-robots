#!/usr/bin/env python3
"""Kik vs Grip : « REAL OR FAKE? » (serie de Shorts du 12 h). Kik a truque des drapeaux, Grip la demasque.

  python3 flag_fake.py test 1 6 9 ...    images de controle dans /tmp/w/fake
  python3 flag_fake.py go                rendu complet /tmp/w/fake/kik-fake-01.mp4
  python3 flag_fake.py mini              couverture /tmp/w/fake/kik-fake-01.jpg

5 drapeaux, tableau de niveaux EASY / EASY / MEDIUM / HARD / IMPOSSIBLE, barre de temps avec tic-tac,
sous-titres mot par mot, like apres le 2e, share apres le 4e, dernier drapeau laisse SANS reponse.
Faits verifies le 24 dec. 2026 (canada.ca + Factbook pour la feuille a 11 pointes ; Factbook + Wikipedia
pour Pologne blanc en haut, Indonesie et Monaco rouge en haut).
Besoins : pip install cairosvg pycairo opencv-python-headless ; npm i flag-icons world-atlas world-countries dans /tmp/flagpkg.
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv
sys.argv = ["x", "black"]
sys.path.insert(0, HERE)
import flag_v3 as V  # noqa: E402

sys.argv = _argv
W, H, FPS, SR = 1080, 1920, 30, 44100
OUT = "/tmp/w/fake"
EP = int(os.environ.get("EP", "1"))
NOM = f"kik-fake-{EP:02d}"
VOIX = os.path.join(HERE, f"voix_fake_{EP:02d}")
TEMPO, TIMER, GAP = 1.22, 3.0, 0.12
YEL, WHITE, BLACK, RED, GREEN, BLUE = V.YEL, V.WHITE, V.BLACK, V.RED, V.GREEN, V.BLUE
ORANGE = (255, 140, 20)

LIGNES = ["Kik faked some of these flags. The last one fools everyone!",
          "Japan. Real or fake?", "Fake! The circle is red.",
          "Italy. Real or fake?", "Real! Got both? Hit like!",
          "France. Real or fake?", "Fake! Blue comes first.",
          "Canada. Count the points. Real or fake?", "Fake! The real leaf has eleven points.",
          "Send this to a friend who thinks they know flags!",
          "Last one. Poland. Real or fake?", "You tell me in the comments!", "Subscribe for round two!"]
NIVEAUX = [("EASY", GREEN), ("EASY", GREEN), ("MEDIUM", YEL), ("HARD", ORANGE), ("IMPOSSIBLE", RED)]
# (code, nom, reponse, legende de la revelation, ligne question, ligne revelation)
MANCHES = [("JP", "JAPAN", "FAKE", "THE CIRCLE IS RED", 1, 2),
           ("IT", "ITALY", "REAL", "GOT BOTH? HIT LIKE!", 3, 4),
           ("FR", "FRANCE", "FAKE", "BLUE COMES FIRST", 5, 6),
           ("CA", "CANADA", "FAKE", "REAL LEAF: 11 POINTS", 7, 8),
           ("PL", "POLAND", None, "REAL OR FAKE? COMMENT!", 10, 11)]
TIMERS = [TIMER] * 5
MINI = "JP"
if EP == 2:                                            # 26 dec. 2026 : faits verifies au Factbook (USA 13 bandes, noir en haut, fond vert)
    LIGNES = ["Kik faked some of these flags. The last one fools everyone!",
              "Germany. Real or fake?", "Fake! Black goes on top.",
              "Jamaica. Real or fake?", "Real! Got both? Hit like!",
              "Brazil. Real or fake?", "Fake! The background is green.",
              "The USA. Count the stripes. Real or fake?", "Fake! The real one has thirteen stripes.",
              "Send this to a friend who thinks they know flags!",
              "Last one. The UK. Look closely. Real or fake?", "You tell me in the comments!", "Subscribe for round three!"]
    MANCHES = [("DE", "GERMANY", "FAKE", "BLACK GOES ON TOP", 1, 2),
               ("JM", "JAMAICA", "REAL", "GOT BOTH? HIT LIKE!", 3, 4),
               ("BR", "BRAZIL", "FAKE", "THE BACKGROUND IS GREEN", 5, 6),
               ("US", "USA", "FAKE", "THE REAL ONE: 13 STRIPES", 7, 8),
               ("GB", "UNITED KINGDOM", None, "REAL OR FAKE? COMMENT!", 10, 11)]
    TIMERS = [3.0, 3.0, 3.0, 4.5, 4.5]
    MINI = "BR"


# ------------------------------------------------------------------ les drapeaux (vrais et truques)
def vrai(code, w=1600):
    return V.FD.flag_img(code, w).convert("RGB")


def truque(code, w=1600):
    im = vrai(code, w)
    if code == "JP":                                   # rond bleu au lieu de rouge
        a = np.asarray(im).copy()
        m = (a[..., 0] > 140) & (a[..., 1] < 110) & (a[..., 2] < 120)
        a[m] = (24, 84, 205)
        return Image.fromarray(a)
    if code == "FR":                                   # rouge, blanc, bleu
        return ImageOps.mirror(im)
    if code in ("DE", "GB"):                           # tete en bas
        return ImageOps.flip(im)
    if code == "BR":                                   # vert et jaune echanges, le globe ne bouge pas
        a = np.asarray(im).astype(float)
        g, y = a[int(20 * w / 1600), int(20 * w / 1600)], a[a.shape[0] // 2, int(a.shape[1] * 0.2)]
        v = y - g
        u = ((a - g) @ v) / (v @ v)
        ecart = np.abs(a - (g + u[..., None] * v)).max(-1)
        m = (ecart < 40) & (u > -0.1) & (u < 1.1)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        m &= np.hypot(yy - a.shape[0] / 2, xx - a.shape[1] / 2) > 0.263 * a.shape[0]
        a[m] = (g + (1 - u[..., None]) * v)[m]
        # le jaune entre le losange et le globe devient vert aussi
        return Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if code == "US":                                   # 11 bandes au lieu de 13
        h = im.height
        a = np.asarray(im)
        bleu = a[int(h * 0.02), int(w * 0.01)].astype(int)
        lig = np.abs(a[int(h * 0.02)].astype(int) - bleu).max(1) < 60
        col = np.abs(a[:, int(w * 0.004)].astype(int) - bleu).max(1) < 60
        cw, ch = int(np.where(lig)[0].max()) + 1, int(np.where(col)[0].max()) + 1
        canton = im.crop((0, 0, cw, ch))
        rouge = im.getpixel((w - 5, 5))
        out = Image.new("RGB", im.size, (255, 255, 255))
        d = ImageDraw.Draw(out)
        for i in range(0, 11, 2):
            d.rectangle((0, round(i * h / 11), w, round((i + 1) * h / 11) - 1), fill=rouge)
        out.paste(canton.resize((cw, round(6 * h / 11)), Image.LANCZOS), (0, 0))
        return out
    if code == "PL":                                   # rouge en haut
        return ImageOps.flip(im)
    if code == "CA":                                   # feuille a 13 pointes : 2 pointes ajoutees en bas
        k = w / 1600
        rouge = im.getpixel((int(20 * k), int(600 * k)))
        d = ImageDraw.Draw(im)
        for s in (1, -1):
            pts = [(136, 640), (196, 690), (112, 728)]
            pts = [((400 + (x if s == 1 else 799 - x)) * k, y * k) for x, y in pts]
            d.polygon(pts, fill=rouge)
        return im
    return im


def carte(im, w, arrondi=34, cadre=16):
    fl = im.resize((w, w * 3 // 4), Image.LANCZOS).convert("RGBA")
    h = fl.height
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=arrondi, fill=255)
    fl.putalpha(m)
    b = cadre
    out = Image.new("RGBA", (w + 3 * b, h + 3 * b), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w + 3 * b - 1, h + 3 * b - 1), radius=arrondi + 16, fill=WHITE)
    d.rounded_rectangle((b * 0.5, b * 0.5, w + 2.5 * b, h + 2.5 * b), radius=arrondi + 10, fill=BLACK)
    out.alpha_composite(fl, (int(1.5 * b), int(1.5 * b)))
    return V.ombre_portee(out, 14, 20, 14, 150)


# ------------------------------------------------------------------ la voix et le plan
def voix_lignes():
    pistes = []
    for i in range(len(LIGNES)):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOIX}/l{i + 1}.mp3", "-af", f"atempo={TEMPO}", "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        p = np.frombuffer(raw, dtype=np.float32)
        fort = np.where(np.abs(p) > 0.02)[0]            # on coupe les silences du debut et de la fin
        if len(fort):
            p = p[max(0, fort[0] - 900):min(len(p), fort[-1] + 2600)]
        pistes.append(p)
    return pistes


def plan():
    pistes = voix_lignes()
    d = [len(p) / SR for p in pistes]
    t0 = [0.0] * len(LIGNES)
    ev = {}
    t = 0.1
    t0[0] = t
    t += d[0] + GAP
    for q, (code, nom, rep, leg, lq, lr) in enumerate(MANCHES):
        ev[f"entree{q}"] = t - 0.25
        t0[lq] = t
        t += d[lq] - 0.1
        ev[f"timer{q}"] = t
        t += TIMERS[q]
        ev[f"rev{q}"] = t
        t0[lr] = t + 0.05
        t += d[lr] + GAP + 0.45
        if q == 3:                                     # share apres le 4e drapeau
            ev["share"] = t - 0.2
            t0[9] = t
            t += d[9] + GAP + 0.15
    ev["decompte"] = t - 0.3
    t += 2.1
    ev["abonne"] = t
    t0[12] = t
    t += d[12] + 1.5
    return pistes, d, t0, t, ev


# ------------------------------------------------------------------ elements d'ecran
def tableau(q, phase):
    """q = manche en cours (-1 pendant l'intro), phase 0..1 pour le battement de la case active."""
    im = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tw, gap = 190, 14
    x = (W - 5 * tw - 4 * gap) // 2
    for i, (lab, col) in enumerate(NIVEAUX):
        fait, actif = i < q, i == q
        c = col if (fait or actif) else (58, 66, 96)
        dy = int(-8 * abs(math.sin(phase * math.pi * 2))) if actif else 0
        y0 = 34 + dy
        d.rounded_rectangle((x + 5, y0 + 8, x + tw + 5, y0 + 118), radius=24, fill=(0, 0, 0, 130))
        d.rounded_rectangle((x, y0, x + tw, y0 + 110), radius=24, fill=WHITE if actif else BLACK)
        d.rounded_rectangle((x + 7, y0 + 7, x + tw - 7, y0 + 103), radius=18, fill=c)
        f = V.font(25 if len(lab) > 6 else 34)
        fg = WHITE if (fait or actif) else (150, 158, 190)
        d.text((x + tw / 2, y0 + 38), lab, font=f, fill=fg, anchor="mm", stroke_width=4, stroke_fill=BLACK)
        bas = str(i + 1)
        if fait:
            bas = MANCHES[i][2]
        d.text((x + tw / 2, y0 + 80), bas, font=V.font(32), fill=fg, anchor="mm", stroke_width=4, stroke_fill=BLACK)
        x += tw + gap
    return im


def barre(f):
    """Barre de temps : f = part restante (1 -> 0)."""
    im = Image.new("RGBA", (900, 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 14, 898, 76), radius=30, fill=(0, 0, 0, 130))
    d.rounded_rectangle((0, 6, 892, 68), radius=30, fill=BLACK)
    d.rounded_rectangle((8, 14, 884, 60), radius=23, fill=(40, 48, 80))
    if f > 0.02:
        d.rounded_rectangle((8, 14, 8 + int(876 * f), 60), radius=23, fill=RED if f < 0.34 else YEL)
    return im


_st = {}


def sous_titre(i, k):
    """Ligne i, mots 0..k affiches, le mot k en jaune. Deux lignes si la phrase est longue."""
    if (i, k) in _st:
        return _st[(i, k)]
    mots = LIGNES[i].upper().split()
    rangs = [mots] if len(LIGNES[i]) <= 26 else [mots[:(len(mots) + 1) // 2], mots[(len(mots) + 1) // 2:]]
    f = V.font(62)
    im = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n, esp = 0, 20
    for r, rang in enumerate(rangs):
        larg = sum(d.textlength(m, font=f) for m in rang) + esp * (len(rang) - 1)
        x = (W - larg) / 2
        y = (95 if len(rangs) == 1 else 55 + 82 * r)
        for m in rang:
            if n <= k:
                d.text((x, y), m, font=f, fill=YEL if n == k else WHITE, anchor="lm", stroke_width=10, stroke_fill=BLACK)
            x += d.textlength(m, font=f) + esp
            n += 1
    _st[(i, k)] = im
    return im


def mot_courant(i, u):
    mots = LIGNES[i].split()
    tot = sum(len(m) + 1 for m in mots)
    c = 0
    for k, m in enumerate(mots):
        c += len(m) + 1
        if u * tot < c:
            return k
    return len(mots) - 1


# ------------------------------------------------------------------ rendu
def rend(stills=None):
    os.makedirs(OUT, exist_ok=True)
    pistes, durs, t0, total, ev = plan()
    voix = np.zeros(int((total + 1) * SR), dtype=np.float32)
    for p, s in zip(pistes, t0):
        a = int(s * SR)
        voix[a:a + len(p)] += p
    hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(voix[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(int(total * FPS) + 2)])

    bg = V.fond()
    titre = V.txt_sprite("REAL OR FAKE?", 118, YEL, 16)
    cartes = {c: carte(vrai(c) if rep == "REAL" else truque(c), 820) for c, _, rep, _, _, _ in MANCHES}
    petits = {c: carte(vrai(c), 300, 16, 9) for c, _, rep, _, _, _ in MANCHES if rep == "FAKE"}
    grips = {(e, b): V.grip(e, b, 400) for e in ("smug", "grumpy", "panicked") for b in (0, 1, 2)}
    kiks = {e: V.kik(e, 240) for e in ("shocked", "cheer", "happy", "determined")}
    st_fake, st_real = V.tampon("FAKE!", 130, RED, -10), V.tampon("REAL!", 170, GREEN, 10)
    st_q = V.tampon("???", 190, BLUE, -8)
    CY = 850                                           # centre du drapeau

    def image(fi):
        t = fi / FPS
        im = bg.copy()
        q = -1
        for k in range(5):
            if t >= ev[f"entree{k}"]:
                q = k
        V.colle_sc(im, titre, W / 2, 170, 1 + 0.03 * math.sin(t * 5))
        im.alpha_composite(tableau(q, t * 1.4), (0, 250))
        qq = max(q, 0)
        code, nom, rep, leg, lq, lr = MANCHES[qq]
        # le drapeau : glisse depuis la droite a chaque manche (le premier est la des l'image 0)
        u = 1.0 if q <= 0 else V.ease((t - ev[f"entree{q}"]) / 0.3)
        if q > 0 and u < 1:
            V.colle(im, cartes[MANCHES[q - 1][0]], W / 2 - 1300 * u, CY)
        V.colle(im, cartes[code], W / 2 + 1300 * (1 - u), CY)
        # etiquette au-dessus
        if q < 0:
            V.colle_sc(im, V.pilule_sp("KIK FAKED SOME FLAGS!", 58, WHITE, RED), W / 2, 478, V.pop(min(1, t / 0.25 + 0.6)))
        else:
            V.colle_sc(im, V.pilule_sp(nom, 68, WHITE, BLUE), W / 2, 478, V.pop((t - ev[f"entree{q}"]) / 0.35))
        rev = q >= 0 and t >= ev[f"rev{q}"]
        en_timer = q >= 0 and ev[f"timer{q}"] <= t < ev[f"rev{q}"]
        bas_y = 1262
        if q < 0 and t > t0[0] + durs[0] * 0.52:
            V.colle_sc(im, V.pilule_sp("THE LAST ONE FOOLS EVERYONE", 46, WHITE, BLUE), W / 2, bas_y,
                       V.pop((t - t0[0] - durs[0] * 0.52) / 0.3))
        if en_timer:
            f = 1 - (t - ev[f"timer{q}"]) / TIMERS[q]
            im.alpha_composite(barre(f), (90, bas_y - 38))
            sec = math.ceil(f * TIMERS[q])
            V.colle_sc(im, V.txt_sprite(str(sec), 150, WHITE, 16), 930, CY + 210, 1 + 0.25 * (1 - (f * TIMERS[q]) % 1) ** 3)
        if rev:
            du = t - ev[f"rev{q}"]
            if rep == "FAKE":
                V.colle_sc(im, st_fake, W / 2 - 170, CY + 285, V.pop(du / 0.3))
                if du > 0.45:
                    s = V.pop((du - 0.45) / 0.3)
                    V.colle_sc(im, petits[code], 850, CY - 235, s)
                    V.colle_sc(im, V.pilule_sp("THE REAL ONE", 34, WHITE, GREEN), 850, CY - 90, s)
            elif rep == "REAL":
                V.colle_sc(im, st_real, W / 2, CY + 40, V.pop(du / 0.3))
            else:
                V.colle_sc(im, st_q, W / 2, CY + 30, V.pop(du / 0.3) * (1 + 0.04 * math.sin(t * 9)))
            if "share" in ev and q == 3 and t >= ev["share"]:
                V.colle_sc(im, V.pilule_sp("SEND THIS TO A FRIEND!", 56, WHITE, BLUE), W / 2, bas_y, V.pop((t - ev["share"]) / 0.3))
            elif q == 4 and t >= ev["abonne"]:
                bat = 1 + 0.06 * abs(math.sin((t - ev["abonne"]) * 7))
                V.colle_sc(im, V.pilule_sp("SUBSCRIBE", 104, WHITE, RED), W / 2, bas_y - 6, V.pop((t - ev["abonne"]) / 0.3) * bat)
            else:
                d0 = 0.75 if q == 1 else 0.3                 # « hit like » arrive quand Grip le dit
                if du > d0:
                    col = dict(FAKE=(RED, WHITE), REAL=(GREEN, WHITE)).get(rep, (BLUE, WHITE))
                    V.colle_sc(im, V.pilule_sp(leg, 54, col[1], col[0]), W / 2, bas_y, V.pop((du - d0) / 0.3))
            if q == 4 and ev["decompte"] <= t < ev["abonne"]:
                k = int((t - ev["decompte"]) / 0.7)
                if 0 <= k < 3:
                    uu = ((t - ev["decompte"]) / 0.7) % 1
                    V.colle_sc(im, V.txt_sprite(str(3 - k), 230, YEL, 20), 900, CY - 200, 1.3 - 0.3 * uu)
        # personnages : Grip parle (bouche calee sur la voix), Kik reagit
        b = 2 if rms[fi] > 0.09 else (1 if rms[fi] > 0.03 else 0)
        if rev and rep == "FAKE":
            ge, ke = "smug", "shocked"
        elif rev and rep == "REAL":
            ge, ke = "grumpy", "cheer"
        elif rev:
            ge, ke = "panicked", "happy"
        else:
            ge, ke = "smug", ("determined" if en_timer else "happy")
        V.colle(im, grips[(ge, b)], 190, 1640 + (6 * math.sin(t * 6) if b else 0))
        saut = -26 * abs(math.sin(t * 9)) if (rev and ke in ("shocked", "cheer") and t - ev[f"rev{q}"] < 0.7) else 4 * math.sin(t * 3)
        V.colle(im, kiks[ke], 800, 1665 + saut)
        # sous-titres mot par mot
        for i in range(len(LIGNES)):
            if t0[i] - 0.03 <= t < t0[i] + durs[i] + 0.25 and t0[i] > 0:
                k = mot_courant(i, (t - t0[i]) / durs[i])
                im.alpha_composite(sous_titre(i, k), (0, 1322))
        return im.convert("RGB")

    n = int(total * FPS)
    if stills is not None:
        for s in stills:
            image(min(n - 1, int(s * FPS))).save(f"{OUT}/t{s:05.1f}.jpg", quality=88)
        print("plan", round(total, 2), {k: round(v, 2) for k, v in ev.items()})
        return
    # ---------------------------------------------------------- son : voix, bruitages, musique
    buf = voix[:int(total * SR)].copy() * 0.95

    def add(t, sig):
        a = int(t * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(sig)] += sig[:len(buf) - a]

    def ton(f, dd, amp, dec):
        tt = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)

    def whoosh(dd=0.35, amp=0.22):
        nn = int(dd * SR)
        bruit = np.random.default_rng(1).standard_normal(nn).astype(np.float32)
        env = np.sin(np.linspace(0, np.pi, nn)) ** 2
        return (amp * 3 * np.convolve(bruit, np.ones(40) / 40, mode="same") * env).astype(np.float32)

    def buzzer():
        tt = np.arange(int(0.32 * SR)) / SR
        sq = np.sign(np.sin(2 * np.pi * 110 * tt)) * 0.18 + np.sign(np.sin(2 * np.pi * 116 * tt)) * 0.12
        return (sq * np.exp(-3 * tt)).astype(np.float32)

    for q, (code, nom, rep, leg, lq, lr) in enumerate(MANCHES):
        if q:
            add(ev[f"entree{q}"], whoosh())
        for j in range(int(TIMERS[q] / 0.5)):                 # tic-tac
            add(ev[f"timer{q}"] + j * 0.5, ton(1500 if j % 2 == 0 else 1050, 0.05, 0.3, 60))
        if rep == "FAKE":
            add(ev[f"rev{q}"], buzzer())
        elif rep == "REAL":
            for j, f in enumerate((659, 784, 1047, 1319)):
                add(ev[f"rev{q}"] + j * 0.08, ton(f, 0.4, 0.28, 6))
        else:
            add(ev[f"rev{q}"], ton(392, 0.6, 0.3, 4) + ton(466, 0.6, 0.2, 4))
    add(ev["share"], ton(1568, 0.4, 0.22, 8))
    for j in range(3):
        add(ev["decompte"] + j * 0.7, ton(1175 if j == 2 else 880, 0.22, 0.35, 12))
    add(ev["abonne"], ton(1568, 0.5, 0.25, 7) + ton(2093, 0.5, 0.12, 7))
    sys.path.insert(0, os.path.join(V.ROOT, "archives-code/ff"))
    import flags_in_flag as F
    mus = (0.08 * F.parkour_music(total + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    buf = np.clip(buf, -0.97, 0.97)
    out = f"{OUT}/{NOM}.mp4"
    wavf = out + ".wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(n):
        pr.stdin.write(np.asarray(image(fi)).tobytes())
    pr.stdin.close()
    pr.wait()
    os.remove(wavf)
    print("ok", out, round(total, 2))


def couverture():
    """Japon coupe en deux : moitie vraie (rond rouge), moitie truquee (rond bleu). La couverture pose la question."""
    os.makedirs(OUT, exist_ok=True)
    im = V.fond()
    a, b = vrai(MINI), truque(MINI)
    mix = a.copy()
    mix.paste(b.crop((800, 0, 1600, 1200)), (800, 0))
    ImageDraw.Draw(mix).line((800, 0, 800, 1200), fill=(12, 12, 20), width=14)
    V.colle(im, carte(mix, 900), W / 2, 880)
    V.texte(im, (W / 2, 250), "REAL", 210, GREEN, 20)
    V.texte(im, (W / 2, 440), "OR FAKE?", 170, RED, 20)
    V.pilule(im, W / 2, 1330, "5 FLAGS. THE LAST ONE FOOLS YOU", 50, WHITE, RED)
    V.colle(im, V.grip("smug", 2, 440), 250, 1620)
    V.colle(im, V.kik("happy", 280), 800, 1650)
    im.convert("RGB").save(f"{OUT}/{NOM}.jpg", quality=92)
    print("ok", f"{OUT}/{NOM}.jpg")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    if mode == "go":
        rend()
    elif mode == "mini":
        couverture()
    else:
        rend([float(x) for x in sys.argv[2:]] or [0.0, 3.0, 6.0, 9.0])
