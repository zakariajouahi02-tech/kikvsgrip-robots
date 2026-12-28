#!/usr/bin/env python3
"""Kik vs Grip : longue « REAL OR FAKE? » 16:9, 30 drapeaux, 6 niveaux, SANS VOIX (0 credit).

  python3 flag_fake_longue.py test 5 12 30 ...   images de controle dans /tmp/w/rfl
  python3 flag_fake_longue.py go                 rendu complet /tmp/w/rfl/kik-long-13-real-or-fake.mp4
  python3 flag_fake_longue.py mini               miniature /tmp/w/rfl/kik-long-13-real-or-fake.jpg

Kik a truque des drapeaux, Grip la demasque. Le dernier reste sans reponse (commentaires).
Faits verifies le 28 dec. 2026 dans 2 sources :
  Tchad / Roumanie : bleu du Tchad plus fonce (CIA Factbook Tchad et Roumanie, Wikipedia).
  Nouvelle-Zelande / Australie : etoiles rouges bordees de blanc vs etoiles blanches (mch.govt.nz, Te Ara, SBS).
  Luxembourg / Pays-Bas : bleu du Luxembourg plus clair (CIA Factbook Luxembourg, FOTW).
  Nepal : seul drapeau national non rectangulaire (CIA Factbook, Wikipedia).
  USA : 13 bandes ; les autres legendes decrivent seulement l'image du vrai drapeau.
"""
import functools
import math
import os
import random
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
import flag_fake as FF  # noqa: E402
import son_drapeau as S  # noqa: E402

sys.argv = _argv
W, H, FPS, SR = 1920, 1080, 30, 44100
OUT = "/tmp/w/rfl"
NOM = "kik-long-14-real-or-fake"
YEL, WHITE, BLACK, RED, GREEN, BLUE = V.YEL, V.WHITE, V.BLACK, V.RED, V.GREEN, V.BLUE
ORANGE, PURPLE = (255, 140, 20), (150, 60, 200)

# (titre du niveau, couleur, secondes de reflexion, manches)
# manche : (code affiche, nom, reponse, legende, truc). truc : ("mirror"|"flip"|"us11") | ("swap", p1, p2) | ("recolor", p, rgb) | ("other", code)
NIVEAUX = [
    ("EASY", GREEN, 3.5, [
        ("IT", "ITALY", "FAKE", "THE LEFT STRIPE IS GREEN", ("recolor", (0.1, 0.5), (120, 185, 235))),
        ("CA", "CANADA", "REAL", "100% REAL!", None),
        ("BE", "BELGIUM", "FAKE", "BLACK GOES ON THE LEFT", ("mirror",)),
        ("GB", "UNITED KINGDOM", "REAL", "100% REAL!", None),
        ("SE", "SWEDEN", "FAKE", "BLUE FIELD, YELLOW CROSS", ("swap", (0.1, 0.1), (0.36, 0.5))),
    ]),
    ("EASY", GREEN, 3.5, [
        ("NL", "NETHERLANDS", "FAKE", "RED GOES ON TOP", ("flip",)),
        ("KR", "SOUTH KOREA", "REAL", "100% REAL!", None),
        ("IN", "INDIA", "FAKE", "ORANGE GOES ON TOP", ("flip",)),
        ("MX", "MEXICO", "REAL", "100% REAL!", None),
        ("AR", "ARGENTINA", "FAKE", "THE STRIPES ARE LIGHT BLUE", ("recolor", (0.5, 0.08), (60, 170, 90))),
    ]),
    ("MEDIUM", YEL, 4.0, [
        ("IE", "IRELAND", "FAKE", "THAT'S IVORY COAST! GREEN GOES LEFT", ("mirror",)),
        ("GR", "GREECE", "REAL", "100% REAL!", None),
        ("HU", "HUNGARY", "FAKE", "RED GOES ON TOP", ("flip",)),
        ("DK", "DENMARK", "FAKE", "RED FIELD, WHITE CROSS", ("swap", (0.1, 0.1), (0.4, 0.5))),
        ("NP", "NEPAL", "REAL", "THE ONLY FLAG THAT ISN'T A RECTANGLE", None),
    ]),
    ("HARD", ORANGE, 4.5, [
        ("CO", "COLOMBIA", "FAKE", "YELLOW GOES ON TOP", ("flip",)),
        ("LT", "LITHUANIA", "REAL", "100% REAL!", None),
        ("BG", "BULGARIA", "FAKE", "WHITE GOES ON TOP", ("flip",)),
        ("PT", "PORTUGAL", "FAKE", "GREEN GOES ON THE LEFT", ("mirror",)),
        ("NO", "NORWAY", "FAKE", "THAT'S ICELAND! NORWAY IS RED", ("swap", (0.1, 0.1), (0.36, 0.5))),
    ]),
    ("VERY HARD", RED, 5.0, [
        ("EE", "ESTONIA", "FAKE", "BLUE GOES ON TOP", ("flip",)),
        ("FI", "FINLAND", "REAL", "100% REAL!", None),
        ("ID", "INDONESIA", "FAKE", "THAT'S POLAND! RED GOES ON TOP", ("flip",)),
        ("MZ", "MOZAMBIQUE", "REAL", "YES, IT REALLY HAS A RIFLE!", None),
        ("US", "USA", "FAKE", "THE REAL ONE HAS 13 STRIPES", ("us11",)),
    ]),
    ("IMPOSSIBLE", PURPLE, 5.0, [
        ("RO", "ROMANIA", "FAKE", "THAT'S CHAD! ROMANIA'S BLUE IS LIGHTER", ("other", "TD")),
        ("AU", "AUSTRALIA", "FAKE", "THAT'S NEW ZEALAND! (RED STARS)", ("other", "NZ")),
        ("SI", "SLOVENIA", "FAKE", "THAT'S SLOVAKIA'S FLAG!", ("other", "SK")),
        ("LU", "LUXEMBOURG", "FAKE", "THAT'S THE NETHERLANDS! LUXEMBOURG IS LIGHTER", ("other", "NL")),
        ("MC", "MONACO", None, "REAL OR FAKE? COMMENT!", None),
    ]),
]
CHECK = {1: "COMMENT YOUR SCORE!", 2: "10/10? YOU'RE GOOD!", 3: "IT GETS HARDER NOW...", 4: "STILL PERFECT?", 5: "ONLY 1% GET HERE!"}


# ------------------------------------------------------------------ drapeaux
def vrai(code, w=1600):
    im = V.FD.flag_img(code, w).convert("RGBA")
    fond = Image.new("RGBA", im.size, (235, 240, 250, 255))       # Nepal : la forme se voit sur fond clair
    fond.alpha_composite(im)
    out = fond.convert("RGB")
    if code == "NP":                                               # le hors-drapeau sort en noir : on le remet clair
        a = np.asarray(out).copy()
        a[(a.max(-1) < 12)] = (235, 240, 250)
        out = Image.fromarray(a)
    return out


def _px(a, p):
    return a[int(p[1] * (a.shape[0] - 1)), int(p[0] * (a.shape[1] - 1))].astype(np.float32)


def _poids(a, c, r=70.0):
    return np.clip(1 - np.linalg.norm(a - c, axis=-1) / r, 0, 1)[..., None]


def faux(code, truc, w=1600):
    t = truc[0]
    if t == "other":
        return vrai(truc[1], w)
    if t == "us11":
        return FF.truque("US", w)
    im = vrai(code, w)
    if t == "mirror":
        return ImageOps.mirror(im)
    if t == "flip":
        return ImageOps.flip(im)
    a = np.asarray(im).astype(np.float32)
    if t == "recolor":
        c = _px(a, truc[1])
        a = a + _poids(a, c) * (np.array(truc[2], np.float32) - c)
    elif t == "swap":
        c1, c2 = _px(a, truc[1]), _px(a, truc[2])
        w1, w2 = _poids(a, c1), _poids(a, c2)
        a = a + w1 * (c2 - c1) + w2 * (c1 - c2)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def carte(im, w, cadre=14):
    return FF.carte(im, w, 30, cadre)


# ------------------------------------------------------------------ plan
T_ENTREE, T_Q, T_REV = 0.45, 1.0, 2.9
T_NIV, T_CHECK, T_INTRO, T_FIN = 2.4, 3.2, 5.0, 13.0


def plan():
    seq, t = [("intro", 0.0, T_INTRO, {})], T_INTRO
    n = 0
    for k, (lab, col, tim, manches) in enumerate(NIVEAUX):
        seq.append(("niveau", t, T_NIV, {"k": k}))
        t += T_NIV
        for m in manches:
            n += 1
            d = T_ENTREE + T_Q + tim + (T_REV if m[2] else 4.5)
            seq.append(("manche", t, d, {"k": k, "m": m, "n": n, "tim": tim}))
            t += d
        if k < len(NIVEAUX) - 1:
            seq.append(("check", t, T_CHECK, {"k": k + 1}))
            t += T_CHECK
    seq.append(("fin", t, T_FIN, {}))
    t += T_FIN
    return seq, t


# ------------------------------------------------------------------ rendu
class Rendu:
    def __init__(self):
        self.bg = S.to_pil(S.fond())
        self.R = S.Rendu()
        self.titre = V.txt_sprite("REAL OR FAKE?", 64, YEL, 9)
        self.grips = {(e, b): V.grip(e, b, 330) for e in ("smug", "grumpy", "panicked") for b in (0, 2)}
        self.kiks = {e: V.kik(e, 230) for e in ("shocked", "cheer", "happy", "determined")}
        self.st = {"FAKE": V.tampon("FAKE!", 150, RED, -10), "REAL": V.tampon("REAL!", 170, GREEN, 10), None: V.tampon("???", 190, BLUE, -8)}
        self.cartes = {}

    def cartes_de(self, m):
        code, nom, rep, leg, truc = m
        if code not in self.cartes:
            grand = carte(faux(code, truc) if (rep == "FAKE") else vrai(code), 860)
            petit = carte(vrai(code), 300, 8) if rep == "FAKE" else None
            self.cartes[code] = (grand, petit)
        return self.cartes[code]

    def barre_haut(self, img, k, n):
        lab, col = NIVEAUX[k][0], NIVEAUX[k][1]
        V.colle(img, self.titre, 260, 62)
        V.colle(img, V.pilule_sp(f"LEVEL {k + 1}: {lab}", 40, WHITE, col), 1660, 62)
        V.colle(img, V.pilule_sp(f"FLAG {n}/30", 40, WHITE, (30, 40, 90)), 960, 62)

    def persos(self, img, t, ge, ke, parle=False, saut=0.0):
        V.colle(img, self.kiks[ke], 210, 760 - saut + 5 * math.sin(t * 3))
        V.colle(img, self.grips[(ge, 2 if parle and int(t * 8) % 2 else 0)], 1700, 740 + 5 * math.sin(t * 2.6 + 1))

    @functools.lru_cache(maxsize=8)
    def bulle_sp(self, txt):
        f = V.font(54)
        tw = int(ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f))
        w, h = tw + 70, 104
        sp = Image.new("RGBA", (w + 60, h + 50), (0, 0, 0, 0))
        d = ImageDraw.Draw(sp)
        d.polygon([(w - 90, h - 20), (w + 50, h + 44), (w - 30, h - 6)], fill=WHITE, outline=BLACK, width=7)
        d.rounded_rectangle((4, 4, w, h), radius=46, fill=WHITE, outline=BLACK, width=7)
        d.polygon([(w - 86, h - 26), (w + 36, h + 34), (w - 34, h - 10)], fill=WHITE)
        d.text((4 + w / 2, h / 2 + 6), txt, font=f, fill=(20, 24, 60), anchor="mm")
        return sp

    def bulle(self, img, txt, u):
        V.colle_sc(img, self.bulle_sp(txt), 1520, 400, V.pop(u * 4))

    def intro(self, img, t, u):
        V.colle_sc(img, self.R.rayons().rotate(u * 20), 960, 470, V.pop(u * 2))
        S.texte(img, (960, 190), "REAL OR FAKE?", 140, YEL, 14)
        if u > 0.6:
            V.colle_sc(img, V.pilule_sp("KIK FAKED SOME OF THESE 30 FLAGS", 60, WHITE, RED), 960, 360, V.pop((u - 0.6) * 4))
        codes = ["JP", "BR", "FR", "SE", "CA", "MX"]
        for i, c in enumerate(codes):
            x = 360 + i * 240
            V.colle_sc(img, carte(vrai(c, 400), 200, 8), x, 560, V.pop((u - 1.0 - i * 0.12) * 4))
        if u > 2.4:
            V.colle_sc(img, V.pilule_sp("EASY  >  MEDIUM  >  HARD  >  IMPOSSIBLE", 48, WHITE, (30, 40, 90)), 960, 760, V.pop((u - 2.4) * 4))
        if u > 3.3:
            S.texte(img, (960, 900), "THE LAST ONE FOOLS EVERYONE", 66, WHITE, 8)
        self.persos(img, t, "smug", "happy")

    def niveau(self, img, t, u, k):
        lab, col, tim, _ = NIVEAUX[k]
        V.colle_sc(img, self.R.rayons().rotate(u * 30), 960, 500, V.pop(u * 3))
        S.texte(img, (960, 330), f"LEVEL {k + 1}", 110, WHITE, 12)
        V.colle_sc(img, V.pilule_sp(lab, 130, WHITE, col), 960, 520, V.pop((u - 0.2) * 4) * (1 + 0.03 * math.sin(t * 8)))
        if u > 0.7:
            S.texte(img, (960, 720), f"{tim:g} SECONDS PER FLAG", 54, YEL, 7)
        self.persos(img, t, "panicked" if k >= 4 else "smug", "determined", saut=12 * abs(math.sin(u * 7)))

    def check(self, img, t, u, k):
        V.colle_sc(img, self.R.rayons().rotate(u * 25), 960, 430, V.pop(u * 3))
        S.texte(img, (960, 170), "CHECKPOINT", 70, WHITE, 8)
        n = 5 * k
        V.colle_sc(img, V.txt_sprite(f"{n}/{n}?", 220, YEL, 18), 960, 400, V.pop(u * 4 - 0.3) * (1 + 0.04 * math.sin(t * 8)))
        if u > 0.9:
            txt = "SUBSCRIBE" if k == 3 else f'COMMENT "{n}/{n}"'
            V.colle_sc(img, V.pilule_sp(txt, 84, WHITE, RED), 960, 620, V.pop((u - 0.9) * 4) * (1 + 0.04 * math.sin(t * 9)))
        if u > 1.5:
            S.texte(img, (960, 790), CHECK[k], 60, WHITE, 7)
        self.R.confettis(img, 10 if k == 5 else k, u)
        self.persos(img, t, "smug", "cheer", saut=18 * abs(math.sin(u * 6)))

    def manche(self, img, t, u, k, m, n, tim):
        code, nom, rep, leg, truc = m
        grand, petit = self.cartes_de(m)
        self.barre_haut(img, k, n)
        e = V.ease(u / T_ENTREE)
        V.colle(img, grand, 960 + 1400 * (1 - e), 560)
        V.colle_sc(img, V.pilule_sp(nom, 64, WHITE, BLUE), 960, 160, V.pop((u - 0.2) / 0.3))
        t_tim = T_ENTREE + T_Q
        t_rev = t_tim + tim
        if T_ENTREE * 0.6 <= u < t_rev:
            self.bulle(img, "REAL OR FAKE?", (u - T_ENTREE * 0.6))
        if t_tim <= u < t_rev:
            f = 1 - (u - t_tim) / tim
            img.alpha_composite(FF.barre(f), (510, 945))
            V.colle_sc(img, S.compte_sp(math.ceil(f * tim), f, RED if f < 0.34 else YEL), 1500, 980, 1.1)
        if u >= t_rev:
            du = u - t_rev
            if rep == "FAKE":
                V.colle_sc(img, self.st["FAKE"], 760, 800, V.pop(du / 0.3))
                if du > 0.45:
                    s = V.pop((du - 0.45) / 0.3)
                    V.colle_sc(img, petit, 1600, 330, s)
                    V.colle_sc(img, V.pilule_sp("THE REAL ONE", 34, WHITE, GREEN), 1600, 470, s)
            elif rep == "REAL":
                V.colle_sc(img, self.st["REAL"], 960, 560, V.pop(du / 0.3))
            else:
                V.colle_sc(img, self.st[None], 960, 560, V.pop(du / 0.3) * (1 + 0.04 * math.sin(t * 9)))
            if du > 0.35:
                col = {"FAKE": RED, "REAL": GREEN}.get(rep, BLUE)
                taille = 52 if len(leg) <= 30 else 40
                V.colle_sc(img, V.pilule_sp(leg, taille, WHITE, col), 960, 985, V.pop((du - 0.35) / 0.3))
            if rep is None and du > 1.6:
                V.colle_sc(img, V.pilule_sp("SUBSCRIBE", 70, WHITE, RED), 1600, 330, V.pop((du - 1.6) * 4) * (1 + 0.05 * math.sin(t * 8)))
        # reactions
        if u >= t_rev and rep == "FAKE":
            ge, ke = "smug", "shocked"
        elif u >= t_rev and rep == "REAL":
            ge, ke = "grumpy", "cheer"
        elif u >= t_rev:
            ge, ke = "panicked", "happy"
        else:
            ge, ke = "smug", ("determined" if u >= t_tim else "happy")
        saut = 26 * abs(math.sin((u - t_rev) * 9)) if (t_rev <= u < t_rev + 0.7) else 0
        self.persos(img, t, ge, ke, parle=(T_ENTREE * 0.6 <= u < t_tim) or (t_rev <= u < t_rev + 0.8), saut=saut)

    def fin(self, img, t, u):
        S.texte(img, (960, 170), "HOW MANY DID YOU GET?", 90, YEL, 10)
        V.colle_sc(img, V.pilule_sp("COMMENT YOUR SCORE /30", 64, WHITE, RED), 960, 320, V.pop(u * 4))
        if u > 1.0:
            S.texte(img, (960, 470), "WATCH NEXT", 60, WHITE, 7)   # place libre pour l'ecran de fin YouTube
        V.colle(img, self.kiks["cheer"], 210, 760 - 14 * abs(math.sin(u * 5)))
        V.colle(img, self.grips[("smug", 0)], 1700, 740)

    def image(self, t, seq):
        img = self.bg.copy()
        typ, t0, d, k = next((s for s in seq if s[1] <= t < s[1] + s[2]), seq[-1])
        u = t - t0
        if typ == "intro":
            self.intro(img, t, u)
        elif typ == "niveau":
            self.niveau(img, t, u, k["k"])
        elif typ == "check":
            self.check(img, t, u, k["k"])
        elif typ == "manche":
            self.manche(img, t, u, k["k"], k["m"], k["n"], k["tim"])
        else:
            self.fin(img, t, u)
        return img.convert("RGB")


# ------------------------------------------------------------------ son : bruitages + musique maison
def son(seq, total):
    buf = np.zeros(int((total + 1) * SR), np.float32)

    def add(t, sig, v=1.0):
        a = int(t * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(sig)] += sig[:len(buf) - a] * v

    ton = S.ton
    nz = np.random.default_rng(1)

    def whoosh(dd=0.35, amp=0.2):
        nn = int(dd * SR)
        b = nz.standard_normal(nn).astype(np.float32)
        env = np.sin(np.linspace(0, np.pi, nn)) ** 2
        return (amp * 3 * np.convolve(b, np.ones(40) / 40, mode="same") * env).astype(np.float32)

    def buzzer():
        tt = np.arange(int(0.32 * SR)) / SR
        sq = np.sign(np.sin(2 * np.pi * 110 * tt)) * 0.18 + np.sign(np.sin(2 * np.pi * 116 * tt)) * 0.12
        return (sq * np.exp(-3 * tt)).astype(np.float32)

    for typ, t0, d, k in seq:
        if typ == "niveau":
            add(t0, S.SFX["fanfare"], 0.8)
        elif typ == "check":
            add(t0 + 0.3, S.SFX["fanfare10"], 0.8)
            add(t0 + 0.4, S.SFX["applaudit"])
        elif typ == "manche":
            add(t0, whoosh())
            add(t0 + 0.25, S.SFX["pop"], 0.6)
            tt = t0 + T_ENTREE + T_Q
            for j in range(int(k["tim"] / 0.5)):
                add(tt + j * 0.5, ton(1500 if j % 2 == 0 else 1050, 0.05, 0.3, 60))
            r = tt + k["tim"]
            rep = k["m"][2]
            if rep == "FAKE":
                add(r, buzzer())
            elif rep == "REAL":
                add(r, S.SFX["bravo"])
            else:
                add(r, ton(392, 0.6, 0.3, 4) + ton(466, 0.6, 0.2, 4))
    sys.path.insert(0, os.path.join(V.ROOT, "archives-code/ff"))
    import flags_in_flag as F
    mus = (0.07 * F.parkour_music(total + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    fin = int((total - 1.5) * SR)
    buf[fin:] *= np.linspace(1, 0, len(buf) - fin)
    return np.clip(buf, -0.97, 0.97)[:int(total * SR)]


def rend(stills=None):
    os.makedirs(OUT, exist_ok=True)
    seq, total = plan()
    R = Rendu()
    if stills:
        for s in stills:
            R.image(s, seq).save(f"{OUT}/t{s:06.1f}.jpg", quality=88)
        print("duree", round(total, 1))
        return
    out = f"{OUT}/{NOM}.mp4"
    wavf = out + ".wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((son(seq, total) * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-af", S.FORT, "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        pr.stdin.write(np.asarray(R.image(fi / FPS, seq)).tobytes())
    pr.stdin.close()
    pr.wait()
    os.remove(wavf)
    print("ok", out, round(total, 1))


def miniature():
    os.makedirs(OUT, exist_ok=True)
    im = S.to_pil(S.fond())
    a, b = vrai("SE"), faux("SE", ("swap", (0.1, 0.1), (0.36, 0.5)))
    mix = a.copy()
    mix.paste(b.crop((800, 0, 1600, 1200)), (800, 0))
    ImageDraw.Draw(mix).line((800, 0, 800, 1200), fill=(12, 12, 20), width=16)
    V.colle(im, carte(mix, 760), 960, 600)
    S.texte(im, (560, 150), "REAL", 170, GREEN, 18)
    S.texte(im, (1340, 150), "FAKE?", 170, RED, 18)
    V.colle(im, V.pilule_sp("30 FLAGS: 1% GET THEM ALL", 64, WHITE, RED), 960, 1000)
    V.colle(im, V.grip("smug", 2, 380), 1730, 690)
    V.colle(im, V.kik("shocked", 260), 200, 720)
    im.convert("RGB").save(f"{OUT}/{NOM}.jpg", quality=92)
    print("ok", f"{OUT}/{NOM}.jpg")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    if mode == "go":
        rend()
    elif mode == "mini":
        miniature()
    else:
        rend([float(x) for x in sys.argv[2:]] or [2.0, 6.0, 9.0, 12.0])
