#!/usr/bin/env python3
"""Kik vs Grip : « 8 COUNTRIES VS ZOMBIE », partie 2 (Short 9:16, sans voix, comme la partie 1).

8 drapeaux courent dans un stade abandonne, un gardien zombie les attrape un par un, un seul s'echappe.
Partie 1 : youtube.com/shorts/mBgsVaI4v7o. Aucun pays de pays_exclus.

  python3 zombie2.py stills | go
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

W, H, FPS, SR = V.W, V.H, 30, 44100
OUT = "/tmp/w/zomb"
PAYS = [("CA", "CANADA"), ("JP", "JAPAN"), ("NG", "NIGERIA"), ("DE", "GERMANY"),
        ("FR", "FRANCE"), ("EG", "EGYPT"), ("KR", "S. KOREA"), ("AR", "ARGENTINA")]
ORDRE_OUT = ["EG", "KR", "DE", "AR", "JP", "NG", "FR"]      # le Canada s'echappe
GAGNANT = "CA"
T_OUT = [5.0 + 3.0 * i for i in range(7)]                   # une prise toutes les 3 s
T_FIN = T_OUT[-1] + 2.2
TOTAL = T_FIN + 6.5
T_CTA = 14.6                                                 # appel a suivre au milieu
VERT_FONCE, VIOLET = (70, 120, 60), (90, 40, 120)


# ------------------------------------------------------------------ decor : le stade abandonne
def stade():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, 760):                                  # ciel de nuit violet
        k = y / 760
        d.line((0, y, W, y), fill=(int(40 + 60 * k), int(20 + 30 * k), int(70 + 60 * k)))
    d.ellipse((800, 90, 960, 250), fill=(240, 236, 200))
    d.ellipse((780, 80, 920, 220), fill=(int(40 + 60 * 0.15), 28, 80))
    rng = np.random.default_rng(1)
    d.rectangle((0, 430, W, 820), fill=(60, 40, 90))       # tribunes vides
    for row in range(7):
        y = 450 + row * 52
        for x in range(-20, W, 46):
            c = (180, 60, 80) if (x // 46 + row) % 3 else (60, 80, 160)
            if rng.random() < 0.25:
                c = (40, 30, 60)                             # sieges casses
            d.rounded_rectangle((x, y, x + 38, y + 36), radius=8, fill=c)
    for x in (120, 960):                                      # projecteurs
        d.rectangle((x - 8, 120, x + 8, 430), fill=(50, 50, 60))
        d.rounded_rectangle((x - 70, 70, x + 70, 140), radius=12, fill=(70, 70, 80))
        for i in range(4):
            d.ellipse((x - 60 + i * 32, 82, x - 36 + i * 32, 106), fill=(255, 250, 200) if i != 2 else (80, 80, 80))
    return im


def pelouse(off):
    """La pelouse qui defile (off = pixels parcourus)."""
    im = Image.new("RGBA", (W, H - 820), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bw = 160
    for i in range(-1, W // bw + 3):
        x = i * bw - (off % (2 * bw))
        d.rectangle((x, 0, x + bw, im.height), fill=(70, 150, 60) if i % 2 == 0 else (60, 136, 52))
    d.line((0, 40, W, 40), fill=(235, 240, 235), width=10)
    for k in range(3):                                        # trous et terre
        x = (k * 420 + 200 - off * 1.0) % (W + 300) - 150
        d.ellipse((x, 300 + k * 160, x + 150, 340 + k * 160), fill=(110, 80, 50))
    return im


# ------------------------------------------------------------------ personnages
def zombie(bouche=0.0, bras=0.0):
    """Le gardien zombie : grosse tete verte, yeux jaunes, crocs, maillot violet, gants."""
    im = Image.new("RGBA", (620, 860), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    OUTC = V.BLACK
    # corps
    d.rounded_rectangle((150, 430, 470, 760), radius=60, fill=OUTC)
    d.rounded_rectangle((162, 442, 458, 748), radius=52, fill=VIOLET)
    d.text((310, 600), "1", font=V.font(150), fill=(230, 230, 240), anchor="mm", stroke_width=8, stroke_fill=OUTC)
    d.polygon(((200, 740), (230, 700), (260, 745), (300, 705), (330, 750)), fill=(60, 25, 90))
    # jambes
    for x in (215, 375):
        d.rounded_rectangle((x - 40, 740, x + 40, 850), radius=20, fill=OUTC)
        d.rounded_rectangle((x - 30, 745, x + 30, 840), radius=16, fill=(110, 150, 90))
    # bras + gants (ils se levent pour attraper)
    for cote in (-1, 1):
        x0 = 310 + cote * 160
        x1 = 310 + cote * (220 + 60 * bras)
        y1 = 560 - 220 * bras
        d.line((x0, 500, x1, y1), fill=OUTC, width=70)
        d.line((x0, 500, x1, y1), fill=(110, 150, 90), width=50)
        d.ellipse((x1 - 70, y1 - 70, x1 + 70, y1 + 70), fill=OUTC)
        d.ellipse((x1 - 58, y1 - 58, x1 + 58, y1 + 58), fill=(240, 120, 40))
        for f in range(4):
            fx = x1 - 45 + f * 30
            d.rounded_rectangle((fx - 12, y1 - 95, fx + 12, y1 - 40), radius=12, fill=OUTC)
            d.rounded_rectangle((fx - 7, y1 - 90, fx + 7, y1 - 45), radius=8, fill=(240, 120, 40))
    # tete
    d.ellipse((110, 40, 510, 480), fill=OUTC)
    d.ellipse((124, 54, 496, 466), fill=(120, 160, 90))
    d.chord((124, 54, 496, 466), 200, 340, fill=(100, 140, 75))
    d.line((200, 120, 240, 180, 210, 220), fill=(60, 80, 50), width=8)      # cicatrice
    for x in (230, 390):
        d.ellipse((x - 70, 170, x + 70, 310), fill=OUTC)
        d.ellipse((x - 58, 182, x + 58, 298), fill=(255, 210, 40))
        d.ellipse((x - 22, 222, x + 22, 266), fill=OUTC)
    d.polygon(((150, 160), (290, 205), (280, 230), (150, 190)), fill=OUTC)  # sourcils furieux
    d.polygon(((470, 160), (330, 205), (340, 230), (470, 190)), fill=OUTC)
    h = 70 + 80 * bouche
    d.rounded_rectangle((180, 320, 440, 320 + h), radius=30, fill=OUTC)
    d.rounded_rectangle((192, 330, 428, 310 + h), radius=24, fill=(120, 20, 40))
    for i in range(6):
        x = 200 + i * 40
        d.polygon(((x, 330), (x + 36, 330), (x + 18, 372)), fill=(250, 250, 235))
        d.polygon(((x, 310 + h), (x + 36, 310 + h), (x + 18, 270 + h)), fill=(250, 250, 235))
    return V.ombre_portee(im, 14, 18, 12, 150)


_cour = {}


def coureur(code, phase, peur=False):
    """Un drapeau qui court : carte du drapeau, gros yeux, jambes qui alternent."""
    k = (code, int(phase * 8) % 8, peur)
    if k in _cour:
        return _cour[k]
    fw, fh = 170, 128
    im = Image.new("RGBA", (fw + 40, fh + 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a = math.sin(phase * 2 * math.pi)
    for s, x in ((1, 70), (-1, 140)):                       # jambes
        dx = 26 * a * s
        d.line((x, fh + 20, x + dx, fh + 80), fill=V.BLACK, width=16)
        d.ellipse((x + dx - 18, fh + 70, x + dx + 22, fh + 96), fill=V.BLACK)
        d.ellipse((x + dx - 12, fh + 74, x + dx + 16, fh + 92), fill=(250, 250, 250))
    fl = FD.flag_img(code, fw).convert("RGBA").resize((fw, fh))
    m = Image.new("L", (fw, fh), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, fw - 1, fh - 1), radius=16, fill=255)
    d.rounded_rectangle((12, 12, fw + 28, fh + 28), radius=22, fill=V.BLACK)
    im.paste(fl, (20, 20), m)
    for x in (75, 135):                                       # yeux
        d.ellipse((x - 24, 28, x + 24, 82), fill=V.BLACK)
        d.ellipse((x - 19, 33, x + 19, 77), fill=(255, 255, 255))
        px = x + (10 if not peur else -6)
        d.ellipse((px - 9, 46, px + 9, 66), fill=V.BLACK)
    if peur:
        d.ellipse((92, 92, 118, 122), fill=V.BLACK)
    out = V.ombre_portee(im, 8, 10, 6, 110)
    _cour[k] = out
    return out


# ------------------------------------------------------------------ le tableau des pays restants
def tableau(t, flash=None):
    im = Image.new("RGBA", (900, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 899, 329), radius=36, fill=(20, 20, 30, 235), outline=(255, 255, 255), width=5)
    restants = 8 - sum(t >= x for x in T_OUT)
    d.text((450, 52), (f"{restants} COUNTRIES LEFT" if restants > 1 else "1 COUNTRY LEFT"), font=V.font(64), fill=V.YEL, anchor="mm", stroke_width=5, stroke_fill=V.BLACK)
    for i, (c, nom) in enumerate(PAYS):
        x, y = 120 + (i % 4) * 220, 128 + (i // 4) * 96
        fl = FD.flag_img(c, 92).convert("RGBA").resize((92, 62))
        sorti = c in ORDRE_OUT and t >= T_OUT[ORDRE_OUT.index(c)]
        if sorti:
            fl = Image.blend(fl, Image.new("RGBA", fl.size, (30, 30, 40, 255)), 0.55)
        im.alpha_composite(fl, (x - 46, y - 40))
        d.text((x, y + 38), nom, font=V.font(24), fill=(120, 120, 130) if sorti else V.WHITE, anchor="mm")
        if sorti:
            d.line((x - 50, y - 44, x + 50, y + 26), fill=V.BLACK, width=14)
            d.line((x - 50, y - 44, x + 50, y + 26), fill=V.RED, width=8)
        if flash == c:
            d.rounded_rectangle((x - 54, y - 48, x + 54, y + 28), radius=10, outline=V.YEL, width=6)
    return im


# ------------------------------------------------------------------ une image
class Film:
    def __init__(self, cta="SUBSCRIBE"):
        self.cta = cta
        self.ciel = stade()
        self.zombies = {(b, a): zombie(b / 4, a / 4) for b in range(5) for a in range(5)}
        self.grip = {b: V.grip("panicked", b, 300) for b in (0, 2)}
        self.kik = V.kik("shocked", 170)
        self.kikc = V.kik("cheer", 220)
        self.st_out = V.tampon("CAUGHT!", 110)
        self.st_win = V.tampon("ESCAPED!", 120, V.GREEN, 8)
        km = V.L.K.kik_sprite("happy", (0.3, -0.5))
        km = km.crop(km.getbbox())
        self.kik_mini = km.resize((54, round(54 * km.height / km.width)), Image.LANCZOS).convert("RGBA")
        self.etiquette = V.pilule_sp("WHO ESCAPES? STAY TO THE END", 44, V.WHITE, (255, 170, 0))
        rng = np.random.default_rng(3)
        # place de chaque coureur dans la meute (x, y de base) et son decalage de foulee
        self.place = {c: (560 + (i % 3) * 190 + rng.uniform(-25, 25), 1150 + (i // 3) * 165 + rng.uniform(-15, 15), rng.uniform(0, 1))
                      for i, (c, _) in enumerate(PAYS)}
        self.confettis = [(rng.uniform(80, 1000), rng.uniform(-500, 0), rng.uniform(250, 520), rng.uniform(0, 6.28),
                           [(255, 70, 70), (255, 220, 0), (70, 200, 255), (90, 220, 120), (255, 255, 255)][i % 5]) for i in range(70)]

    def image(self, t):
        im = self.ciel.copy()
        fin = t >= T_FIN
        vitesse = 520 if not fin else 260
        im.alpha_composite(pelouse(t * vitesse), (0, 820))
        # le zombie : avance quand il attrape quelqu'un
        prise = None
        for i, to in enumerate(T_OUT):
            if to - 0.8 <= t < to + 0.5:
                prise = (i, to)
        zx, za, zb = 250, 0, 1
        if prise:
            u = (t - (prise[1] - 0.8)) / 1.3
            zx = 250 + 230 * math.sin(min(1.0, u) * math.pi)
            za = 4 if u < 0.7 else 2
            zb = 4
        else:
            za = int(2 + 2 * math.sin(t * 3)) % 5
            zb = int(2 + 2 * math.sin(t * 5)) % 5
        if fin:
            zx = 250 - min(1.0, (t - T_FIN)) * 500
        zz = self.zombies[(zb, za)]
        V.colle_sc(im, zz, zx, 1130 + 18 * math.sin(t * 6))
        if fin:
            lu = Image.new("RGBA", (700, 700), (0, 0, 0, 0))
            ImageDraw.Draw(lu).ellipse((60, 60, 640, 640), fill=(255, 240, 120, 170))
            V.colle_sc(im, lu.filter(ImageFilter.GaussianBlur(50)), 540, 1320)
        # les coureurs
        for c, _ in PAYS:
            bx, by, ph = self.place[c]
            pris = c in ORDRE_OUT and t >= T_OUT[ORDRE_OUT.index(c)]
            juste = c in ORDRE_OUT and T_OUT[ORDRE_OUT.index(c)] <= t < T_OUT[ORDRE_OUT.index(c)] + 0.35
            if pris and not juste:
                continue
            x = bx + 40 * math.sin(t * 1.7 + ph * 6)
            y = by + 20 * math.sin(t * 2.3 + ph * 5) - abs(math.sin((t * 3.2 + ph) * math.pi)) * 26
            if juste:
                u = (t - T_OUT[ORDRE_OUT.index(c)]) / 0.35
                x, y = x + (zx + 120 - x) * u, y + (1000 - y) * u
            if c == GAGNANT and fin:
                u2 = min(1.0, (t - T_FIN) / 0.8)
                x = bx + (540 - bx) * u2
                y = by + (1320 - by) * u2
            sp = coureur(c, t * 3.2 + ph, peur=bool(prise) and not fin)
            V.colle_sc(im, sp, x, y, 1.6 if (c == GAGNANT and fin) else (0.9 if juste else 1.0))
        # Kik et Grip courent devant
        g = self.grip[2 if int(t * 4) % 2 and t < T_FIN else 0]
        V.colle_sc(im, g, 960, 1640 - abs(math.sin(t * 7)) * 30)
        V.colle_sc(im, self.kikc if fin else self.kik, 800, 1760 - abs(math.sin(t * 8 + 1)) * 40)
        # bulles et tampons
        if 1.6 <= t < 4.2:
            V.colle_sc(im, V.pilule_sp("GRIP: RUN!!!", 64, V.WHITE, V.RED), 860, 1440, V.pop((t - 1.6) * 5))
        if prise and t >= prise[1]:
            V.colle_sc(im, self.st_out, 540, 980, V.pop((t - prise[1]) * 4))
            c = ORDRE_OUT[prise[0]]
            nom = dict(PAYS)[c]
            V.colle_sc(im, V.txt_sprite(f"{nom}? CAUGHT!", 78, V.WHITE, 12), W / 2, 830, V.pop((t - prise[1]) * 5))
        # tableau en haut
        fl = ORDRE_OUT[prise[0]] if prise and t >= prise[1] else None
        V.colle_sc(im, tableau(t, fl), W / 2, 330)
        if t < 1.8:
            V.colle_sc(im, V.txt_sprite("8 COUNTRIES VS ZOMBIE", 74, V.WHITE, 12), W / 2, 560, V.pop(t * 5))
            V.colle_sc(im, V.txt_sprite("PART 2!", 120, V.YEL, 14), W / 2, 680, V.pop(t * 5 - 0.5))
        # appel a suivre au milieu
        if T_CTA <= t < T_CTA + 2.2:
            u = t - T_CTA
            V.colle_sc(im, V.pilule_sp(self.cta, 110), W / 2, 700, V.pop(u * 4) * (1 - 0.05 * (0.5 + 0.5 * math.sin(u * 14))))
            V.colle_sc(im, V.txt_sprite("TO SEE WHO ESCAPES", 54, V.WHITE, 10), W / 2, 805, V.pop(u * 4 - 0.3))
        # la fin
        if fin:
            u = t - T_FIN
            V.colle_sc(im, self.st_win, W / 2, 760, V.pop(u * 3))
            V.colle_sc(im, V.txt_sprite("CANADA ESCAPES!", 92, V.YEL, 12), W / 2, 900, V.pop(u * 4 - 0.4))
            if u > 1.8:
                V.colle_sc(im, V.txt_sprite("WHO RUNS IN PART 3?", 70, V.WHITE, 12), W / 2, 1010, V.pop((u - 1.8) * 4))
                V.colle_sc(im, V.txt_sprite("COMMENT YOUR COUNTRY!", 66, V.YEL, 12), W / 2, 1095, V.pop((u - 2.1) * 4))
            d = ImageDraw.Draw(im)
            for x, y0, v, ph, col in self.confettis:
                y = y0 + v * u
                if 0 < y < H:
                    xx = x + 30 * math.sin(ph + t * 4)
                    d.rectangle((xx - 9, y - 5, xx + 9, y + 5), fill=col)
        # retention
        d = ImageDraw.Draw(im)
        u = min(1.0, t / T_FIN)
        d.rounded_rectangle((40, 1868, W - 40, 1896), radius=14, fill=(0, 0, 0, 160))
        d.rounded_rectangle((46, 1873, 46 + (W - 92) * u, 1891), radius=9, fill=V.YEL)
        V.colle_sc(im, self.kik_mini, 46 + (W - 92) * u, 1882)
        if 2.0 <= t < T_FIN and not (T_CTA <= t < T_CTA + 2.2):
            V.colle_sc(im, self.etiquette, 470, 1620, 1 + 0.03 * math.sin(t * 9))
        return im.convert("RGB")


def son(total):
    buf = np.zeros(int((total + 1) * SR), dtype=np.float32)

    def add(t, sig):
        a = int(t * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(sig)] += sig[:len(buf) - a]

    def ton(f, dd, amp, dec):
        tt = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)

    def grogne(dd=0.9, amp=0.35):
        tt = np.arange(int(dd * SR)) / SR
        b = np.random.default_rng(4).standard_normal(len(tt)).astype(np.float32)
        b = np.convolve(b, np.ones(60) / 60, mode="same")
        mod = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt)
        return (amp * 6 * b * mod * np.sin(np.pi * tt / dd) + 0.15 * np.sin(2 * np.pi * 70 * tt) * np.sin(np.pi * tt / dd)).astype(np.float32)

    add(0.2, grogne(1.2, 0.45))
    for to in T_OUT:
        add(to - 0.8, grogne(0.7, 0.3))
        sq = np.sign(np.sin(2 * np.pi * 110 * np.arange(int(0.3 * SR)) / SR)) * 0.2 * np.exp(-3 * np.arange(int(0.3 * SR)) / SR)
        add(to, sq.astype(np.float32))
    for k in range(int(T_FIN * 6)):                         # pas de course
        add(k / 6 + 0.05, ton(180 + 30 * (k % 2), 0.05, 0.12, 60))
    add(T_CTA, ton(1568, 0.5, 0.25, 7) + ton(2093, 0.5, 0.12, 7))
    for j, f in enumerate((523, 659, 784, 1047, 1319)):
        add(T_FIN + j * 0.1, ton(f, 0.5, 0.3, 6))
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "archives-code/ff"))
    import flags_in_flag as F
    mus = (0.12 * F.parkour_music(total + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    return np.clip(buf, -0.97, 0.97)


def rend(out, cta):
    f = Film(cta)
    buf = son(TOTAL)[:int(TOTAL * SR)]
    wavf = out + ".wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(int(TOTAL * FPS)):
        pr.stdin.write(np.asarray(f.image(fi / FPS)).tobytes())
    pr.stdin.close()
    pr.wait()
    os.remove(wavf)
    print("ok", out, round(TOTAL, 1))


def couverture(out=f"{OUT}/Cover_Zombie_Part2.jpg"):
    f = Film()
    im = f.ciel.copy()
    im.alpha_composite(pelouse(0), (0, 820))
    V.colle_sc(im, f.zombies[(4, 3)], 300, 1150, 1.15)
    for i, (c, _) in enumerate(PAYS[:4]):
        V.colle_sc(im, coureur(c, i * 0.3, peur=True), 640 + (i % 2) * 220, 1250 + (i // 2) * 180)
    V.colle_sc(im, V.txt_sprite("8 COUNTRIES", 130, V.WHITE, 16), W / 2, 230)
    V.colle_sc(im, V.txt_sprite("VS ZOMBIE!", 150, V.YEL, 16), W / 2, 400)
    V.colle_sc(im, V.pilule_sp("PART 2", 80, V.WHITE, V.RED), W / 2, 560)
    V.colle_sc(im, V.txt_sprite("WHO ESCAPES?", 96, V.WHITE, 14), W / 2, 1700)
    im.convert("RGB").save(out, quality=93)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] == ["stills"]:
        f = Film()
        for t in (0.6, 3.0, 5.2, 15.0, T_FIN + 2.6):
            f.image(t).save(f"{OUT}/s_{t:05.1f}.jpg", quality=85)
        couverture()
    elif sys.argv[1:] == ["go"]:
        rend(f"{OUT}/zombie_part2_youtube.mp4", "SUBSCRIBE")
        rend(f"{OUT}/zombie_part2_tiktok_facebook.mp4", "FOLLOW")
        couverture()
