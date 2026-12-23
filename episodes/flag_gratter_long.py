#!/usr/bin/env python3
"""Kik vs Grip : longue « SCRATCH & GUESS 25 FLAGS » (16:9, environ 8 min).

25 drapeaux de grands pays (les plus peuples du CIA World Factbook, sans les pays de pays_exclus), du 25e au plus
peuple. Pour chacun : une carte argentee grattee en 4 etapes, 3-2-1, puis la revelation (« It's X! » par Grip).
Pas de rang mondial affiche (la liste saute des pays exclus) : seulement « FLAG n/25 ».

  python3 flag_gratter_long.py stills <t> ... | go
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flag_v2 as V  # noqa: E402
import flag_disparait as FD  # noqa: E402
import flag_gratter as G  # noqa: E402

W, H, FPS, SR, TEMPO = 1920, 1080, 30, 44100, 1.08
OUT = "/tmp/w/gl"
VOIX = os.path.join(HERE, "voix_gratter_long")
ASSETS = os.path.join(HERE, "assets_zombie")
BLACK, WHITE, YEL, RED, GREEN = V.BLACK, V.WHITE, V.YEL, V.RED, V.GREEN
PAYS = [("SD", "SUDAN"), ("UG", "UGANDA"), ("KR", "SOUTH KOREA"), ("KE", "KENYA"), ("MM", "MYANMAR"), ("IT", "ITALY"),
        ("ZA", "SOUTH AFRICA"), ("FR", "FRANCE"), ("GB", "UNITED KINGDOM"), ("TZ", "TANZANIA"), ("TH", "THAILAND"),
        ("DE", "GERMANY"), ("VN", "VIETNAM"), ("EG", "EGYPT"), ("PH", "PHILIPPINES"), ("CD", "DR CONGO"), ("ET", "ETHIOPIA"),
        ("JP", "JAPAN"), ("MX", "MEXICO"), ("BD", "BANGLADESH"), ("BR", "BRAZIL"), ("NG", "NIGERIA"), ("ID", "INDONESIA"),
        ("US", "USA"), ("IN", "INDIA")]
CW, CH = 840, 630
CX, CY = 700, 575
ZONES = [(560, 30, 820, 210), (560, 420, 820, 600), (30, 420, 290, 600), (300, 215, 540, 415)]
INTRO, R, CTA_DUR, OUTRO = 7.5, 19.0, 4.8, 7.0
CTA_APRES = 12                                    # pause « subscribe » apres le 12e drapeau


def debut_manche(i):
    return INTRO + i * R + (CTA_DUR if i >= CTA_APRES else 0.0)


TOTAL = debut_manche(len(PAYS)) + OUTRO
T_CTA = INTRO + CTA_APRES * R


def fond16():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W * 0.38, H * 0.5
    r = np.hypot(x - cx, y - cy) / np.hypot(W, H)
    base = np.stack([18 + 50 * (1 - r), 48 + 110 * (1 - r), 150 + 90 * (1 - r)], -1)
    ang = np.arctan2(y - cy, x - cx)
    base = base + ((np.sin(ang * 12) > 0.5).astype(np.float32) * (0.18 + 0.4 * (1 - r)))[..., None] * np.array([40, 90, 120])
    pas = 22
    gx, gy = (x % pas) - pas / 2, (y % pas) - pas / 2
    dots = (np.hypot(gx, gy) < 2.6 + 3 * r).astype(np.float32) * 0.16
    base = base * (1 - dots[..., None]) + np.array([5, 20, 90]) * dots[..., None]
    base *= (1 - 0.45 * np.clip(r * 1.6 - 0.35, 0, 1))[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")


def chemin(zone, n=5, pas=7):
    pts = G.zigzag(zone, n)
    out = []
    for a, b in zip(pts, pts[1:]):
        k = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / pas))
        out += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
    return out + [pts[-1]]


class Carte:
    """Carte a gratter 4:3 (les drapeaux flag-icons sont dessines en 4:3)."""
    _feuille = None

    def __init__(self, code):
        self.drapeau = FD.flag_img(code, CW).convert("RGBA").resize((CW, CH), Image.LANCZOS)
        if Carte._feuille is None:
            old = (G.CW, G.CH)
            G.CW, G.CH = CW, CH
            Carte._feuille = G.feuille()
            G.CW, G.CH = old
        self.masque = Image.new("L", (CW, CH), 0)
        self.d = ImageDraw.Draw(self.masque)
        self.dernier = None
        self._cache = None

    def gratte(self, p, largeur=64):
        if self.dernier is not None:
            self.d.line((self.dernier, p), fill=255, width=largeur)
        self.d.ellipse((p[0] - largeur / 2, p[1] - largeur / 2, p[0] + largeur / 2, p[1] + largeur / 2), fill=255)
        self.dernier = p
        self._cache = None

    def leve(self):
        self.dernier = None

    def wipe(self, u):
        r = Image.new("L", (CW, CH), 0)
        ImageDraw.Draw(r).rectangle((0, 0, CW * u, CH), fill=255)
        self.masque = Image.composite(Image.new("L", (CW, CH), 255), self.masque, r)
        self.d = ImageDraw.Draw(self.masque)
        self._cache = None

    def image(self):
        if self._cache is not None:
            return self._cache
        m = self.masque.filter(ImageFilter.GaussianBlur(1.2))
        couv = Carte._feuille.copy()
        couv.putalpha(Image.eval(m, lambda v: 255 - v))
        im = self.drapeau.copy()
        im.alpha_composite(couv)
        bord = m.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 30 else 0)
        im.paste(Image.new("RGBA", (CW, CH), (90, 94, 106, 255)), (0, 0), bord)
        rr = Image.new("L", (CW, CH), 0)
        ImageDraw.Draw(rr).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=34, fill=255)
        im.putalpha(rr)
        cadre = Image.new("RGBA", (CW + 48, CH + 48), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cadre)
        cd.rounded_rectangle((0, 0, CW + 47, CH + 47), radius=50, fill=WHITE)
        cd.rounded_rectangle((8, 8, CW + 39, CH + 39), radius=44, fill=BLACK)
        cadre.alpha_composite(im, (24, 24))
        self._cache = V.ombre_portee(cadre, 14, 20, 14, 150)
        return self._cache


def voix():
    pistes = []
    for i in range(29):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOIX}/l{i}.mp3", "-af", f"atempo={TEMPO}", "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        pistes.append(np.frombuffer(raw, dtype=np.float32))
    return pistes


class Film:
    def __init__(self):
        self.bg = fond16()
        kk = Image.open(f"{ASSETS}/kik_sneakers.png").convert("RGBA")
        gg = Image.open(f"{ASSETS}/grip_sneakers.png").convert("RGBA")
        self.kik = V.ombre_portee(kk.resize((250, round(250 * kk.height / kk.width)), Image.LANCZOS), 8, 10, 6, 120)
        self.grip = V.ombre_portee(gg.resize((330, round(330 * gg.height / gg.width)), Image.LANCZOS), 8, 10, 6, 120)
        self.piece = G.piece()
        self.cartes = {}
        self.chemins = [chemin(z, 5 if k < 3 else 4) for k, z in enumerate(ZONES)]
        self.fait = {}
        rng = np.random.default_rng(5)
        self.conf = [(rng.uniform(100, 1300), rng.uniform(-500, 0), rng.uniform(250, 520), rng.uniform(0, 6.28),
                      [(255, 70, 70), (255, 220, 0), (70, 200, 255), (90, 220, 120), (255, 255, 255)][i % 5]) for i in range(60)]
        self.rng = rng
        km = V.L.K.kik_sprite("happy", (0.3, -0.5))
        km = km.crop(km.getbbox())
        self.kik_mini = km.resize((50, round(50 * km.height / km.width)), Image.LANCZOS).convert("RGBA")
        self.pistes = voix()
        self.dv = [len(p) / SR for p in self.pistes]

    def temps_voix(self):
        """(debut, ligne) de chaque replique."""
        out = [(0.4, 0)]
        for i in range(len(PAYS)):
            out.append((debut_manche(i) + 13.4, i + 1))
        out.append((T_CTA + 0.4, 26))
        out.append((debut_manche(len(PAYS) - 1) + 0.6, 27))
        out.append((debut_manche(len(PAYS)) + 0.5, 28))
        return out

    def carte(self, i):
        if i not in self.cartes:
            self.cartes = {i: Carte(PAYS[i][0])}
            self.fait = {k: 0 for k in range(4)}
        return self.cartes[i]

    def image(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im)
        V.colle_sc(im, V.txt_sprite("SCRATCH & GUESS!", 84, YEL, 12), 700, 70)
        # ---------------------------------------------------------- intro
        if t < INTRO:
            V.colle_sc(im, V.txt_sprite("25 FLAGS OF THE", 92, WHITE, 12), 700, 360, V.pop(t * 4))
            V.colle_sc(im, V.txt_sprite("WORLD'S BIGGEST", 110, YEL, 14), 700, 500, V.pop(t * 4 - 0.4))
            V.colle_sc(im, V.txt_sprite("COUNTRIES", 110, YEL, 14), 700, 630, V.pop(t * 4 - 0.8))
            V.colle_sc(im, V.pilule_sp("CAN YOU GET 25/25?", 64, WHITE, RED), 700, 800, V.pop(t * 4 - 1.4))
            self.persos(im, t, "intro")
            return self.finir(im, t)
        # ---------------------------------------------------------- pause subscribe
        if T_CTA <= t < T_CTA + CTA_DUR:
            u = t - T_CTA
            V.colle_sc(im, V.txt_sprite("HALFWAY THERE!", 110, WHITE, 14), 700, 380, V.pop(u * 4))
            V.colle_sc(im, V.pilule_sp("SUBSCRIBE", 130), 700, 600, V.pop(u * 4 - 0.5) * (1 - 0.05 * (0.5 + 0.5 * math.sin(u * 14))))
            V.colle_sc(im, V.txt_sprite("NEW GAME EVERY DAY", 64, YEL, 10), 700, 760, V.pop(u * 4 - 0.9))
            self.persos(im, t, "joie")
            return self.finir(im, t)
        # ---------------------------------------------------------- outro
        if t >= debut_manche(len(PAYS)):
            u = t - debut_manche(len(PAYS))
            V.colle_sc(im, V.txt_sprite("HOW MANY DID", 110, WHITE, 14), 700, 360, V.pop(u * 4))
            V.colle_sc(im, V.txt_sprite("YOU GET?", 130, YEL, 14), 700, 500, V.pop(u * 4 - 0.3))
            V.colle_sc(im, V.pilule_sp("COMMENT YOUR SCORE /25", 70, WHITE, RED), 700, 680, V.pop(u * 4 - 0.8))
            for x, y0, v, ph, col in self.conf:
                y = y0 + v * u
                if 0 < y < H:
                    xx = x + 30 * math.sin(ph + t * 4)
                    d.rectangle((xx - 9, y - 5, xx + 9, y + 5), fill=col)
            self.persos(im, t, "joie")
            return self.finir(im, t)
        # ---------------------------------------------------------- une manche
        i = max(k for k in range(len(PAYS)) if t >= debut_manche(k))
        u = t - debut_manche(i)
        c = self.carte(i)
        code, nom = PAYS[i]
        etapes = [(0.6 + k * 2.5, 0.6 + k * 2.5 + 1.7) for k in range(4)]
        gratte = False
        for k, (a, b) in enumerate(etapes):
            ch = self.chemins[k]
            n = int(len(ch) * max(0.0, min(1.0, (u - a) / (b - a))))
            while self.fait[k] < n:
                c.gratte(ch[self.fait[k]])
                self.fait[k] += 1
                self.pos = ch[self.fait[k] - 1]
            if a <= u <= b:
                gratte = True
            if self.fait[k] == len(ch) and u > b:
                c.leve()
        rev = 13.0
        if rev <= u < rev + 0.6:
            c.wipe((u - rev) / 0.6)
        elif u >= rev + 0.6 and not getattr(c, "fini", False):
            c.wipe(1.0)
            c.fini = True
            self.pos = (CW * (u - rev) / 0.6, CH / 2 + 200 * math.sin((u - rev) * 25))
            gratte = True
        entree = V.ease(u / 0.5)
        x = CX - (1 - entree) * 1400
        sc = 1.0
        if u >= rev + 0.6:
            sc = 1 + 0.03 * math.sin((u - rev) * 9)
            lu = Image.new("RGBA", (1100, 860), (0, 0, 0, 0))
            ImageDraw.Draw(lu).ellipse((60, 60, 1040, 800), fill=(255, 240, 120, 150))
            V.colle_sc(im, lu.filter(ImageFilter.GaussianBlur(60)), CX, CY)
        V.colle_sc(im, c.image(), x, CY, sc)
        if getattr(self, "pos", None) is not None and u < rev + 0.6:
            px, py = self.pos if u > 0.6 else (CW - 120, CH - 120)
            V.colle_sc(im, self.piece, x - CW / 2 + px, CY - CH / 2 + py + (0 if gratte else 8 * math.sin(t * 6)),
                       rot=int(20 * math.sin(t * 25)) if gratte else 0)
        V.colle_sc(im, V.pilule_sp(f"FLAG {i + 1}/25", 52, WHITE, RED), 1560, 70)
        k_et = sum(u >= a for a, b in etapes)
        if 0.6 <= u < 10.6:
            V.colle_sc(im, V.pilule_sp(f"STEP {k_et}/4", 50, WHITE, (30, 30, 50)), CX, 960)
        for j in range(3):
            tb = 10.6 + j * 0.8
            if tb <= u < tb + 0.8:
                V.colle_sc(im, V.pilule_sp(str(3 - j), 120, WHITE, RED), CX, 960, V.pop((u - tb) * 6))
        if u >= rev + 0.6:
            V.colle_sc(im, V.tampon(nom + "!", 90 if len(nom) < 11 else 70, GREEN, -4), CX, 965, V.pop((u - rev - 0.6) * 4))
            if i == len(PAYS) - 1:
                for x0, y0, v, ph, col in self.conf:
                    y = y0 + v * (u - rev)
                    if 0 < y < H:
                        xx = x0 + 30 * math.sin(ph + t * 4)
                        d.rectangle((xx - 9, y - 5, xx + 9, y + 5), fill=col)
        if i == len(PAYS) - 1 and u < 3.5:
            V.colle_sc(im, V.pilule_sp("LAST ONE: THE BIGGEST!", 54, WHITE, (255, 140, 0)), CX, 170, V.pop(u * 4))
        self.persos(im, t, "joie" if u >= rev + 0.6 else ("peur" if u >= 10.6 else "jeu"))
        return self.finir(im, t)

    def persos(self, im, t, humeur):
        saut = {"joie": 1.0, "peur": 0.4}.get(humeur, 0.15)
        V.colle_sc(im, self.grip, 1690, 760 + 10 * math.sin(t * 4))
        V.colle_sc(im, self.kik, 1400, 840 - abs(math.sin(t * 8)) * 50 * saut)

    def finir(self, im, t):
        d = ImageDraw.Draw(im)
        u = min(1.0, t / (TOTAL - 1))
        d.rounded_rectangle((40, 1040, W - 40, 1066), radius=13, fill=(0, 0, 0, 160))
        d.rounded_rectangle((46, 1045, 46 + (W - 92) * u, 1061), radius=8, fill=YEL)
        V.colle_sc(im, self.kik_mini, 46 + (W - 92) * u, 1053)
        return im.convert("RGB")


def son(film):
    buf = np.zeros(int((TOTAL + 1) * SR), dtype=np.float32)
    rng = np.random.default_rng(2)

    def add(t, sig):
        a = int(t * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(sig)] += sig[:len(buf) - a]

    def ton(f, dd, amp, dec):
        tt = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)

    def grattement(dd):
        nn = int(dd * SR)
        b = rng.standard_normal(nn).astype(np.float32)
        b = b - np.convolve(b, np.ones(6) / 6, mode="same")
        env = 0.6 + 0.4 * np.abs(np.sin(np.arange(nn) / SR * 2 * np.pi * 7))
        return (0.08 * b * env).astype(np.float32)

    for t0, li in film.temps_voix():
        add(t0, film.pistes[li] * 0.95)
    for i in range(len(PAYS)):
        s = debut_manche(i)
        add(s, ton(500, 0.12, 0.15, 20))
        for k in range(4):
            a = s + 0.6 + k * 2.5
            add(a, grattement(1.7))
            add(a + 1.7, ton(1047, 0.3, 0.2, 9) + ton(1568, 0.3, 0.1, 9))
        for j in range(3):
            add(s + 10.6 + j * 0.8, ton(880, 0.2, 0.3, 12))
        add(s + 13.0, grattement(0.6))
        for j, f in enumerate((523, 659, 784, 1047)):
            add(s + 13.6 + j * 0.08, ton(f, 0.4, 0.25, 7))
    add(T_CTA + 0.9, ton(1568, 0.5, 0.25, 7) + ton(2093, 0.5, 0.12, 7))
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "archives-code/ff"))
    import flags_in_flag as F
    mus = (0.07 * F.parkour_music(TOTAL + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    return np.clip(buf, -0.97, 0.97)


def rend(out):
    f = Film()
    buf = son(f)[:int(TOTAL * SR)]
    wavf = out + ".wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for fi in range(n):
        pr.stdin.write(np.asarray(f.image(fi / FPS)).tobytes())
        if fi % 1800 == 0:
            print("image", fi, "/", n, flush=True)
    pr.stdin.close()
    pr.wait()
    os.remove(wavf)
    print("ok", out, round(TOTAL, 1), flush=True)


def miniature(out=f"{OUT}/Miniature_Scratch_25_Flags.jpg"):
    im = fond16()
    c = Carte("BR")
    for k in (0, 1):
        for p in chemin(ZONES[k]):
            c.gratte(p)
        c.leve()
    V.colle_sc(im, c.image(), 560, 600, 0.95)
    V.colle_sc(im, G.piece(), 560 - CW * 0.47 + 780, 600 + CH * 0.47 - 40, 1.4)
    V.colle_sc(im, V.txt_sprite("?", 300, WHITE, 20), 560, 600)
    V.colle_sc(im, V.txt_sprite("SCRATCH", 150, WHITE, 16), 1420, 190)
    V.colle_sc(im, V.txt_sprite("& GUESS!", 150, YEL, 16), 1420, 360)
    V.colle_sc(im, V.pilule_sp("25 FLAGS", 90, WHITE, RED), 1420, 530)
    f = Film.__new__(Film)
    kk = Image.open(f"{ASSETS}/kik_sneakers.png").convert("RGBA")
    gg = Image.open(f"{ASSETS}/grip_sneakers.png").convert("RGBA")
    V.colle_sc(im, V.ombre_portee(kk.resize((300, round(300 * kk.height / kk.width)), Image.LANCZOS), 8, 10, 6, 120), 1260, 850)
    V.colle_sc(im, V.ombre_portee(gg.resize((380, round(380 * gg.height / gg.width)), Image.LANCZOS), 8, 10, 6, 120), 1640, 800)
    im.convert("RGB").save(out, quality=93)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "stills":
        f = Film()
        want = sorted(float(x) for x in sys.argv[2:])
        # on deroule les manches concernees pour que le grattage soit au bon point
        for tt in want:
            i = max([k for k in range(len(PAYS)) if tt >= debut_manche(k)] or [0])
            s = debut_manche(i)
            fi0 = min(int(s * FPS), int(tt * FPS))
            for fi in range(fi0, int(tt * FPS) + 1):
                im = f.image(fi / FPS)
            im.save(f"{OUT}/g_{tt:06.1f}.jpg", quality=85)
        print("total", round(TOTAL, 1), "cta", round(T_CTA, 1))
    elif sys.argv[1] == "go":
        miniature()
        rend(f"{OUT}/scratch_25_flags_long.mp4")
