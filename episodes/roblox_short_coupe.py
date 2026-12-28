"""Short vertical tire de la longue « Is Roblox Banned in YOUR Country? » (Kik vs Grip).

Morceaux : intro, Qatar + Oman (bannis), Vietnam + Indonesie + Philippines, carte finale.
Aucun morceau ou un pays exclu est nomme (la Palestine commence a 302 s, la Russie vers 465 s).
  python3 roblox_short_coupe.py longue.mp4 [sortie.mp4]
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import son_drapeau as S  # noqa: E402
import flag_v2 as V  # noqa: E402

W, H, VY = 1080, 1920, 650
MORCEAUX = [(0.0, 12.0), (290.0, 301.6), (416.0, 431.0), (474.0, 481.5)]


def fond(out):
    img = Image.new("RGBA", (W, H), (18, 26, 58, 255))
    d = ImageDraw.Draw(img)
    cx, cy = W / 2, H / 2
    for k in range(24):
        a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 0.5) / 24
        d.polygon([(cx, cy), (cx + 2000 * math.cos(a0), cy + 2000 * math.sin(a0)),
                   (cx + 2000 * math.cos(a1), cy + 2000 * math.sin(a1))], fill=(24, 34, 72, 255))
    S.texte(img, (W / 2, 200), "IS ROBLOX BANNED", 100, S.WHITE, 11)
    S.texte(img, (W / 2, 325), "IN YOUR COUNTRY?", 100, S.YEL, 11)
    V.colle_sc(img, V.pilule_sp("COMMENT YOUR COUNTRY!", 54, S.WHITE, S.RED), W / 2, 490, 1, rot=-2)
    d = ImageDraw.Draw(img)
    d.rectangle((-10, VY - 12, W + 10, VY + 608 + 12), fill=(8, 12, 30, 255))
    S.texte(img, (W / 2, 1335), "WE CHECKED ALL 195 COUNTRIES", 60, S.WHITE, 8)
    V.colle_sc(img, V.pilule_sp("FULL VIDEO ON THE LINK BELOW!", 50, S.WHITE, S.RED), W / 2, 1460, 1)
    d = ImageDraw.Draw(img)
    for i in range(3):
        y = 1545 + i * 34
        d.polygon([(W / 2 - 46, y), (W / 2 + 46, y), (W / 2, y + 30)], fill=S.YEL, outline=S.BLACK)
    img.convert("RGB").save(out, quality=95)


def main():
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "/tmp/w/rl/roblox_short.mp4"
    bg = os.path.join(os.path.dirname(out), "fond_roblox.jpg")
    fond(bg)
    tmp = os.path.dirname(out)
    liste = []
    for i, (a, b) in enumerate(MORCEAUX):          # un morceau a la fois (peu de memoire)
        d = b - a
        f = f"{tmp}/morceau_{i}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-t", f"{d}", "-i", src, "-vf", "scale=1080:608,fps=30",
                        "-af", f"afade=t=in:d=0.12,afade=t=out:st={d - 0.15:.2f}:d=0.15", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", f], check=True)
        liste.append(f)
    with open(f"{tmp}/morceaux.txt", "w") as fh:
        fh.write("".join(f"file '{f}'\n" for f in liste))
    tot = sum(b - a for a, b in MORCEAUX)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", bg, "-f", "concat", "-safe", "0",
                    "-i", f"{tmp}/morceaux.txt", "-filter_complex",
                    f"[0:v][1:v]overlay=0:{VY}:shortest=1,format=yuv420p[o];[1:a]afade=t=out:st={tot - 0.6:.2f}:d=0.6[ao]",
                    "-map", "[o]", "-map", "[ao]", "-t", f"{tot:.2f}", "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", out], check=True)
    print("ok", out, round(tot, 1))


if __name__ == "__main__":
    main()
