#!/usr/bin/env python3
"""Met la fin « SUBSCRIBE » sur les Shorts verticaux deja decoupes (recettes/a-publier/tiktok/<serie>-NN.mp4),
dont l'ancienne fin « FOLLOW FOR PART n » est incrustee dans l'image. Sortie : recettes/a-publier/youtube/.

  - 2,4 s avant la fin (la ou l'ancien texte arrive), un gros bouton rouge SUBSCRIBE le recouvre et se fait cliquer ;
  - a la fin, l'image se fige, Grip dit « Subscribe for part n! … » (voix Harry dans voix_subscribe/) et sa bulle
    recouvre la derniere bulle de la video.
Les versions TikTok ne changent pas.

  python3 fin_subscribe.py stills odd-one-out-tiktok 5      -> 3 images de controle
  python3 fin_subscribe.py go odd-one-out-tiktok 5 6 7 …    -> les videos
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import carton_subscribe as CS

ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, "recettes/a-publier/tiktok")
OUT = os.path.join(ROOT, "recettes/a-publier/youtube")
VOIX = os.path.join(HERE, "voix_subscribe")
# serie -> (nombre de parties, fichier voix par numero de partie suivante, accroche de la bulle)
SERIES = {
    "odd-one-out-tiktok": (11, "beat", "THINK YOU CAN BEAT IT?"),
    "25-more-states-tiktok": (9, "find", "CAN YOU FIND THEM ALL?"),
    "25-states-tiktok": (11, "find", "CAN YOU FIND THEM ALL?"),
    "europe-tiktok": (11, "find", "CAN YOU FIND THEM ALL?"),
}
ANCIEN = 2.4                     # l'ancien texte FOLLOW arrive 2,4 s avant la fin
CS.PW, CS.PH = 900, 150          # bouton assez large pour recouvrir « FOLLOW FOR MORE FLAGS »
CS.K = CS.PH / 114
CS.ENTREE = 1.0                  # il apparait d'un coup, pour ne jamais laisser voir l'ancien texte
CS.BULLE_WH = (744, 178)
CS.QUEUE = (0.04, 0.15, 0.02)    # la queue part vers Grip, a gauche
BULLE_XY = (248, 1084)
BOUTON_XY = (0, 845)             # centre du bouton a y=995, sur l'ancien texte
WORK = "/tmp/carton_vertical"


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def plan(serie, k):
    n, kind, teaser = SERIES[serie]
    if k >= n:
        return os.path.join(VOIX, "more.mp3"), ("SUBSCRIBE FOR MORE FLAGS!", "A NEW FLAG QUIZ EVERY DAY")
    return os.path.join(VOIX, f"{kind}-{k + 1:02d}.mp3"), (f"SUBSCRIBE FOR PART {k + 1}!", teaser)


def commande(serie, k, still=None):
    src = os.path.join(SRC, f"{serie}-{k:02d}.mp4")
    d = dur(src)
    vf, lignes = plan(serie, k)
    vd = dur(vf)
    rall = 0.05 + vd + 0.4                              # image figee pendant que Grip parle
    D2 = d + rall
    bulle, bouton = CS.carton(WORK, *lignes, tag=f"{serie}-{k:02d}")
    fv = (f"[0:v]tpad=stop_mode=clone:stop_duration={rall + 0.5:.2f}[m];"
          + CS.filtre("m", "v", D2, 2, 1, duree=ANCIEN + rall, duree_bulle=rall + 0.15, bulle_xy=BULLE_XY, bouton_xy=BOUTON_XY))
    fa = (f";[0:a]afade=t=out:st={d - 0.25:.2f}:d=0.25,apad=pad_dur={rall + 0.5:.2f}[a0];"
          f"[3:a]adelay={round((d + 0.05) * 1000)}:all=1,volume=0.8[a1];"
          f"[a0][a1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    fc = fv if still is not None else fv + fa
    base = ["ffmpeg", "-v", "error", "-y", "-i", src,
            "-itsoffset", f"{d - ANCIEN:.3f}", "-framerate", "30", "-i", bouton,
            "-itsoffset", f"{d - 0.15:.3f}", "-framerate", "30", "-i", bulle, "-i", vf, "-filter_complex", fc]
    if still is not None:
        out = f"still_{serie}_{k:02d}_{still:+.1f}.png"
        subprocess.run(base + ["-map", "[v]", "-ss", f"{d + still:.3f}", "-frames:v", "1", out], check=True)
        return out
    os.makedirs(OUT, exist_ok=True)
    name = os.path.join(OUT, f"{serie.replace('-tiktok', '-short')}-{k:02d}.mp4")
    subprocess.run(base + ["-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-t", f"{D2:.3f}",
                           "-movflags", "+faststart", name + ".tmp.mp4"], check=True)
    os.replace(name + ".tmp.mp4", name)
    meta = os.path.join(SRC, f"{serie}-{k:02d}.json")
    if os.path.exists(meta):
        with open(meta, encoding="utf-8") as fh, open(name[:-4] + ".json", "w", encoding="utf-8") as o:
            o.write(fh.read())
    return name, round(D2, 1)


if __name__ == "__main__":
    cmd, serie = sys.argv[1], sys.argv[2]
    for k in [int(x) for x in sys.argv[3:]]:
        if cmd == "stills":
            print([commande(serie, k, still=s) for s in (-2.3, -0.6, 2.0)])
        else:
            print(commande(serie, k), flush=True)
