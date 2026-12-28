"""Short vertical tire de la longue « Guess the Flag by Its Sound » : les 5 premiers drapeaux + le checkpoint 5.

La longue 16:9 est posee au milieu d'un fond 1080x1920 (titre en haut, appel vers la longue en bas).
  python3 son_short.py [longue.mp4] [sortie.mp4]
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

W, H = 1080, 1920
VY = 650                      # haut de la video 16:9 (1080x608)


def debut_fin():
    seq, _ = S.plan()
    q1 = next(a for a, b, t, d in seq if t == "q" and d["n"] == 1)
    c5 = next(b for a, b, t, d in seq if t == "check" and d["n"] == 5)
    return q1, c5


def fond(out):
    img = Image.new("RGBA", (W, H), (18, 26, 58, 255))
    d = ImageDraw.Draw(img)
    cx, cy = W / 2, H / 2
    for k in range(24):                                   # rayons comme dans la longue
        a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 0.5) / 24
        d.polygon([(cx, cy), (cx + 2000 * math.cos(a0), cy + 2000 * math.sin(a0)),
                   (cx + 2000 * math.cos(a1), cy + 2000 * math.sin(a1))], fill=(24, 34, 72, 255))
    S.texte(img, (W / 2, 190), "GUESS THE FLAG", 104, S.WHITE, 11)
    S.texte(img, (W / 2, 320), "BY ITS SOUND", 128, S.YEL, 13)
    V.colle_sc(img, V.pilule_sp("TURN THE SOUND ON!", 56, S.WHITE, S.RED), W / 2, 480, 1, rot=-2)
    d.rounded_rectangle((-10, VY - 12, W + 10, VY + 608 + 12), radius=0, fill=(8, 12, 30, 255))
    S.texte(img, (W / 2, 1335), "THINK YOU'RE A GENIUS?", 78, S.WHITE, 9)
    V.colle_sc(img, V.pilule_sp("FULL VIDEO ON THE LINK BELOW!", 50, S.WHITE, S.RED), W / 2, 1480, 1)
    S.texte(img, (W / 2, 1590), "ALL 48 FLAGS · 4 LEVELS", 50, S.YEL, 7)
    d = ImageDraw.Draw(img)
    for i in range(3):                                    # fleches vers le lien de la video liee
        y = 1660 + i * 34
        d.polygon([(W / 2 - 46, y), (W / 2 + 46, y), (W / 2, y + 30)], fill=S.YEL, outline=S.BLACK)
    img.convert("RGB").save(out, quality=95)


VOIX_FIN = os.path.join(HERE, "voix_son", "g_genius.mp3")     # « Think you're a genius? Full video on the link below! »


def outro(bg, out, dur):
    """Fin du Short : Grip, en grand, montre le lien et dit la phrase."""
    import numpy as np
    base = Image.open(bg).convert("RGBA")
    pan = Image.new("RGBA", (W, 608), (24, 32, 70, 255))
    S.texte(pan, (W / 2, 80), "WANT ALL 48 FLAGS?", 70, S.YEL, 8)
    vd = S.duree(VOIX_FIN)
    kik = V.kik("cheer", 230)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30",
                          "-i", "-", "-i", VOIX_FIN, "-filter_complex", "[1:a]adelay=200|200,apad[a]", "-map", "0:v", "-map", "[a]",
                          "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "1", out], stdin=subprocess.PIPE)
    for i in range(int(dur * 30)):
        t = i / 30
        img = base.copy()
        pp = pan.copy()
        parle = 0.2 <= t <= 0.2 + vd
        V.colle_sc(pp, R_GRIP, 640, 380 - (22 * abs(math.sin(t * 12)) if parle else 6 * math.sin(t * 3)), V.pop(t * 4) * 1.0)
        V.colle_sc(pp, kik, 260, 400 - 10 * abs(math.sin(t * 5)), V.pop(t * 4 - 0.3))
        img.alpha_composite(pp, (0, VY))
        p.stdin.write(np.asarray(img.convert("RGB")).tobytes())
    p.stdin.close()
    p.wait()


R_GRIP = S.Rendu().grip_sp(330)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else f"{S.OUT}/guess_the_flag_by_its_sound.mp4"
    out = sys.argv[2] if len(sys.argv) > 2 else f"{S.OUT}/by_its_sound_short.mp4"
    a, b = debut_fin()
    a += 0.05                     # la 1re image est deja la question, pas la carte du niveau
    bg = f"{S.OUT}/short_fond.jpg"
    fond(bg)
    dur = b - a
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", bg, "-ss", f"{a:.2f}", "-t", f"{dur:.2f}", "-i", src,
                    "-filter_complex", f"[1:v]scale=1080:608[v];[0:v][v]overlay=0:{VY}:shortest=1,format=yuv420p[o];"
                    f"[1:a]afade=t=in:d=0.3,afade=t=out:st={dur - 0.6:.2f}:d=0.6[a]",
                    "-map", "[o]", "-map", "[a]", "-t", f"{dur:.2f}", "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "1", out + ".p1.mp4"], check=True)
    fin = S.duree(VOIX_FIN) + 0.9
    outro(bg, out + ".p2.mp4", fin)
    with open(out + ".txt", "w") as fh:
        fh.write(f"file '{out}.p1.mp4'\nfile '{out}.p2.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "20", "-c:a", "aac", "-b:a", "160k", out], check=True)
    print("ok", out, round(dur + fin, 1))


if __name__ == "__main__":
    main()
