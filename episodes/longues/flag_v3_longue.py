#!/usr/bin/env python3
"""Kik vs Grip : la LONGUE 16:9 de la serie format Grece, 10 regles, rendue en 16:9 NATIF.

  python3 flag_v3_longue.py finale test  3 images de controle de la finale
  python3 flag_v3_longue.py go           tout : 10 modules, finale, assemblage, chapitres

Chaque regle est rendue plein ecran en 1920x1080 par episodes/flag_v3_wide.py (memes modules que les Shorts :
accroche, carte du monde, 2 pieges a la loupe, survivant, quiz ; mise en page paysage, carte du monde large).
Pas de reel pose dans un cadre (refuse par Zak le 24 dec. 2026). L'appel subscribe parle est garde une seule
fois (regle 5). Memes voix que les Shorts : zero credit.

Finale (sans voix) : les drapeaux qui ne cassent AUCUNE des 10 regles. Calcul = pays absents des 10 listes de
flag_serie_data.json, puis chaque drapeau regarde un par un (24 dec. 2026). On affiche seulement les cas nets :
  Suisse, Danemark, Algerie, Georgie, Indonesie, Maroc, Monaco, Maldives, Pologne, Singapour, Tonga (11).
Retires parce que discutables ou faux : Cote d'Ivoire et Lettonie (3 bandes, oubliees dans la liste « three »),
Madagascar (3 bandes dont une verticale), Bahrein et Qatar (dents = triangles). Pays de pays_exclus jamais montres.
On ne dit donc pas « only 11 » : la question finale est « We found 11. Did we miss one? ».
"""
import json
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
sys.argv = ["flag_v3.py", "black"]
sys.path.insert(0, EPIS)
import flag_v3 as F  # noqa: E402

sys.argv = _argv
W, H, FPS, SR = 1920, 1080, 30, 44100
OUT = "/tmp/w/longue"
YEL, WHITE, BLACK, RED, GREEN, ORANGE = F.YEL, F.WHITE, F.BLACK, F.RED, F.GREEN, (255, 170, 0)
REGLES = [("blue", "blue"), ("black", "black"), ("yellow", "yellow"), ("a sun", "sun"), ("3 stripes", "stripes"),
          ("a bird", "bird"), ("a weapon", "weapon"), ("a plant", "plant"), ("a triangle", "triangle"), ("a circle", "circle")]
CTA_GARDE = "stripes"                  # la seule regle qui garde l'appel subscribe parle
WIDE = "/tmp/w/v3w"
SURVIVANTS = ["CH", "DK", "DZ", "GE", "ID", "MA", "MC", "MV", "PL", "SG", "TO"]
NOMS = F.DATA["noms"]


def fond169():
    f = F.fond().convert("RGB").resize((W, round(1920 * W / 1080)), Image.LANCZOS)
    y = (f.height - H) // 2
    return f.crop((0, y, W, y + H)).convert("RGBA")


def module(i):
    """Rend la regle i en 16:9 natif (flag_v3_wide.py), sauf si le fichier existe deja."""
    nom, var = REGLES[i]
    out = f"{WIDE}/flag_v3_{var}.mp4"
    if not os.path.exists(out):
        env = dict(os.environ, RULE_TAG=f"{i + 1}/10")
        if var == CTA_GARDE:
            env["KEEP_CTA"] = "1"
        subprocess.run([sys.executable, os.path.join(EPIS, "flag_v3_wide.py"), var, "go"], check=True, env=env)
    return out


# ------------------------------------------------------------------ finale (20 s, sans voix)
DUR_FIN = 20.0
POS = [(150 + c * 250, 330 + r * 235) for r in range(3) for c in range(4)][:11]   # grille 4 + 4 + 3, moitie gauche


def finale(stills=None):
    os.makedirs(OUT, exist_ok=True)
    bg = fond169()
    cartes = {c: F.ombre_portee(F.carte_drapeau(c, 200, 16, 8), 8, 10, 8, 130) for c in SURVIVANTS}
    t_drap = [2.0 + k * 0.5 for k in range(11)]
    t_pil, t_q, t_fin = 7.9, 8.7, 10.4

    def image(fi):
        t = fi / FPS
        im = bg.copy()
        F.colle_sc(im, F.txt_sprite("10 RULES LATER...", 96, YEL, 14), 640, 90, F.pop(t * 5))
        if t >= 0.8:
            F.colle_sc(im, F.txt_sprite("WHO IS STILL ON THE MAP?", 62, WHITE, 10), 640, 195, F.pop((t - 0.8) * 5))
        d = ImageDraw.Draw(im)
        for k, c in enumerate(SURVIVANTS):
            if t >= t_drap[k]:
                x, y = POS[k]
                F.colle_sc(im, cartes[c], x, y, F.pop((t - t_drap[k]) * 6))
                n = NOMS[c].upper()
                d.text((x, y + 100), n, font=F.font(30 if len(n) < 12 else 25), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=BLACK)
        if t >= t_pil:
            F.colle_sc(im, F.pilule_sp("WE FOUND 11 SURVIVORS", 62, WHITE, GREEN), 640, 995, F.pop((t - t_pil) * 5))
        # moitie droite : Grip pose la question, puis la place reste libre pour l'ecran de fin YouTube
        if t < t_fin:
            if t >= t_q:
                F.colle_sc(im, F.txt_sprite("DID WE MISS ONE?", 76, WHITE, 12), 1560, 330, F.pop((t - t_q) * 5))
                F.colle_sc(im, F.pilule_sp("COMMENT YOUR COUNTRY!", 52, WHITE, RED), 1560, 450, F.pop((t - t_q - 0.3) * 5))
            F.colle_sc(im, F.grip("smug", 2 if int(t * 6) % 2 else 1, 400), 1450, 800 + 6 * math.sin(t * 5))
            F.colle_sc(im, F.kik("cheer" if t >= t_pil else "shocked", 230), 1710, 860)
        else:
            u = t - t_fin
            F.colle_sc(im, F.txt_sprite("WATCH NEXT", 84, YEL, 12), 1560, 150, F.pop(u * 5))
            F.colle_sc(im, F.txt_sprite("DID WE MISS ONE? COMMENT!", 40, WHITE, 8), 1560, 990, F.pop((u - 0.2) * 5))
        return im.convert("RGB")

    if stills:
        for tt in stills:
            image(int(tt * FPS)).save(f"{OUT}/fin_{tt:05.2f}.jpg", quality=88)
        return
    buf = np.zeros(int(DUR_FIN * SR), dtype=np.float32)

    def ton(f, dd, amp, dec):
        tt = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)

    def add(t, sig):
        a = int(t * SR)
        buf[a:a + len(sig)] += sig[:len(buf) - a]

    for k, t in enumerate(t_drap):
        add(t, ton(520 + 45 * k, 0.18, 0.3, 14))
    for j, f in enumerate((659, 784, 1047, 1319)):
        add(t_pil + j * 0.09, ton(f, 0.45, 0.3, 6))
    add(t_q, ton(880, 0.25, 0.3, 10) + ton(1320, 0.25, 0.15, 10))
    sys.path.insert(0, os.path.join(ROOT, "archives-code/ff"))
    import flags_in_flag as FF
    mus = (0.09 * FF.parkour_music(DUR_FIN + 1)).astype(np.float32)[:len(buf)]
    buf += mus
    fade = int(1.5 * SR)
    buf[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    buf = np.clip(buf, -0.97, 0.97)
    wavf = f"{OUT}/fin.wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    out = f"{OUT}/seg_fin.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-ac", "1", "-shortest", out], stdin=subprocess.PIPE)
    dernier, last_key = None, None
    for fi in range(int(DUR_FIN * FPS)):
        t = fi / FPS
        fige = (t > t_pil + 1.2 and t < t_q) or t > t_fin + 0.9          # rien ne bouge : on reutilise l'image
        if not (fige and dernier is not None and last_key == (t > t_fin)):
            dernier, last_key = np.asarray(image(fi)).tobytes(), (t > t_fin)
        pr.stdin.write(dernier)
    pr.stdin.close()
    pr.wait()
    return out


def duree(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout.strip())


def go():
    os.makedirs(OUT, exist_ok=True)
    segs = [module(i) for i in range(10)] + [finale()]
    with open(f"{OUT}/liste.txt", "w") as fh:
        for s in segs:
            fh.write(f"file '{s}'\n")
    out = f"{OUT}/kik-long-12-flag-rules-10.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/liste.txt", "-c:v", "libx264", "-preset",
                    "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-ac", "1",
                    "-movflags", "+faststart", out], check=True)
    t, chap = 0.0, []
    for i, s in enumerate(segs):
        lab = f"Rule {i + 1}: {REGLES[i][0]}" if i < 10 else "The survivors"
        chap.append(f"{int(t // 60)}:{int(t % 60):02d} {lab}")
        t += duree(s)
    open(f"{OUT}/chapitres.txt", "w").write("\n".join(chap) + "\n")
    print("ok", out, round(duree(out), 1), "\n" + "\n".join(chap))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "finale":
        finale(stills=[3.0, 9.5, 12.0])
    elif cmd == "go":
        go()
