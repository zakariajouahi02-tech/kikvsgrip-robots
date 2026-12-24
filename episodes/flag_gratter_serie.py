#!/usr/bin/env python3
"""Kik vs Grip : serie SCRATCH & GUESS par niveaux (Easy / Medium / Hard), chaque Short renvoie vers la longue 25 drapeaux.

Une carte argentee couvre un drapeau ; une piece d'or la gratte en 4 etapes, chaque etape montre un indice.
Le public doit deviner avant la fin, puis dire en commentaire a quelle etape il a trouve.

Drapeau du prototype : Philippines (CIA World Factbook : bandes bleue et rouge, triangle blanc a la hampe,
soleil jaune a 8 rayons, 3 etoiles jaunes a 5 branches aux coins du triangle).

  python3 flag_gratter.py stills       images de controle dans /tmp/w/grat
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flag_v2 as V  # noqa: E402
import flag_disparait as FD  # noqa: E402

W, H = V.W, V.H
OUT = "/tmp/w/serie"
CODE = "JP"
NIVEAU, NCOUL, NUM = "EASY", (40, 190, 90), "1/3"
NOM = "JAPAN"
CW, CH = 900, 675                     # la carte a gratter
CX, CY = 540, 880
ARGENT = (192, 198, 210)

# les zones grattees a chaque etape : listes de traits (x0, y0, x1, y1) en coordonnees de la carte, en zigzag
ETAPES = [
    dict(zone=(30, 30, 225, 180), cap=("WHITE...", "JUST WHITE?")),
    dict(zone=(675, 495, 870, 645), cap=("STILL WHITE", "SO MANY FLAGS!")),
    dict(zone=(560, 220, 720, 460), cap=("RED!", "AND CURVED!")),
    dict(zone=(380, 270, 520, 400), cap=("A BIG RED", "CIRCLE!")),
]


def zigzag(zone, n=7):
    x0, y0, x1, y1 = zone
    pts = []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        pts.append((x0, y) if i % 2 == 0 else (x1, y))
    return pts


def feuille():
    """La couche argentee : degrade, grain, motif de pieces et SCRATCH ME."""
    rng = np.random.default_rng(3)
    y, x = np.mgrid[0:CH, 0:CW].astype(np.float32)
    base = np.stack([ARGENT[0] + 30 * np.sin(x / 90 + y / 140), ARGENT[1] + 30 * np.sin(x / 90 + y / 140),
                     ARGENT[2] + 26 * np.sin(x / 90 + y / 140)], -1)
    base += rng.normal(0, 9, (CH, CW, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    for j in range(0, CH, 150):
        for i in range((j // 150) % 2 * 90, CW, 180):
            d.ellipse((i + 30, j + 30, i + 110, j + 110), outline=(150, 156, 170), width=6)
            d.text((i + 70, j + 72), "?", font=V.font(56), fill=(150, 156, 170), anchor="mm")
    d.text((CW / 2, CH / 2), "SCRATCH ME", font=V.font(110), fill=(120, 126, 140), anchor="mm")
    return im


def piece():
    r = 70
    im = Image.new("RGBA", (2 * r + 20, 2 * r + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 2 * r + 10, 2 * r + 10), fill=(12, 12, 20))
    d.ellipse((18, 18, 2 * r + 2, 2 * r + 2), fill=(255, 196, 30))
    d.ellipse((34, 34, 2 * r - 14, 2 * r - 14), outline=(230, 150, 10), width=8)
    d.text((r + 10, r + 14), "$", font=V.font(80), fill=(230, 150, 10), anchor="mm")
    d.arc((30, 30, 2 * r - 10, 2 * r - 10), 200, 250, fill=(255, 245, 190), width=8)
    return V.ombre_portee(im, 8, 12, 8, 120)


class Carte:
    def __init__(self):
        self.drapeau = FD.flag_img(CODE, CW).convert("RGBA").resize((CW, CH), Image.LANCZOS)
        self.feuille = feuille()
        self.masque = Image.new("L", (CW, CH), 0)          # 255 = gratte
        self.d = ImageDraw.Draw(self.masque)
        self.dernier = None

    def gratte(self, p, largeur=58):
        if self.dernier is not None:
            self.d.line((self.dernier, p), fill=255, width=largeur)
        self.d.ellipse((p[0] - largeur / 2, p[1] - largeur / 2, p[0] + largeur / 2, p[1] + largeur / 2), fill=255)
        self.dernier = p

    def leve(self):
        self.dernier = None

    def tout(self):
        self.masque = Image.new("L", (CW, CH), 255)
        self.d = ImageDraw.Draw(self.masque)

    def image(self):
        m = self.masque.filter(ImageFilter.GaussianBlur(1.2))
        couv = self.feuille.copy()
        couv.putalpha(Image.eval(m, lambda v: 255 - v))
        im = self.drapeau.copy()
        im.alpha_composite(couv)
        # bord des zones grattees : un liseré sombre, comme une vraie carte
        bord = m.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 30 else 0)
        sombre = Image.new("RGBA", (CW, CH), (90, 94, 106, 255))
        im.paste(sombre, (0, 0), bord)
        r = Image.new("L", (CW, CH), 0)
        ImageDraw.Draw(r).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=34, fill=255)
        im.putalpha(r)
        cadre = Image.new("RGBA", (CW + 48, CH + 48), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cadre)
        cd.rounded_rectangle((0, 0, CW + 47, CH + 47), radius=50, fill=V.WHITE)
        cd.rounded_rectangle((8, 8, CW + 39, CH + 39), radius=44, fill=V.BLACK)
        cadre.alpha_composite(im, (24, 24))
        return V.ombre_portee(cadre, 14, 20, 14, 150)


def scene(carte, etape, pos=None, titre=True, extra=None):
    im = V.fond()
    if titre:
        V.colle_sc(im, V.txt_sprite("SCRATCH THE CARD", 84, V.WHITE), W / 2, 150)
        V.colle_sc(im, V.txt_sprite("GUESS THE FLAG!", 100, V.YEL), W / 2, 260)
    V.colle_sc(im, carte.image(), CX, CY)
    if pos is not None:
        V.colle_sc(im, piece(), CX - CW / 2 + pos[0], CY - CH / 2 + pos[1])
    if etape is not None:
        l1, l2 = ETAPES[etape]["cap"]
        V.colle_sc(im, V.pilule_sp(f"STEP {etape + 1}/4", 56, V.WHITE, V.RED), W / 2, 1290)
        V.colle_sc(im, V.txt_sprite(l1, 90, V.WHITE), W / 2, 1410)
        V.colle_sc(im, V.txt_sprite(l2, 80, V.YEL), W / 2, 1510)
    if extra:
        extra(im)
    V.colle_sc(im, V.grip("smug", 2, 380), 170, 1690)
    V.colle_sc(im, V.kik("shocked", 210), 900, 1730)
    return im


def stills():
    os.makedirs(OUT, exist_ok=True)
    c = Carte()
    scene(c, None, (450, 337)).convert("RGB").save(f"{OUT}/1_debut.jpg", quality=90)
    for k in range(2):
        for p in zigzag(ETAPES[k]["zone"]):
            c.gratte(p)
        c.leve()
    p = zigzag(ETAPES[1]["zone"])[-1]
    scene(c, 1, p).convert("RGB").save(f"{OUT}/2_etape2.jpg", quality=90)
    for k in (2, 3):
        for p in zigzag(ETAPES[k]["zone"], 5):
            c.gratte(p)
        c.leve()
    scene(c, 3, p).convert("RGB").save(f"{OUT}/3_etape4.jpg", quality=90)
    c.tout()

    def fin(im):
        V.colle_sc(im, V.tampon("PHILIPPINES!", 96, V.GREEN, -6), W / 2, 1290)
        V.colle_sc(im, V.txt_sprite("WHICH STEP DID YOU GET IT?", 58, V.WHITE, 10), W / 2, 1420)
        V.colle_sc(im, V.txt_sprite("COMMENT 1, 2, 3 OR 4!", 64, V.YEL, 10), W / 2, 1500)
    scene(c, None, None, extra=fin).convert("RGB").save(f"{OUT}/4_fin.jpg", quality=90)
    print("ok")


# ================================================================== le film
import subprocess  # noqa: E402
import wave  # noqa: E402

FPS, SR, TEMPO, GAP = 30, 44100, 1.18, 0.10
VOIX = os.path.join(HERE, "voix_gratter_jp")
LIGNES = ["Easy level! Scratch the card. Guess the flag before I do!", "White. Just white...", "Still white? So many flags have white!",
          "Red! And it's curved!", "Still guessing?", "A big red circle! Three, two, one...",
          "It's Japan! Too easy? Try all twenty-five in the full game!"]
FIN_MOT = "Japan!"
COMPTE = 5                       # secondes de reflexion avant la reponse
TENUE = {1: 0.6, 2: 0.6, 3: 0.8, 4: 1.1, 5: COMPTE + 0.2}


def frac(i, mot):
    t = LIGNES[i]
    return (t.index(mot) + len(mot)) / len(t)


def chemin(zone, n=7, pas=6):
    pts = zigzag(zone, n)
    out = []
    for a, b in zip(pts, pts[1:]):
        L_ = math.hypot(b[0] - a[0], b[1] - a[1])
        k = max(1, int(L_ / pas))
        out += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
    return out + [pts[-1]]


def rend(out, cta="SUBSCRIBE", stills_t=None):
    pistes, durs = [], []
    for i in range(7):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOIX}/l{i + 1}.mp3", "-af", f"atempo={TEMPO}", "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        p_ = np.frombuffer(raw, dtype=np.float32)
        if i == 5:  # on coupe le « three, two, one » parle : le compte a rebours devient visuel, 1 par seconde
            p_ = p_[:int(len(p_) * frac(5, "circle!")) + int(0.15 * SR)].copy()
            p_[-int(0.08 * SR):] *= np.linspace(1, 0, int(0.08 * SR), dtype=np.float32)
        pistes.append(p_)
        durs.append(len(pistes[-1]) / SR)
    t0, t = [], 0.15
    for i, dd in enumerate(durs):
        t0.append(t)
        t += dd + GAP + TENUE.get(i, 0.0)
    fin_voix = t0[6] + durs[6]
    total = fin_voix + 2.6
    T = lambda i, f: t0[i] + durs[i] * f  # noqa: E731
    # grattage : (etape, debut, fin)
    gr = [(0, t0[1] - 0.05, T(1, 0.75)), (1, t0[2] - 0.05, T(2, 0.45)), (2, t0[3] - 0.05, T(3, 0.55)),
          (3, t0[5] - 0.05, T(5, frac(5, "circle!")))]
    revele = t0[6] - 0.05
    bip = [t0[5] + durs[5] + 0.1 + j for j in range(COMPTE)]
    abonne = T(4, 0.9)
    voix = np.zeros(int((total + 1) * SR), dtype=np.float32)
    for p, s0 in zip(pistes, t0):
        a = int(s0 * SR)
        voix[a:a + len(p)] += p
    hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(voix[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(int(total * FPS) + 2)])

    carte = Carte()
    chemins = [chemin(e["zone"], 7 if k < 2 else 5) for k, e in enumerate(ETAPES)]
    fait = [0, 0, 0, 0]
    bg = V.fond()
    grips = {b: V.grip("smug", b, 380) for b in (0, 1, 2)}
    kiks = {e: V.kik(e, 210) for e in ("shocked", "cheer", "happy", "determined")}
    pc = piece()
    st_rep = V.tampon(NOM + "!", 110, V.GREEN, -6)
    pastille = V.pilule_sp(f"LEVEL: {NIVEAU}", 66, V.WHITE, NCOUL)
    km = V.L.K.kik_sprite("happy", (0.3, -0.5))
    km = km.crop(km.getbbox())
    kik_mini = km.resize((54, round(54 * km.height / km.width)), Image.LANCZOS).convert("RGBA")
    etiquette = V.pilule_sp("ANSWER AT THE END", 50, V.WHITE, (255, 170, 0))
    rng = np.random.default_rng(5)
    confettis = [(rng.uniform(80, 1000), rng.uniform(-500, 0), rng.uniform(250, 520), rng.uniform(0, 6.28),
                  [(255, 70, 70), (255, 220, 0), (70, 200, 255), (90, 220, 120), (255, 255, 255)][i % 5]) for i in range(70)]
    pos = [(450, 337)]

    def scene_de(t):
        k = 0
        for i in range(7):
            if t >= t0[i] - 0.2:
                k = i
        return k

    def image(fi):
        t = fi / FPS
        s = scene_de(t)
        # avance du grattage
        for k, a, b in gr:
            ch = chemins[k]
            n = int(len(ch) * max(0.0, min(1.0, (t - a) / (b - a))))
            while fait[k] < n:
                carte.gratte(ch[fait[k]])
                pos[0] = ch[fait[k]]
                fait[k] += 1
            if fait[k] == len(ch) and carte.dernier is not None and t > b:
                carte.leve()
        if t >= revele:
            u = min(1.0, (t - revele) / 0.6)
            r = Image.new("L", (CW, CH), 0)
            ImageDraw.Draw(r).rectangle((0, 0, CW * u, CH), fill=255)
            carte.masque = Image.composite(Image.new("L", (CW, CH), 255), carte.masque, r)
            carte.d = ImageDraw.Draw(carte.masque)
            pos[0] = (CW * u, CH / 2 + 220 * math.sin(u * 18))
        im = bg.copy()
        V.colle_sc(im, V.txt_sprite("SCRATCH THE CARD", 84, V.WHITE), W / 2, 150, V.pop(t * 5))
        V.colle_sc(im, V.txt_sprite("GUESS THE FLAG!", 100, V.YEL), W / 2, 260, V.pop(t * 5 - 0.6) * (1 + 0.04 * math.sin(t * 8)))
        sc = 1.0
        if t >= revele:
            sc = 1 + 0.04 * math.sin((t - revele) * 9)
            lueur = Image.new("RGBA", (1100, 900), (0, 0, 0, 0))
            ImageDraw.Draw(lueur).ellipse((60, 60, 1040, 840), fill=(255, 240, 120, 170))
            V.colle_sc(im, lueur.filter(ImageFilter.GaussianBlur(60)), CX, CY)
            V.eclats(im, CX, CY, 500, 18)
        V.colle_sc(im, carte.image(), CX, CY, sc)
        V.colle_sc(im, pastille, W / 2, 380, V.pop(t * 5 - 1.0))
        gratte = any(a <= t <= b for k, a, b in gr) or revele <= t <= revele + 0.6
        px, py = pos[0]
        if t < revele + 0.6:
            V.colle_sc(im, pc, CX - CW / 2 + px, CY - CH / 2 + py + (0 if gratte else 8 * math.sin(t * 6)), 1.0, rot=int(20 * math.sin(t * 25)) if gratte else 0)
            if gratte:
                d = ImageDraw.Draw(im)
                for j in range(6):
                    a_ = rng.uniform(0, 6.28)
                    rr = rng.uniform(40, 110)
                    x, y = CX - CW / 2 + px + rr * math.cos(a_), CY - CH / 2 + py + rr * math.sin(a_)
                    d.rectangle((x - 5, y - 3, x + 5, y + 3), fill=(205, 210, 222))
        # textes du bas
        if s in (1, 2, 3, 5) and t < revele:
            k = {1: 0, 2: 1, 3: 2, 5: 3}[s]
            a = t0[s] - 0.2
            l1, l2 = ETAPES[k]["cap"]
            V.colle_sc(im, V.pilule_sp(f"STEP {k + 1}/4", 56, V.WHITE, V.RED), W / 2, 1290, V.pop((t - a) * 5))
            V.colle_sc(im, V.txt_sprite(l1, 90, V.WHITE), W / 2, 1410, V.pop((t - a - 0.1) * 5))
            V.colle_sc(im, V.txt_sprite(l2, 80, V.YEL), W / 2, 1495, V.pop((t - a - 0.3) * 5))
        if s == 4:
            a = t0[4] - 0.2
            V.colle_sc(im, V.txt_sprite("STILL GUESSING?", 96, V.WHITE), W / 2, 1300, V.pop((t - a) * 5))
            if t >= abonne:
                u = t - abonne
                V.colle_sc(im, V.pilule_sp(cta, 120), W / 2, 1460, V.pop(u * 4) * (1 - 0.06 * (0.5 + 0.5 * math.sin(u * 14))))
                V.colle_sc(im, V.txt_sprite("DING!", 64, V.YEL), W / 2 + 300, 1360, V.pop((u - 0.25) * 5), rot=int(12 * math.sin(u * 20)))
        for j, tb in enumerate(bip):
            if tb <= t < (bip[j + 1] if j < COMPTE - 1 else revele):
                V.colle_sc(im, V.pilule_sp(str(COMPTE - j), 130, V.WHITE, V.RED), W / 2, 1700, V.pop((t - tb) * 6))
        if t >= revele + 0.6:
            u = t - revele - 0.6
            V.colle_sc(im, st_rep, W / 2, 1290, V.pop(u * 4))
            if t >= T(6, frac(6, "easy?")):
                V.colle_sc(im, V.txt_sprite("TOO EASY? TRY ALL 25!", 64, V.YEL, 10), W / 2, 1395, V.pop((t - T(6, frac(6, "easy?"))) * 5))
            if t >= T(6, frac(6, "twenty-five")):
                lien = "TAP THE VIDEO LINK BELOW!"
                ul = t - T(6, frac(6, "twenty-five"))
                V.colle_sc(im, V.pilule_sp(lien, 50, V.WHITE, V.RED), W / 2, 1478, V.pop(ul * 5) * (1 + 0.04 * math.sin(t * 9)))
                if ul > 0.3:  # fleche qui rebondit vers le lien sous le Short
                    yb = 1560 + 22 * abs(math.sin(ul * 6))
                    df = ImageDraw.Draw(im)
                    for c_, g_ in ((V.BLACK, 10), (V.YEL, 0)):
                        df.rectangle((W / 2 - 18 - g_, yb - 10 - g_, W / 2 + 18 + g_, yb + 60), fill=c_)
                        df.polygon([(W / 2 - 60 - g_, yb + 50 - g_ / 2), (W / 2 + 60 + g_, yb + 50 - g_ / 2), (W / 2, yb + 120 + g_)], fill=c_)
            d = ImageDraw.Draw(im)
            for x, y0, v, ph, col in confettis:
                y = y0 + v * u
                if 0 < y < H:
                    xx_ = x + 30 * math.sin(ph + t * 4)
                    d.rectangle((xx_ - 9, y - 5, xx_ + 9, y + 5), fill=col)
        # Grip et Kik
        v = rms[min(fi, len(rms) - 1)]
        b = 2 if v > 0.09 else (1 if v > 0.025 else 0)
        V.colle_sc(im, grips[b], 170, 1690 + 6 * math.sin(t * 5))
        ke = "cheer" if t >= revele + 0.6 else ("happy" if s in (0, 4) else "shocked")
        saut = 1.4 if t >= revele + 0.6 else (1.0 if any(a <= t <= b_ + 0.3 for k, a, b_ in gr) else 0.0)
        V.colle_sc(im, kiks[ke], 900, 1730 - abs(math.sin(t * 9)) * 60 * saut)
        # retention : barre de progression et etiquette
        d = ImageDraw.Draw(im)
        u = min(1.0, t / fin_voix)
        d.rounded_rectangle((40, 1868, W - 40, 1896), radius=14, fill=(0, 0, 0, 160))
        d.rounded_rectangle((46, 1873, 46 + (W - 92) * u, 1891), radius=9, fill=V.YEL)
        V.colle_sc(im, kik_mini, 46 + (W - 92) * u, 1882)
        if 1.0 <= t < min(revele, bip[0]) and s != 4:
            V.colle_sc(im, etiquette, W / 2, 1655 + 6 * math.sin(t * 6), 1 + 0.04 * math.sin(t * 9))
        return im.convert("RGB")

    n = int(total * FPS)
    if stills_t is not None:
        want = {int(x * FPS) for x in stills_t}
        for fi in range(0, max(want) + 1):
            im = image(fi)
            if fi in want:
                im.save(f"{OUT}/v_{fi / FPS:05.2f}.jpg", quality=88)
        print("t0", [round(x, 2) for x in t0], "total", round(total, 2), "revele", round(revele, 2), "abonne", round(abonne, 2))
        return

    buf = voix[:int(total * SR)].copy() * 0.95

    def add(t, sig):
        a = int(t * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(sig)] += sig[:len(buf) - a]

    def ton(f, dd, amp, dec):
        tt = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)

    def grattement(dd):
        nn = int(dd * SR)
        b = np.random.default_rng(2).standard_normal(nn).astype(np.float32)
        b = b - np.convolve(b, np.ones(6) / 6, mode="same")
        env = 0.6 + 0.4 * np.abs(np.sin(np.arange(nn) / SR * 2 * np.pi * 7))
        return (0.10 * b * env).astype(np.float32)

    for k, a, b in gr:
        add(a, grattement(b - a))
        add(b, ton(1047, 0.3, 0.25, 9) + ton(1568, 0.3, 0.12, 9))
    add(revele, grattement(0.6))
    for j, f in enumerate((523, 659, 784, 1047, 1319)):
        add(revele + 0.6 + j * 0.09, ton(f, 0.5, 0.3, 6))
    add(abonne, ton(1568, 0.5, 0.25, 7) + ton(2093, 0.5, 0.12, 7))
    for j, tb in enumerate(bip):
        add(tb, ton(1175 if j == COMPTE - 1 else 880, 0.22, 0.35, 12))
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "archives-code/ff"))
    import flags_in_flag as F
    mus = (0.09 * F.parkour_music(total + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    buf = np.clip(buf, -0.97, 0.97)
    wavf = out + ".wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(n):
        pr.stdin.write(np.asarray(image(fi)).tobytes())
    pr.stdin.close()
    pr.wait()
    os.remove(wavf)
    print("ok", out, round(total, 2))


def couverture(out=None):
    out = out or f"{OUT}/Cover_Scratch_{NIVEAU}_{CODE}.jpg"
    c = Carte()
    for k in range(2):
        for p in zigzag(ETAPES[k]["zone"]):
            c.gratte(p)
        c.leve()
    im = V.fond()
    V.colle_sc(im, V.txt_sprite("SCRATCH &", 150, V.WHITE, 18), W / 2, 200)
    V.colle_sc(im, V.txt_sprite("GUESS!", 200, V.YEL, 18), W / 2, 380)
    V.colle_sc(im, V.pilule_sp(f"LEVEL: {NIVEAU} {NUM}", 80, V.WHITE, NCOUL), W / 2, 545)
    V.colle_sc(im, c.image(), CX, 940)
    V.colle_sc(im, piece(), CX - CW / 2 + 840, 940 + CH / 2 - 20, 1.3)
    V.colle_sc(im, V.txt_sprite("?", 260, V.WHITE, 18), W / 2, 940)
    V.colle_sc(im, V.kik("shocked", 300), 830, 1680)
    V.colle_sc(im, V.grip("smug", 2, 470), 240, 1650)
    im.convert("RGB").save(out, quality=93)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        rend(f"{OUT}/test.mp4", stills_t=[float(x) for x in sys.argv[2:]])
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "go":
        rend(f"{OUT}/scratch_{CODE.lower()}_youtube.mp4", "SUBSCRIBE")
        rend(f"{OUT}/scratch_{CODE.lower()}_tiktok_facebook.mp4", "FOLLOW")
        couverture()
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        stills()
    else:
        print(__doc__)
