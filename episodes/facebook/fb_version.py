#!/usr/bin/env python3
"""Version Facebook d'un episode de drapeaux : debut qui frappe tout de suite.
1) on part du rendu brut (sans « PART 1/2 » ni « Follow for Part 2 », qui n'ont pas de sens dans une video entiere) ;
2) le montage « solo » ajoute seulement le rappel « + FOLLOW » au milieu et le bouton de fin ;
3) on colle devant un debut rapide : les moments ou Kik trouve les drapeaux (« Netherlands! », « France! »...),
   moins d'une seconde chacun, pour qu'il se passe quelque chose des la 1re seconde.
Usage : python3 fb_version.py missouri|argentina|ohio sortie.mp4"""
import importlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CONF = {  # module, rendu brut, nombre de drapeaux montres au debut, hauteur du bouton de fin
    "missouri": ("missouri", "mo_raw.mp4", 3, 1045),
    "argentina": ("argentina", "ar_raw.mp4", 2, 1020),
    "ohio": ("ohio", "ohio_raw.mp4", 2, 1020),
}
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
       "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2"]


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def main():
    key, out = sys.argv[1], sys.argv[2]
    mod, raw, n, end_y = CONF[key]
    M = importlib.import_module(mod)
    tmp = f"/tmp/fb_{key}"
    os.makedirs(tmp, exist_ok=True)
    solo = f"{tmp}/solo.mp4"
    env = dict(os.environ, END_Y=str(end_y), END_LABEL="+ FOLLOW FOR MORE FLAGS")
    # bouton du debut hors de l'ecran : le debut reste propre
    run(["python3", os.path.join(HERE, "flashy_ohio.py"), os.path.join(HERE, raw), solo, "solo",
         str(round(M.T(1), 2)), "-2000", "-2000"], env=env)
    parts = []
    for i, (tf, _, _) in enumerate(M.FOUND[:n]):
        p = f"{tmp}/c{i}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, tf - 0.45):.3f}", "-i", solo, "-t", "0.95"] + ENC + [p])
        parts.append(p)
    body = f"{tmp}/body.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", solo] + ENC + [body])
    parts.append(body)
    lst = f"{tmp}/list.txt"
    with open(lst, "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in parts)
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst] + ENC + ["-movflags", "+faststart",
                                                                                        out + ".tmp.mp4"])
    os.replace(out + ".tmp.mp4", out)
    print("OK", out)


if __name__ == "__main__":
    main()
