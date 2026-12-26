#!/usr/bin/env python3
"""Kik vs Grip : « NAME THE FLAG BEFORE THE CUBE GROWS ». Drapeau mystere en 3x3, le cube grossit, moins de points a chaque palier.
  python3 flag_cube_grandit.py test 1 5 ...   images dans /tmp/w/grandit
  python3 flag_cube_grandit.py go             rendu (muet : bruitages et musique, sans voix)
Idee (pas le format) : le drapeau devient net quand le cube grossit. Notre jeu : 3 points a 3x3, 2 a 9x9, 1 a 17x17."""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv
sys.argv = ["x", "black"]
sys.path.insert(0, HERE)
import flag_v3 as V  # noqa: E402

sys.argv = _a
W, H, FPS, SR, OUT = 1080, 1920, 30, 44100, "/tmp/w/grandit"
YEL, WHITE, BLACK, RED, GREEN, BLUE = V.YEL, V.WHITE, V.BLACK, V.RED, V.GREEN, V.BLUE
CUBE, CY = 800, 880
# code, nom, cri faux de Kik, paliers [(n, duree, points)], phrase de Grip a la reponse
MANCHES = [
    ("CA", "CANADA", "PERU!", [(3, 5.5, 3), (9, 4.0, 2), (17, 3.5, 1), (45, 2.8, 0)], "THERE'S THE LEAF!"),
    ("KR", "SOUTH KOREA", "JAPAN!", [(3, 5.5, 3), (9, 4.0, 2), (17, 3.5, 1), (33, 4.8, 0)], "NICE TRY, KIK!"),
    ("MX", "MEXICO", "ITALY!", [(3, 5.5, 3), (9, 4.0, 2), (17, 3.5, 1), (33, 1.3, 0), (75, 4.4, 0)], "75x75... AN EAGLE!"),
    ("US", None, None, [(3, 9.0, 3)], None),
]
INTRO = 3.3
# Regle de Zak (26 dec.) : en 3x3 une case ne cache jamais une couleur presque aussi presente que l'autre (mesure : 40 % et plus)
_R, _B = (189, 61, 68), (25, 47, 93)
MOITIES = {("KR", 1, 1): ((205, 46, 58), (0, 71, 160))}
MOITIES.update({("US", x, y): (_R, (255, 255, 255)) for x, y in ((2, 0), (2, 1), (0, 2), (1, 2), (2, 2))})
FORCE = {("US", 1, 1): _B}                               # centre : bleu 37 %, blanc 35 %, rouge moins
VOIX = os.path.join(HERE, "voix_cube_grandit_01")
# (manche, palier) -> [(decalage, fichier)] ; manche -1 = intro. g = Grip (Harry), k = Kik (Jessica)
PAROLES = {(-1, 0): [(0.2, "g1")],
           (0, 0): [(0.1, "g2"), (3.0, "k1")], (0, 1): [(0.1, "g3")], (0, 2): [(0.1, "g4")], (0, 3): [(0.1, "g5")],
           (1, 0): [(0.1, "g6"), (2.8, "k2")], (1, 1): [(0.1, "g7")], (1, 2): [(0.1, "g8")], (1, 3): [(0.1, "g9"), (2.7, "g10")],
           (2, 0): [(0.1, "g11"), (2.8, "k3")], (2, 1): [(0.1, "g12")], (2, 2): [(0.1, "g13"), (1.7, "k4")],
           (2, 3): [(0.0, "g14")], (2, 4): [(2.1, "g15")], (3, 0): [(0.1, "g16"), (3.6, "k5"), (6.35, "g17")]}


def voix():
    """Deux pistes (Grip, Kik) placees sur le plan, silences coupes."""
    ev, total = plan()
    deb = {(m, k): a for a, b, m, k in ev}
    deb[(-1, 0)] = 0.0
    p = {"g": np.zeros(int((total + 3) * SR), np.float32), "k": np.zeros(int((total + 3) * SR), np.float32)}
    fin = 0
    for cle, l in sorted(PAROLES.items(), key=lambda x: deb[x[0]]):
        for dec, f in l:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOIX}/{f}.mp3", "-af", "atempo=1.12", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                 capture_output=True).stdout
            x = np.frombuffer(raw, np.float32)
            q = np.where(np.abs(x) > 0.02)[0]
            x = x[max(0, q[0] - 900):q[-1] + 2600]
            a = deb[cle] + dec
            if a < fin - 0.02:
                print("CHEVAUCHE", f, round(fin - a, 2))
            fin = a + len(x) / SR
            i = int(a * SR)
            p[f[0]][i:i + len(x)] += x
    return p


def grille(code, n):
    """Couleur dominante de chaque case (drapeau etire au carre), comme des autocollants."""
    im = V.FD.flag_img(code, 1500).convert("RGB").resize((n * 20, n * 20), Image.LANCZOS)
    a = np.asarray(im).astype(int).reshape(n, 20, n, 20, 3).transpose(0, 2, 1, 3, 4).reshape(n, n, 400, 3)
    out = np.zeros((n, n, 3), np.uint8)
    for y in range(n):
        for x in range(n):
            c = a[y, x]
            q = (c // 40)
            cle = q[:, 0] * 100 + q[:, 1] * 10 + q[:, 2]
            v, k = np.unique(cle, return_counts=True)
            out[y, x] = c[cle == v[k.argmax()]].mean(0)
    return out


def cube(code, n):
    g = grille(code, n)
    S = CUBE
    im = Image.new("RGBA", (S + 60, S + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, S + 59, S + 59), radius=54, fill=WHITE)
    d.rounded_rectangle((9, 9, S + 50, S + 50), radius=46, fill=(16, 18, 28))
    p = S / n
    j = 14 if n == 3 else (6 if n == 9 else (3 if n == 17 else (2 if n == 33 else 1)))
    for y in range(n):
        for x in range(n):
            b = (30 + x * p + j / 2, 30 + y * p + j / 2, 30 + (x + 1) * p - j / 2 - 1, 30 + (y + 1) * p - j / 2 - 1)
            c = FORCE.get((code, x, y)) if n == 3 and (code, x, y) in FORCE else tuple(int(v) for v in g[y, x])
            if n <= 17:
                r = p * 0.14
                d.rounded_rectangle(b, radius=r, fill=c)
                if n == 3 and (code, x, y) in MOITIES:                # honnete : 2 couleurs presque egales = case coupee en deux
                    haut, bas = MOITIES[(code, x, y)]
                    m_ = Image.new("L", im.size, 0)
                    ImageDraw.Draw(m_).rounded_rectangle(b, radius=r, fill=255)
                    f_ = Image.new("RGBA", im.size, haut + (255,))
                    ImageDraw.Draw(f_).rectangle((b[0], (b[1] + b[3]) / 2, b[2] + 1, b[3] + 1), fill=bas + (255,))
                    im.paste(f_, (0, 0), m_)
                    continue
                cl = tuple(min(255, v + 38) for v in c)
                d.line((b[0] + r, b[1] + 2, b[2] - r, b[1] + 2), fill=cl, width=max(1, int(p * 0.03)))
            else:
                d.rectangle(b, fill=c)
    return V.ombre_portee(im, 14, 20, 14, 150)


def plan():
    t, ev = INTRO, []
    for m, (code, nom, faux, pal, grip) in enumerate(MANCHES):
        for k, (n, dur, pts) in enumerate(pal):
            ev.append((t, t + dur, m, k))
            t += dur
    return ev, t


def bulle(txt, size, fg, cote):
    f = V.font(size)
    tw = ImageDraw.Draw(Image.new("RGB", (9, 9))).textlength(txt, font=f)
    w, h = int(tw + 80), int(size * 1.7)
    im = Image.new("RGBA", (w + 20, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = w * 0.7 if cote == "d" else w * 0.3
    d.polygon(((x - 34, h - 10), (x + 34, h - 10), (x + (24 if cote == "d" else -24), h + 50)), fill=BLACK)
    d.rounded_rectangle((0, 0, w, h), radius=38, fill=BLACK)
    d.rounded_rectangle((8, 8, w - 8, h - 8), radius=31, fill=WHITE)
    d.polygon(((x - 22, h - 12), (x + 22, h - 12), (x + (20 if cote == "d" else -20), h + 32)), fill=WHITE)
    d.text((w / 2, h / 2 + 3), txt, font=f, fill=fg, anchor="mm")
    return im


def points(actif, m):
    """3 PTS / 2 PTS / 1 PT : le palier en cours s'allume, les points perdus sont barres."""
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (lab, col) in enumerate((("3x3 = 3 PTS", GREEN), ("9x9 = 2 PTS", (255, 170, 0)), ("17x17 = 1 PT", RED))):
        x = 45 + i * 335
        on = i == actif
        d.rounded_rectangle((x, 14, x + 320, 112), radius=30, fill=WHITE if on else BLACK)
        d.rounded_rectangle((x + 8, 22, x + 312, 104), radius=24, fill=col if on else (52, 58, 84))
        d.text((x + 160, 65), lab, font=V.font(44), fill=WHITE if on else (150, 158, 190), anchor="mm", stroke_width=5, stroke_fill=BLACK)
        if actif > i:
            d.line((x + 30, 63, x + 290, 63), fill=RED, width=9)
    return im


_g = {}


def cg(code, n):
    if (code, n) not in _g:
        _g[(code, n)] = cube(code, n)
    return _g[(code, n)]


def rend(stills=None):
    os.makedirs(OUT, exist_ok=True)
    ev, total = plan()
    total += 0.4
    pv = voix()
    hop = SR // FPS
    rms = {c: np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(int(total * FPS) + 3)]) for c, v in pv.items()}
    bg = V.fond()
    pts = [points(i, 0) for i in range(4)]
    gr = {(e, b): V.grip(e, b, 390) for e in ("smug", "grumpy", "panicked") for b in (0, 1, 2)}
    ki = {e: V.kik(e, 230) for e in ("shocked", "cheer", "happy", "determined")}
    bul = {}

    def bb(*a):
        if a not in bul:
            bul[a] = bulle(*a)
        return bul[a]

    def persos(im, t, ge, ke, parle=None, saut=0):
        fi = int(t * FPS + 0.5)
        v, w = rms["g"][fi], rms["k"][max(0, fi - 2):fi + 3].max()
        b = 2 if v > 0.09 else (1 if v > 0.025 else 0)
        if w > 0.03:                                    # Kik parle : bouche qui s'ouvre et petit saut
            ke, saut = ("cheer" if rms["k"][fi] > 0.07 else "happy") if ke != "shocked" else ("shocked" if rms["k"][fi] > 0.07 else "determined"), 0.6
        V.colle(im, gr[(ge, b)], 180, 1665 + 5 * math.sin(t * 4))
        V.colle(im, ki[ke], 890, 1700 - abs(math.sin(t * 9)) * 50 * saut)

    def image(fi):
        t = fi / FPS
        im = bg.copy()
        if t < INTRO:
            V.colle_sc(im, V.txt_sprite("NAME THE FLAG", 124, WHITE, 16), W / 2, 170)
            V.colle_sc(im, V.txt_sprite("BEFORE THE CUBE GROWS!", 76, YEL, 13), W / 2, 295, V.pop((t - 0.5) * 4) if t > 0.5 else 0.01)
            n = 3 if t < 1.1 else (9 if t < 1.8 else (17 if t < 2.5 else 33))
            seuil = {3: 0, 9: 1.1, 17: 1.8, 33: 2.5}[n]
            V.colle_sc(im, cg("BR", n), W / 2, CY, 1 + 0.08 * max(0, 1 - (t - seuil) * 5))
            V.colle_sc(im, V.pilule_sp("THE SMALLER THE CUBE, THE MORE POINTS", 42, WHITE, BLUE), W / 2, 1400, V.pop((t - 0.9) * 4) if t > 0.9 else 0.01)
            persos(im, t, "smug", "happy", "g")
            return im.convert("RGB")
        a, b, m, k = next((e for e in ev if e[0] <= t < e[1]), ev[-1])
        code, nom, faux, pal, phrase = MANCHES[m]
        n, dur, p = pal[k]
        u = t - a
        dernier = nom is None
        rep = p == 0
        # haut : manche, taille du cube
        V.colle_sc(im, V.pilule_sp("LAST ONE" if dernier else f"FLAG {m + 1} OF 4", 54, WHITE, RED if dernier else BLUE), 250, 110)
        gros = 150 if n < 33 else (165 if n < 75 else 200)
        V.colle_sc(im, V.txt_sprite(f"{n}x{n}", gros, YEL, 18), 800 if n < 33 else 760, 125, V.pop(u * 5) * (1 + (0.05 * math.sin(t * 14) if n == 75 else 0)))
        im.alpha_composite(pts[min(k, 3)], (0, 262))
        # le cube : grossit d'un coup a chaque palier, glisse a chaque nouvelle manche
        dx, sc, rot = 0, 1.0, 0
        if k == 0 and m >= 0:
            dx = (1 - V.ease(u / 0.35)) * 1150
        elif u < 0.35:
            sc = 0.72 + 0.28 * V.pop(u / 0.35)
        if n == 75:
            sc *= 1 + 0.05 * V.ease(u / 1.2)
        V.colle_sc(im, cg(code, n), W / 2 + dx, CY, sc)
        # chrono
        if not rep:
            f = max(0.0, 1 - u / dur)
            d = ImageDraw.Draw(im)
            y0 = CY + CUBE / 2 + 62
            d.rounded_rectangle((110, y0, W - 110, y0 + 52), radius=26, fill=BLACK)
            if f > 0.03:
                d.rounded_rectangle((118, y0 + 8, 118 + (W - 236) * f, y0 + 44), radius=18, fill=RED if f < 0.34 else YEL)
            V.colle_sc(im, V.txt_sprite(str(max(1, math.ceil(f * dur))), 120, WHITE, 15), W - 105, y0 + 26, 1 + 0.2 * (1 - (f * dur) % 1) ** 3)
        # paroles
        if dernier:
            if 0.5 < u <= 7.2:
                V.colle_sc(im, V.pilule_sp("NO SECOND CHANCE. WHICH FLAG?", 48, WHITE, BLUE), W / 2, 212 + 200, V.pop((u - 0.5) * 4))
            if u > 6.2:
                V.colle_sc(im, bb("COMMENT IT!", 74, RED, "g"), 520, 1490, V.pop((u - 6.2) * 4))
            if u > 7.2:
                V.colle_sc(im, V.pilule_sp("AND YOUR SCORE OUT OF 12!", 52, WHITE, GREEN), W / 2, 412, V.pop((u - 7.2) * 4))
            persos(im, t, "panicked" if u > 6 else "smug", "shocked" if 3.4 < u < 6.2 else "determined")
        elif rep:
            fin = k == len(pal) - 1
            if fin:
                d0 = 2.0 if n == 75 else 0.15             # Mexique : le nom tombe quand Grip le dit
                if u > d0:
                    V.colle_sc(im, V.pilule_sp(nom + "!", 92, WHITE, GREEN), W / 2, 1385, V.pop((u - d0) * 4))
                elif n == 75:
                    V.colle_sc(im, V.txt_sprite("BIGGER!", 130, YEL, 16), W / 2, 1400)
                if m == 1 and u > 2.7:
                    V.colle_sc(im, V.pilule_sp("SUBSCRIBE", 104, WHITE, RED), 560, 1545, V.pop((u - 2.7) * 4) * (1 + 0.04 * math.sin(t * 13)))
                    V.colle_sc(im, V.txt_sprite("FOR BIGGER CUBES!", 58, YEL, 11), 560, 1655, V.pop((u - 3.0) * 4) if u > 3.0 else 0.01)
                elif u > d0 + 0.4:
                    V.colle_sc(im, bb(phrase, 52, BLACK, "g"), 540, 1520, V.pop((u - d0 - 0.4) * 4))
                persos(im, t, "smug", "shocked", "g", saut=0.8)
            else:
                V.colle_sc(im, V.txt_sprite("BIGGER!", 130, YEL, 16), W / 2, 1400, V.pop(u * 5))
                persos(im, t, "smug", "shocked", "g", saut=1)
        else:
            if k == 0 and u > 2.9:
                V.colle_sc(im, bb(faux, 78, RED, "d"), 700, 1500, V.pop((u - 2.9) * 4))
                persos(im, t, "smug", "cheer", saut=0.8 if u < 4.0 else 0)
            elif k > 0 and u < 2.4:
                txt = f"NOT {faux}" if k == 1 else "LAST CHANCE!"
                V.colle_sc(im, bb(txt, 62, BLACK, "g"), 500, 1500, V.pop(u * 4))
                persos(im, t, "grumpy" if k == 1 else "smug", "shocked", "g")
            else:
                persos(im, t, "smug", "determined")
        return im.convert("RGB")

    nf = int(total * FPS)
    if stills:
        for s in stills:
            image(min(nf - 1, int(s * FPS))).save(f"{OUT}/t{s:05.1f}.jpg", quality=88)
        print("total", round(total, 1))
        return
    buf = np.zeros(int(total * SR), np.float32)

    def add(t, s):
        i = int(t * SR)
        buf[i:i + len(s)] += s[:max(0, len(buf) - i)]

    def ton(f, dd, amp, dec):
        x = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * x) * np.exp(-dec * x)).astype(np.float32)

    for a, b, m, k in ev:
        n, dur, p = MANCHES[m][3][k]
        for j in range(5):                              # le cube grossit : petite montee
            add(a + j * 0.045, ton(300 + 90 * k + 70 * j, 0.12, 0.25, 18))
        if p:
            for j in range(int(dur / 0.5)):
                add(a + j * 0.5, ton(1500 if j % 2 == 0 else 1050, 0.05, 0.28, 60))
            if k == 0 and MANCHES[m][2]:
                add(a + 2.9, ton(660, 0.18, 0.3, 14) + ton(880, 0.18, 0.2, 14))
        elif k == len(MANCHES[m][3]) - 1:
            for j, f in enumerate((659, 784, 1047, 1319)):
                add(a + 0.15 + j * 0.08, ton(f, 0.45, 0.3, 6))
    sys.path.insert(0, os.path.join(V.ROOT, "archives-code/ff"))
    import flags_in_flag as F
    g = (pv["g"] + pv["k"])[:len(buf)]
    buf = buf * 0.8 + g * 0.95
    mus = (0.08 * F.parkour_music(total + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    out = f"{OUT}/kik-cube-grows-01.mp4"
    with wave.open(out + ".wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(buf, -0.97, 0.97) * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", out + ".wav",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                           "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(nf):
        pr.stdin.write(image(fi).tobytes())
    pr.stdin.close(); pr.wait(); os.remove(out + ".wav")
    print("ok", out, round(total, 1))


def couverture():
    """3x3 vert, blanc, rouge : tout le monde pense Italie."""
    os.makedirs(OUT, exist_ok=True)
    im = V.fond()
    V.texte(im, (W / 2, 210), "ITALY?", 250, YEL, 20)
    V.texte(im, (W / 2, 390), "LOOK AGAIN!", 130, WHITE, 16)
    V.colle(im, cube("MX", 3), W / 2, 890)
    V.pilule(im, W / 2, 1385, "NAME IT BEFORE THE CUBE GROWS", 54, WHITE, RED)
    V.colle(im, V.grip("smug", 2, 450), 240, 1650)
    V.colle(im, V.kik("shocked", 290), 820, 1680)
    im.convert("RGB").save(f"{OUT}/kik-cube-grows-01.jpg", quality=92)


if __name__ == "__main__":
    if sys.argv[1:2] == ["go"]:
        rend()
    elif sys.argv[1:2] == ["mini"]:
        couverture()
    else:
        rend([float(x) for x in sys.argv[2:]])
