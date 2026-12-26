#!/usr/bin/env python3
"""Kik vs Grip : « le cube qui devient un drapeau ». Kik crie un pays trop vite, Grip attend la fin.

  python3 flag_cube.py test 1 6 9 ...    images de controle dans /tmp/w/cube
  python3 flag_cube.py go                rendu complet /tmp/w/cube/kik-cube-01.mp4
  python3 flag_cube.py mini              couverture /tmp/w/cube/kik-cube-01.jpg

Idee prise d'un Short de Ballandia (cube 3 x 3 qui se resout en drapeau, fausse piste en route), refaite en duel
avec nos personnages, notre decor et nos paires. Couleurs verifiees le 24 dec. 2026 (dessins flag-icons + Factbook) :
Allemagne puis Belgique, Pays-Bas puis France, Bolivie puis Lituanie puis Mali, fin ouverte Irlande / Cote d'Ivoire.
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv
sys.argv = ["x", "black"]
sys.path.insert(0, HERE)
import flag_v3 as V  # noqa: E402

sys.argv = _argv
W, H, FPS, SR = 1080, 1920, 30, 44100
OUT, NOM = "/tmp/w/cube", "kik-cube-02"
VOIX1 = os.path.join(HERE, "voix_cube_01")       # repliques reprises du Short 01
VOIXS = os.path.join(HERE, "voix_cube_serie")    # repliques propres aux episodes 2 a 4
TEMPO, MOVE = 1.2, 0.56
REFLEX, SOUFFLE, POSE = 1.1, 0.45, 1.0   # temps pour deviner, temps avant la reponse de Grip, temps sur la reponse
YEL, WHITE, BLACK, RED, GREEN, BLUE = V.YEL, V.WHITE, V.BLACK, V.RED, V.GREEN, V.BLUE
C = dict(k=(24, 24, 30), r=(222, 30, 40), y=(255, 206, 0), w=(250, 250, 250), b=(0, 70, 180), g=(0, 154, 73), o=(255, 136, 0),
         l=(0, 161, 222), m=(0, 114, 198))
import cube_serie_script as S  # noqa: E402
NOMS = dict(HU="Hungary", BG="Bulgaria", AT="Austria", ENG="England", JP="Japan", BD="Bangladesh", PW="Palau", AM="Armenia",
            RO="Romania", SL="Sierra Leone", GA="Gabon", EE="Estonia", YE="Yemen", DE="Germany", NG="Nigeria", IE="Ireland",
            FR="France", IT="Italy", LT="Lithuania", ML="Mali", GN="Guinea", NL="Netherlands", LU="Luxembourg", BE="Belgium")
HOOK = "This cube solves itself into a flag. Guess it before Kik does!"
SUB = "One point for me. Subscribe, and try to beat Kik!"
COMMENT = "Comment before it stops!"
NOGUESS = "I'm not guessing this one!"
EP, G, K, MUET = None, [], [], False


def episode(n):
    """Charge l'episode n : textes de Grip (G) et de Kik (K), dans l'ordre ou ils sont dits."""
    global EP, G, K, NOM
    EP = dict(S.EPISODES[n], n=n)
    m = EP["manches"]
    G = [HOOK, m[0][2], SUB, m[1][2], m[2][2], EP["ouvert"][1], COMMENT]
    K = [m[0][1], m[1][1], m[2][1], NOGUESS]
    NOM = f"kik-cube-{n:02d}"


def rows(a, b, c):
    return [a * 3, b * 3, c * 3]


def cols(a, b, c):
    return [a + b + c] * 3


def melange(etat, graine, secours="wrg"):
    rng = np.random.default_rng(graine)
    for base in (etat, rows(*secours)):
        t = list("".join(base))
        for _ in range(4000):
            rng.shuffle(t)
            g = ["".join(t[i * 3:i * 3 + 3]) for i in range(3)]
            if all(len(set(r)) > 1 for r in g) and all(len({g[0][j], g[1][j], g[2][j]}) > 1 for j in range(3)):
                return g
    return g


def sens(grille):
    """'c' pour un drapeau a bandes verticales (les 3 lignes sont pareilles), sinon 'r'."""
    return "c" if grille[0] == grille[1] == grille[2] else "r"


def chemin(a, b, par):
    """Etats intermediaires de a vers b, une rangee ('r') ou une colonne ('c') a la fois."""
    out, cur = [], [list(r) for r in a]
    for i in range(3):
        for j in range(3):
            if par == "r":
                cur[i][j] = b[i][j]
            else:
                cur[j][i] = b[j][i]
        out.append((["".join(r) for r in cur], par, i))
    return out


# ------------------------------------------------------------------ la voix
def charge(chemin_mp3, txt):
    """Le son d'une replique. Sans fichier (voix pas encore enregistree) : un silence de la bonne longueur, pour l'apercu."""
    global MUET
    if not os.path.exists(chemin_mp3):
        MUET = True
        return np.zeros(int((0.3 + 0.058 * len(txt)) * SR), dtype=np.float32)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", chemin_mp3, "-af", f"atempo={TEMPO}", "-f", "f32le",
                          "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    p = np.frombuffer(raw, dtype=np.float32)
    fort = np.where(np.abs(p) > 0.02)[0]
    return p[max(0, fort[0] - 900):min(len(p), fort[-1] + 2600)] if len(fort) else p


def apres(txt, mot):
    return txt.index(mot) / len(txt)


def plan():
    """Ligne de temps d'un episode : sons [(t, qui, i)], coups [(t, etat_avant, etat_apres, par, i)], evenements."""
    n = EP["n"]
    fg = [f"{VOIX1}/g1.mp3", f"{VOIXS}/ep{n}_g1.mp3", f"{VOIX1}/g3.mp3", f"{VOIXS}/ep{n}_g2.mp3", f"{VOIXS}/ep{n}_g3.mp3",
          f"{VOIXS}/ep{n}_g4.mp3", f"{VOIX1}/g7.mp3"]
    fk = [f"{VOIXS}/ep{n}_k1.mp3", f"{VOIXS}/ep{n}_k2.mp3", f"{VOIXS}/ep{n}_k3.mp3", f"{VOIX1}/k4.mp3"]
    pg = [charge(f, G[i]) for i, f in enumerate(fg)]
    pk = [charge(f, K[i]) for i, f in enumerate(fk)]
    dg, dk = [len(p) / SR for p in pg], [len(p) / SR for p in pk]
    sons, coups, ev, manches = [], [], {}, []
    etat = {"cur": None}
    F = S.F

    def joue(t, etapes):
        for (e, par, i) in etapes:
            coups.append((t, etat["cur"], e, par, i))
            etat["cur"] = e
            t += MOVE
        return t

    def dit(t, qui, i):
        sons.append((t, qui, i))
        return t + (dg[i] if qui == "g" else dk[i])

    def revele(t, i, code, etapes):
        """Le cube repart, et Grip dit le vrai pays au moment ou le dernier coup se termine."""
        fin = joue(t, etapes)
        debut = max(t, fin - dg[i] * apres(G[i], NOMS[code]))
        return dit(debut, "g", i), debut + dg[i] * apres(G[i], NOMS[code])

    def cri(code):
        return NOMS[code].upper() + "!"

    def depart(m, codes, graine):
        tous = "".join(dict.fromkeys("".join("".join(F[c]) for c in codes)))
        etat["cur"] = melange(F[codes[0]], graine, (tous + "wrg")[:3])
        m["depart"] = etat["cur"]

    # ---- manche 1 : l'accroche, un piege, puis l'appel a s'abonner
    (a, b), t = EP["manches"][0][0], 0.1
    m0 = dict(debut=0.0, total=6)
    depart(m0, [a, b], n * 10 + 1)
    fin_voix = dit(t, "g", 0)
    fin_cube = joue(0.45, chemin(etat["cur"], F[a], sens(F[a])))
    t = max(fin_voix + 0.05, fin_cube + REFLEX)
    tk = t
    t = dit(t, "k", 0) + SOUFFLE
    t, t_res = revele(t, 1, b, chemin(F[a], F[b], sens(F[b])))
    m0.update(resolu=t_res, pays=cri(b), devine=[(tk, cri(a))])
    t += 0.6
    ev["abonne"] = t
    t = dit(t, "g", 2) + 0.25
    m0["fin"] = t
    manches.append(m0)
    # ---- manche 2 : un piege
    a, b = EP["manches"][1][0]
    m1 = dict(debut=t, total=6)
    depart(m1, [a, b], n * 10 + 2)
    t = joue(t + 0.45, chemin(etat["cur"], F[a], sens(F[a]))) + REFLEX
    tk = t
    t = dit(t, "k", 1) + SOUFFLE
    t, t_res = revele(t, 3, b, chemin(F[a], F[b], sens(F[b])))
    m1.update(resolu=t_res, pays=cri(b), devine=[(tk, cri(a))])
    t += POSE
    m1["fin"] = t
    manches.append(m1)
    # ---- manche 3 : deux pieges
    a, b, c = EP["manches"][2][0]
    m2 = dict(debut=t, total=9)
    depart(m2, [a, b, c], n * 10 + 3)
    t = joue(t + 0.45, chemin(etat["cur"], F[a], sens(F[a]))) + REFLEX
    tk = t
    t_b = joue(t + dk[2] * 0.3, chemin(F[a], F[b], sens(F[b])))   # le cube repart pendant que Kik parle
    t = max(dit(t, "k", 2), t_b + 0.7) + SOUFFLE
    t, t_res = revele(t, 4, c, chemin(F[b], F[c], sens(F[c])))
    m2.update(resolu=t_res, pays=cri(c), devine=[(tk, cri(a)), (t_b - 0.15, cri(b))])
    t += POSE
    m2["fin"] = t
    manches.append(m2)
    # ---- manche 4 : deux drapeaux possibles, sans reponse
    x, _q, etiquette = EP["ouvert"]
    m3 = dict(debut=t, total=4, ouvert=True, pays=etiquette, alt=F[S.JUMEAU[x]])
    depart(m3, [x], n * 10 + 4)
    t = joue(t + 0.45, chemin(etat["cur"], F[x], sens(F[x]))) + 0.5
    ev["miroir"] = t
    t = dit(t, "g", 5) + 0.1
    t = dit(t, "k", 3) + 0.1
    ev["decompte"] = t
    t = dit(t, "g", 6) + 0.2
    t = max(t, ev["decompte"] + 2.3)
    m3.update(resolu=1e9, fin=t + 0.6, devine=[])
    manches.append(m3)
    return dict(pg=pg, pk=pk, dg=dg, dk=dk, sons=sons, coups=coups, ev=ev, manches=manches, total=t + 0.6)


# ------------------------------------------------------------------ dessin
GS, GAP = 214, 16          # taille d'une tuile, espace


def tuile(col, sx=1.0):
    im = Image.new("RGBA", (GS, GS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = max(6, int(GS * sx))
    x0 = (GS - w) // 2
    d.rounded_rectangle((x0, 0, x0 + w - 1, GS - 1), radius=min(30, w // 2), fill=C[col])
    if w > 60:
        d.rounded_rectangle((x0 + 12, 12, x0 + w - 13, 60), radius=22, fill=tuple(min(255, v + 46) for v in C[col]))
    d.rounded_rectangle((x0, 0, x0 + w - 1, GS - 1), radius=min(30, w // 2), outline=(0, 0, 0, 90), width=min(4, max(1, w // 4)))
    return im


_tu = {}


def cube(etat, anim=None, miroir=None):
    """anim = (etat_avant, par, i, u) : la rangee ou colonne i se retourne (u de 0 a 1). miroir = u d'un retournement complet."""
    cote = 3 * GS + 4 * GAP + 36
    im = Image.new("RGBA", (cote, cote), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, cote - 1, cote - 1), radius=56, fill=WHITE)
    d.rounded_rectangle((8, 8, cote - 9, cote - 9), radius=50, fill=(74, 84, 118))
    for r in range(3):
        for c in range(3):
            col, sx = etat[r][c], 1.0
            if anim:
                avant, par, i, u = anim
                if (par == "r" and r == i) or (par == "c" and c == i):
                    sx = abs(math.cos(u * math.pi))
                    col = avant[r][c] if u < 0.5 else etat[r][c]
            if miroir is not None:
                sx = abs(math.cos(miroir * math.pi))
            k = (col, round(sx, 2))
            if k not in _tu:
                _tu[k] = tuile(col, k[1])
            im.alpha_composite(_tu[k], (18 + GAP + c * (GS + GAP), 18 + GAP + r * (GS + GAP)))
    return V.ombre_portee(im, 14, 20, 14, 150)


_st = {}


def sous_titre(txt, k, qui):
    cle = (txt, k)
    if cle in _st:
        return _st[cle]
    mots = txt.upper().split()
    rangs = [mots] if len(txt) <= 26 else [mots[:(len(mots) + 1) // 2], mots[(len(mots) + 1) // 2:]]
    f = V.font(62)
    im = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n, esp = 0, 20
    vif = YEL if qui == "g" else (120, 220, 255)
    for r, rang in enumerate(rangs):
        larg = sum(d.textlength(m, font=f) for m in rang) + esp * (len(rang) - 1)
        x = (W - larg) / 2
        y = 95 if len(rangs) == 1 else 55 + 82 * r
        for m in rang:
            if n <= k:
                d.text((x, y), m, font=f, fill=vif if n == k else WHITE, anchor="lm", stroke_width=10, stroke_fill=BLACK)
            x += d.textlength(m, font=f) + esp
            n += 1
    _st[cle] = im
    return im


def mot_courant(txt, u):
    mots = txt.split()
    tot = sum(len(m) + 1 for m in mots)
    c = 0
    for k, m in enumerate(mots):
        c += len(m) + 1
        if u * tot < c:
            return k
    return len(mots) - 1


def rend(stills=None):
    os.makedirs(OUT, exist_ok=True)
    P = plan()
    total, ev, manches, coups = P["total"], P["ev"], P["manches"], P["coups"]
    n = int(total * FPS)
    vg, vk = np.zeros(int((total + 1) * SR), dtype=np.float32), np.zeros(int((total + 1) * SR), dtype=np.float32)
    for (t, qui, i) in P["sons"]:
        p = P["pg"][i] if qui == "g" else P["pk"][i]
        a = int(t * SR)
        (vg if qui == "g" else vk)[a:a + len(p)] += p
    hop = SR // FPS
    rg = np.array([np.sqrt(np.mean(vg[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n + 2)])
    rk = np.array([np.sqrt(np.mean(vk[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n + 2)])
    bg = V.fond()
    titre = V.txt_sprite("GUESS THE FLAG FIRST!", 84, YEL, 14)
    grips = {(e, b): V.grip(e, b, 350) for e in ("smug", "grumpy", "panicked") for b in (0, 1, 2)}
    kiks = {e: V.kik(e, 240) for e in ("shocked", "cheer", "happy", "determined")}
    CY = 850

    def image(fi):
        t = fi / FPS
        im = bg.copy()
        mi = max(i for i, m in enumerate(manches) if t >= m["debut"])
        m = manches[mi]
        V.colle_sc(im, titre, W / 2, 165, 1 + 0.02 * math.sin(t * 5))
        # score
        pts = sum(1 for x in manches if t >= x["resolu"])
        V.colle(im, V.pilule_sp("KIK  0", 56, WHITE, BLUE), 300, 300)
        bat = 1.0
        for x in manches:
            if 0 <= t - x["resolu"] < 0.5:
                bat = 1 + 0.3 * math.sin((t - x["resolu"]) / 0.5 * math.pi)
        V.colle_sc(im, V.pilule_sp(f"GRIP  {pts}", 56, WHITE, GREEN), 780, 300, bat)
        # etat du cube
        etat, anim, faits = m["depart"], None, 0
        for (tc, avant, apres_, par, i) in coups:
            if m["debut"] <= tc < m["fin"] and t >= tc:
                faits += 1
                etat = apres_
                anim = (avant, par, i, (t - tc) / MOVE) if t < tc + MOVE else None
        miroir = None
        if m.get("ouvert") and t >= ev["miroir"]:
            ph = ((t - ev["miroir"]) % 1.0) / 0.45
            k = int((t - ev["miroir"]) // 1.0)
            deux = (etat, m["alt"])
            etat = deux[(k + 1) % 2]
            if ph < 1:
                miroir = ph
                if ph < 0.5:
                    etat = deux[k % 2]
        entree = V.ease((t - m["debut"]) / 0.3) if mi else 1.0
        V.colle(im, cube(etat, anim, miroir), W / 2 + 1300 * (1 - entree), CY)
        # compteur
        reste = m["total"] - faits
        resolu = t >= m["resolu"]
        if m.get("ouvert"):
            txt, col = (("1 MOVE LEFT", RED) if t >= ev["miroir"] else (f"{reste} MOVES LEFT", (40, 48, 80)))
        elif resolu:
            txt, col = "SOLVED!", GREEN
        else:
            txt, col = (f"{reste} MOVES LEFT" if reste > 1 else "1 MOVE LEFT"), (40, 48, 80)
        V.colle(im, V.pilule_sp(txt, 60, WHITE, col), W / 2, 420)
        # etiquette sous le cube : ce que Kik crie, puis le vrai pays
        bas_y = 1262
        abo = mi == 0 and ev["abonne"] <= t < m["fin"]
        if abo:
            V.colle_sc(im, V.pilule_sp("SUBSCRIBE", 96, WHITE, RED), W / 2, bas_y - 4,
                       V.pop((t - ev["abonne"]) / 0.3) * (1 + 0.05 * abs(math.sin((t - ev["abonne"]) * 7))))
        elif resolu:
            V.colle_sc(im, V.pilule_sp(m["pays"], 78, WHITE, GREEN), W / 2, bas_y, V.pop((t - m["resolu"]) / 0.3))
        elif m.get("ouvert") and t >= ev["miroir"]:
            V.colle_sc(im, V.pilule_sp(m["pays"], 50 if len(m["pays"]) <= 24 else 42, WHITE, BLUE), W / 2, bas_y, V.pop((t - ev["miroir"]) / 0.3))
        else:
            cri = [(tc, nom) for tc, nom in m["devine"] if t >= tc]
            if cri:
                tc, nom = cri[-1]
                V.colle_sc(im, V.pilule_sp("KIK: " + nom, 60, WHITE, BLUE), W / 2, bas_y, V.pop((t - tc) / 0.25))
        if m.get("ouvert") and t >= ev["decompte"]:
            k = int((t - ev["decompte"]) / 0.75)
            if 0 <= k < 3:
                uu = ((t - ev["decompte"]) / 0.75) % 1
                V.colle_sc(im, V.txt_sprite(str(3 - k), 230, YEL, 20), 540, CY, 1.3 - 0.3 * uu)
        # personnages
        bg_ = 2 if rg[fi] > 0.09 else (1 if rg[fi] > 0.03 else 0)
        parle_k = rk[fi] > 0.03
        frais = resolu and t - m["resolu"] < 1.6
        ge = "smug" if (frais or bg_) else "grumpy"
        if m.get("ouvert") and t >= ev["miroir"]:
            ge, ke = "panicked", "determined"
        elif frais:
            ke = "shocked"
        elif parle_k:
            ke = "cheer"
        else:
            ke = "happy"
        V.colle(im, grips[(ge, bg_)], 190, 1690 + (6 * math.sin(t * 6) if bg_ else 0))
        V.colle(im, kiks[ke], 800, 1665 + (-22 * abs(math.sin(t * 10)) if parle_k else 4 * math.sin(t * 3)))
        # sous-titres mot par mot (jaune = Grip, bleu clair = Kik)
        for (ts, qui, i) in P["sons"]:
            txt, dur = (G[i], P["dg"][i]) if qui == "g" else (K[i], P["dk"][i])
            if ts - 0.03 <= t < ts + dur + 0.12:
                im.alpha_composite(sous_titre(txt, mot_courant(txt, (t - ts) / dur), qui), (0, 1322))
        return im.convert("RGB")

    if stills is not None:
        for s in stills:
            image(min(n - 1, int(s * FPS))).save(f"{OUT}/t{s:05.1f}.jpg", quality=88)
        print("plan", round(total, 2), [(round(m["debut"], 1), round(min(m["resolu"], 999), 1)) for m in manches], {k: round(v, 1) for k, v in ev.items()})
        return
    buf = (vg + vk)[:int(total * SR)].copy() * 0.95

    def add(t, sig):
        a = int(t * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(sig)] += sig[:len(buf) - a]

    def ton(f, dd, amp, dec):
        tt = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)

    def clac():
        nn = int(0.07 * SR)
        b = np.random.default_rng(2).standard_normal(nn).astype(np.float32)
        return (0.35 * b * np.exp(-np.arange(nn) / SR * 70)).astype(np.float32) + ton(320, 0.07, 0.25, 50)

    def whoosh():
        nn = int(0.35 * SR)
        b = np.random.default_rng(1).standard_normal(nn).astype(np.float32)
        return (0.66 * np.convolve(b, np.ones(40) / 40, mode="same") * np.sin(np.linspace(0, np.pi, nn)) ** 2).astype(np.float32)

    for (tc, *_r) in coups:
        add(tc + MOVE * 0.4, clac())
    for m in manches:
        if m["debut"] > 0:
            add(m["debut"], whoosh())
        if m["resolu"] < 1e8:
            for j, f in enumerate((659, 784, 1047, 1319)):
                add(m["resolu"] + j * 0.08, ton(f, 0.4, 0.26, 6))
    add(ev["abonne"], ton(1568, 0.5, 0.22, 7))
    tm = ev["miroir"]
    while tm < total - 0.3:
        add(tm + 0.18, clac())
        tm += 1.0
    for j in range(3):
        add(ev["decompte"] + j * 0.75, ton(1175 if j == 2 else 880, 0.22, 0.33, 12))
    sys.path.insert(0, os.path.join(V.ROOT, "archives-code/ff"))
    import flags_in_flag as F
    mus = (0.08 * F.parkour_music(total + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    buf = np.clip(buf, -0.97, 0.97)
    out = f"{OUT}/{NOM}{'-apercu-muet' if MUET else ''}.mp4"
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
    os.makedirs(OUT, exist_ok=True)
    question, etat = S.COUVERTURES[EP["n"]]
    im = V.fond()
    V.texte(im, (W / 2, 230), "THIS CUBE", 170, YEL, 20)
    V.texte(im, (W / 2, 420), "BECOMES A FLAG", 112, WHITE, 18)
    V.colle(im, cube(etat), W / 2, 900)
    V.pilule(im, W / 2, 1330, question, 64 if len(question) <= 20 else 50, WHITE, RED)
    V.colle(im, V.grip("smug", 2, 440), 250, 1620)
    V.colle(im, V.kik("cheer", 280), 800, 1650)
    im.convert("RGB").save(f"{OUT}/{NOM}.jpg", quality=92)
    print("ok", f"{OUT}/{NOM}.jpg")


if __name__ == "__main__":
    # usage : flag_cube_serie.py <episode> [test t1 t2 ... | go | mini]
    episode(int(sys.argv[1]))
    mode = sys.argv[2] if len(sys.argv) > 2 else "test"
    if mode == "go":
        rend()
        if MUET:
            print("ATTENTION : apercu MUET (voix pas encore enregistrees), a ne pas publier.")
    elif mode == "mini":
        couverture()
    else:
        rend([float(x) for x in sys.argv[3:]] or [0.0, 2.0, 5.0])
