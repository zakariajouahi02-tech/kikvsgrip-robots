#!/usr/bin/env python3
"""Kik vs Grip : la LONGUE 16:9 de la serie format Grece, 10 regles, rendue en 16:9 NATIF.

  python3 flag_v3_longue.py test   images de controle (intro, cartons ROUND, finale)
  python3 flag_v3_longue.py go     tout : intro, 10 x (carton ROUND + module), finale, assemblage, chapitres

Chaque regle est rendue plein ecran en 1920x1080 par episodes/flag_v3_wide.py (memes modules que les Shorts :
accroche, carte du monde, 2 pieges a la loupe, survivant, quiz ; mise en page paysage, carte du monde large).
Pas de reel pose dans un cadre (refuse par Zak le 24 dec. 2026).

Demande de Zak (24 dec.) : on doit SENTIR le passage d'une regle a l'autre. Donc avant chaque regle, un carton
plein ecran « ROUND n » + « RULE n/10 », et Grip le DIT (« Round two! »). Une intro parlee pose le jeu, la finale
est parlee aussi (avec le subscribe). Voix Harry, vidIQ, 14 credits : voix_v3_longue/ (intro, r1..r10, fin).
L'appel subscribe du milieu des Shorts est retire de tous les modules (il est dit a la finale).

Finale : les drapeaux qui ne cassent AUCUNE des 10 regles. Calcul = pays absents des 10 listes de
flag_serie_data.json, puis chaque drapeau regarde un par un (24 dec. 2026). On affiche seulement les cas nets :
  Suisse, Danemark, Algerie, Georgie, Indonesie, Maroc, Monaco, Maldives, Pologne, Singapour, Tonga (11).
Retires parce que discutables ou faux : Cote d'Ivoire et Lettonie (3 bandes, oubliees dans la liste « three »),
Madagascar (3 bandes dont une verticale), Bahrein et Qatar (dents = triangles). Pays de pays_exclus jamais montres.
On ne dit donc pas « only 11 » : « we found eleven flags still on the map. Did we miss one? ».
Intro : 8 drapeaux connus tamponnes OUT ; verifie au lancement que chacun sort bien dans une des 10 regles.
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
EPIS = os.path.dirname(ICI)
ROOT = os.path.dirname(EPIS)
_argv = sys.argv[:]
sys.argv = ["flag_v3_wide.py", "black"]
sys.path.insert(0, EPIS)
import flag_v3_wide as F  # noqa: E402

sys.argv = _argv
sys.path.insert(0, os.path.join(ROOT, "archives-code/ff"))
import flags_in_flag as FF  # noqa: E402

W, H, FPS, SR, TEMPO = 1920, 1080, 30, 44100, 1.18
OUT = "/tmp/w/longue"
WIDE = "/tmp/w/v3w"
VOIX = os.path.join(EPIS, "voix_v3_longue")
YEL, WHITE, BLACK, RED, GREEN = F.YEL, F.WHITE, F.BLACK, F.RED, F.GREEN
REGLES = [("blue", "blue"), ("black", "black"), ("yellow", "yellow"), ("a sun", "sun"), ("3 stripes", "stripes"),
          ("a bird", "bird"), ("a weapon", "weapon"), ("a plant", "plant"), ("a triangle", "triangle"), ("a circle", "circle")]
SURVIVANTS = ["CH", "DK", "DZ", "GE", "ID", "MA", "MC", "MV", "PL", "SG", "TO"]
INTRO_DRAPEAUX = ["US", "GB", "IN", "BR", "DE", "JP", "PH", "CA"]
NOMS = F.DATA["noms"]
_CLES = [F.VARIANTES[v]["cle"] for _, v in REGLES]
for _c in INTRO_DRAPEAUX:
    assert any(_c in F.DATA[k] for k in _CLES), f"{_c} ne sort dans aucune regle : pas de tampon OUT dans l'intro"
for _c in SURVIVANTS:
    assert not any(_c in F.DATA[k] for k in _CLES), f"{_c} sort dans une regle : pas un survivant"
# Jauge « FLAGS LEFT » des cartons : part des drapeaux encore en jeu avant chaque round (sans chiffre a l'ecran :
# les listes completes ne sont pas verifiees dans 2 sources, seule la finale l'est drapeau par drapeau).
# Corrections connues pour le calcul : 3 bandes oubliees (CI, LV, MG) et dents = triangles (BH, QA).
_FIX = {"three": {"CI", "LV", "MG"}, "triangle3": {"BH", "QA"}}
_reste = set(NOMS) - F.EXCLUS
RESTE = [len(_reste)]
for _k in _CLES:
    _reste -= set(F.DATA[_k]) | _FIX.get(_k, set())
    RESTE.append(len(_reste))
assert _reste == set(SURVIVANTS), sorted(_reste)
CTA_GARDE = {"yellow", "weapon"}       # subscribe DIT au milieu : rounds 3 et 7, plus la finale = 3 fois (demande de Zak)
MOT_CARTON = {6: "HALFWAY! IS YOUR FLAG STILL IN?", 9: "ALMOST NOBODY LEFT...", 10: "THE FINAL RULE!"}

_bg = None


def fond():
    global _bg
    if _bg is None:
        _bg = F.fond().convert("RGBA")
        assert _bg.size == (W, H), _bg.size
    return _bg.copy()


def voix(nom):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOIX}/{nom}.mp3", "-af", f"atempo={TEMPO}", "-f", "f32le", "-ac", "1",
                          "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def ton(f, dd, amp, dec):
    tt = np.arange(int(dd * SR)) / SR
    return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)


def whoosh(dd=0.35, amp=0.22):
    nn = int(dd * SR)
    bruit = np.random.default_rng(1).standard_normal(nn).astype(np.float32)
    env = np.sin(np.linspace(0, np.pi, nn)) ** 2
    lisse = np.convolve(bruit, np.ones(40) / 40, mode="same")
    return (amp * 3 * lisse * env).astype(np.float32)


def boum(amp=0.6):
    tt = np.arange(int(0.5 * SR)) / SR
    return (amp * np.sin(2 * np.pi * (95 - 60 * tt) * tt) * np.exp(-7 * tt)).astype(np.float32)


def rend_segment(nom, dur, image, pistes, sons, musique=0.09, fige=None, stills=None):
    """Rend un petit segment 16:9 : image(t, bouche) -> PIL, pistes = [(t, voix)], sons = [(t, signal)]."""
    os.makedirs(OUT, exist_ok=True)
    buf = np.zeros(int(dur * SR), dtype=np.float32)
    v = np.zeros_like(buf)
    for t, p in pistes:
        a = int(t * SR)
        v[a:a + len(p)] += p[:len(v) - a]
    hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2) + 1e-12) if i * hop < len(v) else 0.0 for i in range(int(dur * FPS) + 2)])

    def bouche(fi):
        x = rms[min(fi, len(rms) - 1)]
        return 2 if x > 0.09 else (1 if x > 0.025 else 0)

    if stills:
        for tt in stills:
            image(tt, bouche(int(tt * FPS))).convert("RGB").save(f"{OUT}/{nom}_{tt:05.2f}.jpg", quality=88)
        return None
    buf += v * 0.95
    for t, s in sons:
        a = int(t * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(s)] += s[:len(buf) - a]
    if musique:
        buf += (musique * FF.parkour_music(dur + 1)).astype(np.float32)[:len(buf)]
    buf = np.clip(buf, -0.97, 0.97)
    wavf = f"{OUT}/{nom}.wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    out = f"{OUT}/{nom}.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-ac", "1", "-shortest", out], stdin=subprocess.PIPE)
    dernier = None
    for fi in range(int(dur * FPS)):
        t = fi / FPS
        if not (fige and fige(t) and dernier is not None):
            dernier = np.asarray(image(t, bouche(fi)).convert("RGB")).tobytes()
        pr.stdin.write(dernier)
    pr.stdin.close()
    pr.wait()
    os.remove(wavf)
    return out


# ------------------------------------------------------------------ intro parlee
def intro(stills=None):
    p = voix("intro")
    d = len(p) / SR
    dur = 0.25 + d + 0.45
    cartes = {c: F.ombre_portee(F.carte_drapeau(c, 300, 20, 10), 10, 12, 8, 130) for c in INTRO_DRAPEAUX}
    pos = [(465 + k % 4 * 330, 470 + k // 4 * 270) for k in range(8)]
    t_out = [0.25 + d * 0.27 + k * (d * 0.30 / 8) for k in range(8)]      # « Break one, and your flag disappears! »
    t_break, t_q = 0.25 + d * 0.22, 0.25 + d * 0.62
    st = F.tampon("OUT!", 84)

    def image(t, b):
        im = fond()
        F.colle_sc(im, F.txt_sprite("10 RULES", 170, YEL, 18), W / 2, 105, F.pop(t * 5) * (1 + 0.03 * math.sin(t * 8)))
        if t >= t_break:
            F.colle_sc(im, F.pilule_sp("BREAK ONE = YOUR FLAG DISAPPEARS!", 58, WHITE, RED), W / 2, 265, F.pop((t - t_break) * 5))
        for k, c in enumerate(INTRO_DRAPEAUX):
            x, y = pos[k]
            F.colle_sc(im, cartes[c], x, y, F.pop((t - 0.04 * k) * 6))
            if t >= t_out[k]:
                F.colle_sc(im, st, x + 20, y + 10, F.pop((t - t_out[k]) * 5))
        if t >= t_q:
            F.colle_sc(im, F.pilule_sp("WHICH FLAGS SURVIVE THEM ALL?", 74, WHITE, GREEN), W / 2, 965, F.pop((t - t_q) * 5) * (1 + 0.03 * math.sin(t * 9)))
        F.colle_sc(im, F.grip("smug", b, 400), 165, 790 + 6 * math.sin(t * 5))
        F.colle_sc(im, F.kik("shocked", 230), 1760, 830 - abs(math.sin(t * 9)) * 40 * (t >= t_out[0]))
        return im

    sons = [(0.0, whoosh())] + [(t, ton(300 - 12 * k, 0.12, 0.25, 18) + boum(0.15)[:int(0.12 * SR)]) for k, t in enumerate(t_out)]
    sons += [(t_q, ton(880, 0.25, 0.3, 10))]
    return rend_segment("seg_intro", dur, image, [(0.25, p)], sons, stills=stills)


# ------------------------------------------------------------------ carton « ROUND n »
def carton(i, stills=None):
    n = i + 1
    p = voix(f"r{n}")
    d = len(p) / SR
    dur = 0.2 + d + 0.55
    mot = MOT_CARTON.get(n)
    f0, f1 = RESTE[max(i - 1, 0)] / RESTE[0], RESTE[i] / RESTE[0]

    def image(t, b):
        im = fond()
        F.eclats(im, W / 2, 400, 430 + 12 * math.sin(t * 10), 16)
        F.colle_sc(im, F.txt_sprite(f"ROUND {n}", 300, YEL, 26), W / 2, 400, F.pop(t * 6) * (1 + 0.04 * math.sin(t * 12)), rot=int(3 * math.sin(t * 14)))
        F.colle_sc(im, F.pilule_sp(f"RULE {n}/10", 96, WHITE, RED), W / 2, 690, F.pop((t - 0.15) * 5))
        if mot and t >= 0.35:
            F.colle_sc(im, F.txt_sprite(mot, 60, WHITE, 10), W / 2, 800, F.pop((t - 0.35) * 5))
        dr = ImageDraw.Draw(im)
        fr = f0 + (f1 - f0) * F.ease(min(max((t - 0.25) / 0.7, 0), 1))      # la jauge se vide pendant le carton
        bx0, bx1, by = 640, 1400, 882
        dr.rounded_rectangle((bx0 - 8, by - 26, bx1 + 8, by + 26), 26, fill=BLACK)
        dr.rounded_rectangle((bx0, by - 18, bx1, by + 18), 18, fill=(30, 50, 110))
        colj = GREEN if fr > 0.4 else (YEL if fr > 0.15 else RED)
        dr.rounded_rectangle((bx0, by - 18, bx0 + max(36, (bx1 - bx0) * fr), by + 18), 18, fill=colj)
        dr.text((bx0 - 24, by + 3), "FLAGS LEFT", font=F.font(40), fill=WHITE, anchor="rm", stroke_width=7, stroke_fill=BLACK)
        for k in range(10):                             # ou on en est : 10 pastilles
            x = W / 2 - 4.5 * 84 + k * 84
            col = GREEN if k < i else (YEL if k == i else (30, 50, 110))
            r = 30 if k == i else 24
            dr.ellipse((x - r - 6, 965 - r - 6, x + r + 6, 965 + r + 6), fill=BLACK)
            dr.ellipse((x - r, 965 - r, x + r, 965 + r), fill=col)
            dr.text((x, 967), str(k + 1), font=F.font(30 if k == i else 24), fill=BLACK if k <= i else WHITE, anchor="mm")
        F.colle_sc(im, F.grip("smug", b, 420), 190, 760 + 6 * math.sin(t * 5))
        F.colle_sc(im, F.kik("cheer", 250), 1730, 800 - abs(math.sin(t * 10)) * 60)
        if t < 0.12:                                    # flash d'entree
            im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (255, 255, 255, int(210 * (1 - t / 0.12)))))
        return im

    sons = [(0.0, whoosh(0.3, 0.3)), (0.04, boum()), (0.2 + d, ton(1175, 0.2, 0.25, 12))]
    return rend_segment(f"seg_round_{n}", dur, image, [(0.2, p)], sons, stills=stills)


# ------------------------------------------------------------------ un module (regle) en 16:9 natif
def module(i):
    nom, var = REGLES[i]
    out = f"{WIDE}/flag_v3_{var}.mp4"
    if not os.path.exists(out):
        os.makedirs(WIDE, exist_ok=True)
        env = dict(os.environ, RULE_TAG=f"{i + 1}/10")
        env.pop("KEEP_CTA", None)
        if var in CTA_GARDE:
            env["KEEP_CTA"] = "1"
        subprocess.run([sys.executable, os.path.join(EPIS, "flag_v3_wide.py"), var, "go"], check=True, env=env)
    return out


# ------------------------------------------------------------------ finale parlee
POS = [(150 + c * 250, 330 + r * 235) for r in range(3) for c in range(4)][:11]   # grille 4 + 4 + 3, moitie gauche


def finale(stills=None):
    p = voix("fin")
    d = len(p) / SR
    t_v = 0.3
    t_drap = [t_v + d * 0.18 + k * (d * 0.36 / 11) for k in range(11)]             # « we found eleven flags still on the map »
    t_pil, t_q, t_sub = t_v + d * 0.50, t_v + d * 0.60, t_v + d * 0.86
    t_fin = t_v + d + 1.6
    dur = t_fin + 10.5                                                              # 10 s de place libre pour l'ecran de fin
    cartes = {c: F.ombre_portee(F.carte_drapeau(c, 200, 16, 8), 8, 10, 8, 130) for c in SURVIVANTS}

    def image(t, b):
        im = fond()
        F.colle_sc(im, F.txt_sprite("10 RULES LATER...", 96, YEL, 14), 640, 90, F.pop(t * 5))
        if t >= 0.6:
            F.colle_sc(im, F.txt_sprite("WHO IS STILL ON THE MAP?", 62, WHITE, 10), 640, 195, F.pop((t - 0.6) * 5))
        dr = ImageDraw.Draw(im)
        for k, c in enumerate(SURVIVANTS):
            if t >= t_drap[k]:
                x, y = POS[k]
                F.colle_sc(im, cartes[c], x, y, F.pop((t - t_drap[k]) * 6))
                n = NOMS[c].upper()
                dr.text((x, y + 100), n, font=F.font(30 if len(n) < 12 else 25), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=BLACK)
        if t >= t_pil:
            F.colle_sc(im, F.pilule_sp("WE FOUND 11 SURVIVORS", 62, WHITE, GREEN), 640, 995, F.pop((t - t_pil) * 5))
        if t < t_fin:
            if t >= t_q:
                F.colle_sc(im, F.txt_sprite("DID WE MISS ONE?", 76, WHITE, 12), 1560, 200, F.pop((t - t_q) * 5))
                F.colle_sc(im, F.pilule_sp("COMMENT YOUR COUNTRY!", 52, WHITE, RED), 1560, 320, F.pop((t - t_q - 0.3) * 5))
            if t >= t_sub:
                u = t - t_sub
                F.colle_sc(im, F.pilule_sp("SUBSCRIBE", 96, WHITE, RED), 1560, 470, F.pop(u * 4) * (1 - 0.06 * (0.5 + 0.5 * math.sin(u * 14))))
            F.colle_sc(im, F.grip("smug", b, 400), 1450, 830 + 6 * math.sin(t * 5))
            F.colle_sc(im, F.kik("cheer" if t >= t_pil else "shocked", 230), 1710, 880)
        else:
            u = t - t_fin
            F.colle_sc(im, F.txt_sprite("WATCH NEXT", 84, YEL, 12), 1560, 150, F.pop(u * 5))
            F.colle_sc(im, F.txt_sprite("DID WE MISS ONE? COMMENT!", 40, WHITE, 8), 1560, 990, F.pop((u - 0.2) * 5))
        return im

    sons = [(0.0, whoosh())] + [(t, ton(520 + 45 * k, 0.18, 0.28, 14)) for k, t in enumerate(t_drap)]
    sons += [(t_pil + j * 0.09, ton(f, 0.45, 0.25, 6)) for j, f in enumerate((659, 784, 1047, 1319))]
    sons += [(t_sub, ton(1568, 0.5, 0.25, 7) + ton(2093, 0.5, 0.12, 7))]
    return rend_segment("seg_fin", dur, image, [(t_v, p)], sons, fige=lambda t: t > t_fin + 0.9, stills=stills)


def duree(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout.strip())


def go():
    os.makedirs(OUT, exist_ok=True)
    segs, chap = [intro()], ["0:00 10 rules"]
    t = duree(segs[0])
    for i in range(10):
        c, m = carton(i), module(i)
        chap.append(f"{int(t // 60)}:{int(t % 60):02d} Rule {i + 1}: {REGLES[i][0]}")
        segs += [c, m]
        t += duree(c) + duree(m)
    chap.append(f"{int(t // 60)}:{int(t % 60):02d} The survivors")
    segs.append(finale())
    with open(f"{OUT}/liste.txt", "w") as fh:
        for s in segs:
            fh.write(f"file '{s}'\n")
    out = f"{OUT}/kik-long-12-flag-rules-10.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/liste.txt", "-c:v", "libx264", "-preset",
                    "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-ac", "1",
                    "-movflags", "+faststart", out], check=True)
    open(f"{OUT}/chapitres.txt", "w").write("\n".join(chap) + "\n")
    print("ok", out, round(duree(out), 1), "\n" + "\n".join(chap))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "test":
        os.makedirs(OUT, exist_ok=True)
        intro(stills=[0.3, 2.6, 4.9])
        carton(1, stills=[0.3, 1.2])
        carton(5, stills=[1.2])
        carton(9, stills=[2.2])
        finale(stills=[3.4, 6.6])
    elif cmd == "go":
        go()
