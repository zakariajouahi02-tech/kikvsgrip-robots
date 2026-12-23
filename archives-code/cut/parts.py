#!/usr/bin/env python3
"""Ajoute « PART 1/2 » ou « PART 2/2 » sur une video deja faite, et un carton d'abonnement a la fin.
- Gros badge pendant l'accroche (donc sur l'image 0, qui sert de couverture), entre le drapeau et l'accroche.
- Petit badge colle au coin du drapeau ensuite.
- Carton « PART 2 IS NEXT! / FOLLOW KIK & GRIP! » dans les 1,6 dernieres secondes, avant le retour au debut.
Usage : python3 parts.py entree.mp4 sortie.mp4 "PART 1/2" HOOK_END BIG_Y "LIGNE 1" "LIGNE 2" END_Y"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/proto/ca")
import scene as S  # noqa: E402

kg = S.kg
RED, NAVY, INK, YEL = (226, 36, 48, 255), (24, 32, 74, 255), (12, 14, 28, 255), (255, 206, 46, 255)


def badge(label, size):
    tx = kg.text_sprite(label, size, kg.WHITE, stroke=0, shadow=False)
    pw, ph = int(size * 0.55), int(size * 0.28)
    w, h = tx.width + 2 * pw, tx.height + 2 * ph
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 14, w + 8, h + 14), h // 2, fill=(0, 0, 0, 90))
    d.rounded_rectangle((4, 4, w + 4, h + 4), h // 2, fill=RED, outline=INK, width=max(4, size // 14))
    im.paste(tx, (4 + pw, 4 + ph + size // 20), tx)
    return im.rotate(4, resample=Image.BICUBIC, expand=True)


def end_card(l1, l2):
    a = kg.text_sprite(l1, 74, YEL, stroke=0, shadow=False)
    b = kg.text_sprite(l2, 62, kg.WHITE, stroke=0, shadow=False)
    w = max(a.width, b.width) + 110
    h = a.height + b.height + 80
    im = Image.new("RGBA", (w + 14, h + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 14, w + 10, h + 14), 40, fill=(0, 0, 0, 90))
    d.rounded_rectangle((2, 2, w + 2, h + 2), 40, fill=NAVY, outline=YEL, width=8)
    im.paste(a, (2 + (w - a.width) // 2, 30), a)
    im.paste(b, (2 + (w - b.width) // 2, 30 + a.height + 14), b)
    return im


def canvas(sprite, cx, cy, path, max_w=None):
    if max_w and sprite.width > max_w:
        k = max_w / sprite.width
        sprite = sprite.resize((int(sprite.width * k), int(sprite.height * k)), Image.LANCZOS)
    c = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    c.paste(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)), sprite)
    c.save(path)


def main():
    src, out, label, hook_end, big_y, l1, l2, end_y = sys.argv[1:9]
    hook_end, big_y, end_y = float(hook_end), float(big_y), float(end_y)
    tag = os.path.splitext(os.path.basename(out))[0]
    canvas(badge(label, 82), 540, big_y, f"{tag}_big.png")
    canvas(badge(label, 40), 955, 205, f"{tag}_small.png")
    canvas(end_card(l1, l2), 540, end_y, f"{tag}_end.png", max_w=960)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                         "csv=p=0", src]).decode())
    e0, e1 = dur - 2.1, dur - 0.47
    fc = (f"[1:v]format=rgba,fade=t=out:st={hook_end - 0.2:.3f}:d=0.2:alpha=1[b];"
          f"[2:v]format=rgba,fade=t=in:st={hook_end:.3f}:d=0.2:alpha=1[s];"
          f"[3:v]format=rgba,fade=t=in:st={e0:.3f}:d=0.25:alpha=1,fade=t=out:st={e1 - 0.15:.3f}:d=0.15:alpha=1[e];"
          f"[0:v][b]overlay=0:0:enable='lt(t,{hook_end:.3f})'[v1];"
          f"[v1][s]overlay=0:0:enable='between(t,{hook_end:.3f},{e0:.3f})'[v2];"
          f"[v2][e]overlay=0:0:enable='between(t,{e0:.3f},{e1:.3f})'[v]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src]
    for p in ("big", "small", "end"):
        cmd += ["-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", f"{tag}_{p}.png"]
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf",
            "18", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy", "-t", f"{dur:.3f}", out + ".tmp.mp4"]
    subprocess.run(cmd, check=True)
    os.replace(out + ".tmp.mp4", out)
    print("OK", out, round(dur, 2))


if __name__ == "__main__":
    main()
