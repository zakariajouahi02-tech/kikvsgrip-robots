#!/usr/bin/env python3
"""Kik vs Grip : la LONGUE 16:9 de la serie format Grece (flag_v2 BLUE + flag_v3), 10 regles.

  python3 flag_v3_longue.py panneaux     les 10 fonds 16:9 (un par regle) + 2 images de controle
  python3 flag_v3_longue.py finale test  3 images de controle de la finale
  python3 flag_v3_longue.py go           tout : 10 segments, finale, assemblage, chapitres

Principe : chaque episode vertical deja rendu (recettes/a-publier/youtube/flag-v*.mp4) est pose au centre d'un
cadre 16:9 (regle en cours a gauche, liste des 10 regles a droite). L'appel « subscribe » du milieu est coupe
partout sauf dans la regle 1. Aucune voix nouvelle : zero credit.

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
VW, VX = 608, 656                      # video verticale au centre : 608 x 1080
OUT = "/tmp/w/longue"
PUB = os.path.join(ROOT, "recettes", "a-publier", "youtube")
YEL, WHITE, BLACK, RED, GREEN, ORANGE = F.YEL, F.WHITE, F.BLACK, F.RED, F.GREEN, (255, 170, 0)
# (nom court, fichier, couleur du mot, coupe de l'appel subscribe en secondes ou None)
COUPES = json.load(open("/tmp/w/coupes.json")) if os.path.exists("/tmp/w/coupes.json") else {}
REGLES = [("BLUE", "flag-v2-blue", (90, 160, 255), None), ("BLACK", "flag-v3-black", (235, 235, 240), "black"),
          ("YELLOW", "flag-v3-yellow", YEL, "yellow"), ("A SUN", "flag-v3-sun", (255, 190, 0), "sun"),
          ("3 STRIPES", "flag-v3-stripes", YEL, "stripes"), ("A BIRD", "flag-v3-bird", (255, 170, 60), "bird"),
          ("A WEAPON", "flag-v3-weapon", (255, 90, 70), "weapon"), ("A PLANT", "flag-v3-plant", (90, 220, 120), "plant"),
          ("A TRIANGLE", "flag-v3-triangle", YEL, "triangle"), ("A CIRCLE", "flag-v3-circle", (255, 90, 90), "circle")]
SURVIVANTS = ["CH", "DK", "DZ", "GE", "ID", "MA", "MC", "MV", "PL", "SG", "TO"]
NOMS = F.DATA["noms"]


def fond169():
    f = F.fond().convert("RGB").resize((W, round(1920 * W / 1080)), Image.LANCZOS)
    y = (f.height - H) // 2
    return f.crop((0, y, W, y + H)).convert("RGBA")


def panneau(i):
    """Fond 16:9 de la regle i (0..9) : regle en cours a gauche, liste des 10 a droite, trou noir au centre pour la video."""
    nom, _, coul, _ = REGLES[i]
    im = fond169()
    d = ImageDraw.Draw(im)
    d.rectangle((VX - 10, 0, VX + VW + 10, H), fill=BLACK)
    d.rectangle((VX - 10, 0, VX - 5, H), fill=WHITE)
    d.rectangle((VX + VW + 5, 0, VX + VW + 10, H), fill=WHITE)
    gx = VX // 2 - 6
    F.colle_sc(im, F.pilule_sp(f"RULE {i + 1}/10", 84, WHITE, RED), gx, 120)
    F.colle_sc(im, F.txt_sprite("IF YOUR FLAG HAS", 58, WHITE, 10), gx, 270)
    F.colle_sc(im, F.txt_sprite(nom, 132 if len(nom) < 7 else (104 if len(nom) < 10 else 88), coul, 16), gx, 400)
    F.colle_sc(im, F.pilule_sp("IT DISAPPEARS!", 62, WHITE, RED), gx, 540)
    F.colle_sc(im, F.grip("smug", 2, 400), gx - 110, 850)
    F.colle_sc(im, F.kik("shocked", 220), gx + 150, 900)
    dx = VX + VW + 10 + (W - VX - VW - 10) // 2
    F.colle_sc(im, F.txt_sprite("10 RULES", 124, YEL, 16), dx, 110)
    F.colle_sc(im, F.txt_sprite("WHO SURVIVES", 64, WHITE, 10), dx, 225)
    F.colle_sc(im, F.txt_sprite("THEM ALL?", 64, WHITE, 10), dx, 300)
    for k in range(10):
        y = 400 + k * 57
        if k < i:
            sp = F.pilule_sp(f"{k + 1}. {REGLES[k][0]}  OUT", 34, (200, 205, 215), (60, 66, 86))
        elif k == i:
            sp = F.pilule_sp(f"{k + 1}. {REGLES[k][0]}", 44, WHITE, RED)
        else:
            sp = F.pilule_sp(f"{k + 1}. ???", 34, WHITE, (30, 60, 140))
        F.colle_sc(im, sp, dx, y)
    F.colle_sc(im, F.pilule_sp("SURVIVORS AT THE END", 44, WHITE, ORANGE), dx, 1005)
    return im.convert("RGB")


def panneaux():
    os.makedirs(OUT, exist_ok=True)
    for i in range(10):
        panneau(i).save(f"{OUT}/pan_{i}.png")


def segment(i):
    """Un episode pose dans son panneau. L'appel subscribe du milieu est coupe (sauf regle 1), petits fondus audio aux coupes."""
    nom, fich, _, cle = REGLES[i]
    src = os.path.join(PUB, fich + ".mp4")
    out = f"{OUT}/seg_{i}.mp4"
    vid = f"scale={VW}:{H}:flags=lanczos,setsar=1"
    if cle and cle in COUPES:
        c0, c1 = COUPES[cle]["c0"], COUPES[cle]["c1"]
        fc = (f"[1:v]trim=0:{c0},setpts=PTS-STARTPTS[va];[1:v]trim=start={c1},setpts=PTS-STARTPTS[vb];"
              f"[1:a]atrim=0:{c0},asetpts=PTS-STARTPTS,afade=t=out:st={c0 - 0.08}:d=0.08[aa];"
              f"[1:a]atrim=start={c1},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.08[ab];"
              f"[va][aa][vb][ab]concat=n=2:v=1:a=1[v1][a];[v1]{vid}[vs];[0:v][vs]overlay={VX}:0:shortest=1[v]")
    else:
        fc = f"[1:v]{vid}[vs];[0:v][vs]overlay={VX}:0:shortest=1[v];[1:a]anull[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", f"{OUT}/pan_{i}.png", "-i", src,
                    "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-ac", "1", out], check=True)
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
    panneaux()
    segs = [segment(i) for i in range(10)] + [finale()]
    with open(f"{OUT}/liste.txt", "w") as fh:
        for s in segs:
            fh.write(f"file '{s}'\n")
    out = f"{OUT}/kik-long-12-flag-rules-10.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/liste.txt", "-c:v", "libx264", "-preset",
                    "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out],
                   check=True)
    t, chap = 0.0, []
    for i, s in enumerate(segs):
        lab = f"Rule {i + 1}: {REGLES[i][0].lower()}" if i < 10 else "The survivors"
        chap.append(f"{int(t // 60)}:{int(t % 60):02d} {lab}")
        t += duree(s)
    open(f"{OUT}/chapitres.txt", "w").write("\n".join(chap) + "\n")
    print("ok", out, round(duree(out), 1), "\n" + "\n".join(chap))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "panneaux":
        panneaux()
    elif cmd == "finale":
        finale(stills=[3.0, 9.5, 12.0])
    elif cmd == "go":
        go()
