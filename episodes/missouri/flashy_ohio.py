#!/usr/bin/env python3
"""Badge PART qui flashe + bouton « + FOLLOW » qui se fait taper, sur une video deja faite.

Partie 1 (mode part1) :
  - pendant l'accroche, donc des l'image 0 (la couverture) : soleil qui tourne derriere un gros rond
    « PART 1/2 » qui pulse et change de couleur, et un bouton jaune « + FOLLOW FOR PART 2 » qui se fait
    taper deux fois (il s'enfonce, une onde part du doigt) ;
  - ensuite : petit badge au coin du drapeau, et au milieu de la video un rappel « + FOLLOW » de 1,6 s ;
  - a la fin : carton « PART 2 IS NEXT! » avec le soleil et le bouton qui se fait taper.
Partie 2 (mode part2) : petit badge, rappel au milieu, carton « FOLLOW FOR THE NEXT COUNTRY! » a la fin.
Usage : python3 flashy.py entree.mp4 sortie.mp4 part1|part2 HOOK_END"""
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/proto/ca")
sys.path.insert(0, "/home/claude/proto/cut")
import scene as S  # noqa: E402

kg = S.kg
W, H, FPS = 1080, 1920, 30
INK = (12, 14, 28, 255)
YEL = (255, 214, 40, 255)
REDS = [(232, 30, 52, 255), (255, 40, 130, 255)]


def txt(s, size, col=(255, 255, 255, 255)):
    return S.cached(("ft", s, size, col), lambda: kg.text_sprite(s, size, col, stroke=0, shadow=False))


def sunburst(r, n=16):
    im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(n):
        a0 = math.radians(i * 360 / n)
        a1 = a0 + math.radians(360 / n / 2)
        col = (255, 200, 30, 255) if i % 2 == 0 else (255, 140, 20, 255)
        d.polygon([(r, r), (r + r * math.cos(a0), r + r * math.sin(a0)), (r + r * math.cos(a1), r + r * math.sin(a1))],
                  fill=col)
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * r, 2 * r), fill=255)
    out = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return out


SUN = sunburst(200)
SUN_END = sunburst(330)


def round_badge(top, big, k_flash):
    r = 118
    im = Image.new("RGBA", (2 * r + 20, 2 * r + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((12, 16, 2 * r + 12, 2 * r + 16), fill=(0, 0, 0, 90))
    d.ellipse((4, 4, 2 * r + 4, 2 * r + 4), fill=REDS[k_flash], outline=YEL if k_flash == 0 else (255, 255, 255, 255),
              width=12)
    a, b = txt(top, 46), txt(big, 92)
    im.paste(a, (int(r + 4 - a.width / 2), int(r + 4 - 74)), a)
    im.paste(b, (int(r + 4 - b.width / 2), int(r + 4 - 30)), b)
    return im


def follow_btn(label, size=46):
    t = txt(label, size, INK)
    pw, ph = int(size * 0.6), int(size * 0.32)
    w, h = t.width + 2 * pw, t.height + 2 * ph
    im = Image.new("RGBA", (w + 16, h + 18), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 14, w + 8, h + 14), h // 2, fill=(0, 0, 0, 110))
    d.rounded_rectangle((4, 4, w + 4, h + 4), h // 2, fill=YEL, outline=INK, width=7)
    im.paste(t, (4 + pw, 4 + ph + size // 20), t)
    return im


def small_badge(label):
    t = txt(label, 40)
    pw, ph = 22, 11
    w, h = t.width + 2 * pw, t.height + 2 * ph
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w + 4, h + 4), h // 2, fill=REDS[0], outline=INK, width=5)
    im.paste(t, (4 + pw, 4 + ph + 2), t)
    return im.rotate(4, resample=Image.BICUBIC, expand=True)


def end_card(l1, l2):
    a, b = txt(l1, 76, YEL), txt(l2, 58)
    w = max(a.width, b.width) + 100
    h = a.height + b.height + 76
    im = Image.new("RGBA", (w + 14, h + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 14, w + 10, h + 14), 40, fill=(0, 0, 0, 100))
    d.rounded_rectangle((2, 2, w + 2, h + 2), 40, fill=(24, 32, 74, 255), outline=YEL, width=9)
    im.paste(a, (2 + (w - a.width) // 2, 28), a)
    im.paste(b, (2 + (w - b.width) // 2, 28 + a.height + 12), b)
    return im


def blend(frame, sprite, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        sprite = sprite.resize((max(1, int(sprite.width * scale)), max(1, int(sprite.height * scale))), Image.BILINEAR)
    x0, y0 = int(cx - sprite.width / 2), int(cy - sprite.height / 2)
    x1, y1 = x0 + sprite.width, y0 + sprite.height
    sx0, sy0 = max(0, -x0), max(0, -y0)
    x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1c <= x0c or y1c <= y0c:
        return
    sp = np.asarray(sprite, dtype=np.float32)[sy0:sy0 + (y1c - y0c), sx0:sx0 + (x1c - x0c)]
    a = sp[..., 3:4] / 255.0 * alpha
    reg = frame[y0c:y1c, x0c:x1c].astype(np.float32)
    frame[y0c:y1c, x0c:x1c] = (reg * (1 - a) + sp[..., :3] * a).astype(np.uint8)


def ripple(frame, cx, cy, k):
    """Onde blanche qui part du doigt (k de 0 a 1)."""
    if not 0 <= k <= 1:
        return
    r = int(20 + 130 * k)
    im = Image.new("RGBA", (2 * r + 20, 2 * r + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((10, 10, 2 * r + 10, 2 * r + 10), outline=(255, 255, 255, int(255 * (1 - k))),
                                width=10)
    blend(frame, im, cx, cy)


def finger(frame, cx, cy, press):
    """Doigt simple (rond + ongle) qui descend sur le bouton."""
    im = Image.new("RGBA", (90, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 10, 70, 140), 25, fill=(255, 214, 170, 255), outline=INK, width=6)
    d.rounded_rectangle((30, 18, 60, 48), 10, fill=(255, 240, 230, 255), outline=(120, 90, 70, 255), width=3)
    blend(frame, im, cx + 40, cy + 70 - 26 * press)


def tap_state(t, taps):
    """Renvoie (enfoncement 0-1, avancee de l'onde ou None) selon les instants de tape."""
    press, wave = 0.0, None
    for t0 in taps:
        if t0 - 0.25 <= t < t0:
            press = max(press, (t - (t0 - 0.25)) / 0.25 * 0.4)
        elif t0 <= t < t0 + 0.15:
            press = 1.0
        elif t0 + 0.15 <= t < t0 + 0.35:
            press = max(press, 1 - (t - t0 - 0.15) / 0.2)
        if t0 <= t < t0 + 0.55:
            wave = (t - t0) / 0.55
    return press, wave


def main():
    src, out, mode, hook_end = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
    bx, by = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (862, 640)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                         "csv=p=0", src]).decode())
    nf = int(round(dur * FPS))
    e0, e1 = dur - 2.3, dur - 0.47
    mid = dur * 0.45
    part1 = mode == "part1"
    solo = mode == "solo"
    label = "PART 1/2" if part1 else "PART 2/2"
    sb = small_badge(label)
    btn_intro = follow_btn("+ FOLLOW FOR PART 2", 50)
    btn_mid = follow_btn("+ FOLLOW", 40)
    btn_end = follow_btn("+ FOLLOW", 64)
    btn_solo = follow_btn("+ FOLLOW FOR MORE FLAGS", 50)
    card = end_card("PART 2 IS NEXT!", "DON'T MISS IT")
    import os as _os
    END_Y = float(_os.environ.get("END_Y", "1020"))
    btn_end2 = follow_btn(_os.environ.get("END_LABEL") or ("+ FOLLOW FOR MORE FLAGS" if solo else "+ FOLLOW FOR THE NEXT STATE"), 44)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", "30", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", "30", "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest",
                            out + ".tmp.mp4"], stdin=subprocess.PIPE)
    fsz = W * H * 3
    f = 0
    while True:
        raw = dec.stdout.read(fsz)
        if len(raw) < fsz:
            break
        t = f / FPS
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        if part1 and t < hook_end:
            fade = 1.0 if t < hook_end - 0.2 else max(0.0, (hook_end - t) / 0.2)
            pulse = 1 + 0.07 * math.sin(2 * math.pi * 2.2 * t)
            sun = SUN.rotate(-t * 70, resample=Image.BILINEAR)
            blend(fr, sun, bx, by, 0.95 * pulse, fade)
            blend(fr, round_badge("PART", "1/2", int(t * 5) % 2), bx, by, pulse * 0.9, fade)
            press, wave = tap_state(t, (1.0, 2.4))
            blend(fr, btn_intro, 330, 700, 1 - 0.08 * press, fade)
            if wave is not None:
                ripple(fr, 175, 725, wave)
            if 0.6 <= t < hook_end - 0.2:
                finger(fr, 175, 725, press)
        elif solo and t < hook_end:
            fade = 1.0 if t < hook_end - 0.2 else max(0.0, (hook_end - t) / 0.2)
            press, wave = tap_state(t, (1.0, 2.4))
            pulse = 1 + 0.05 * math.sin(2 * math.pi * 2.2 * t)
            blend(fr, btn_solo, bx, by, pulse * (1 - 0.08 * press), fade)
            if wave is not None:
                ripple(fr, bx - 150, by + 25, wave)
            if 0.6 <= t < hook_end - 0.2:
                finger(fr, bx - 150, by + 25, press)
        elif not part1 and not solo and t < hook_end:
            fade = 1.0 if t < hook_end - 0.2 else max(0.0, (hook_end - t) / 0.2)
            blend(fr, round_badge("PART", "2/2", 0), bx, by, 0.8, fade)
        elif hook_end <= t < e0:
            if not solo:
                blend(fr, sb, 955, 205)
            if mid <= t < mid + 1.6:
                k = min(1.0, (t - mid) / 0.25, (mid + 1.6 - t) / 0.25)
                press, wave = tap_state(t, (mid + 0.7,))
                blend(fr, btn_mid, 905, 290, (0.6 + 0.4 * k) * (1 - 0.08 * press), k)
                if wave is not None:
                    ripple(fr, 960, 292, wave)
        if e0 <= t < e1 and not part1:
            k = min(1.0, (t - e0) / 0.25)
            ko = 1.0 if t < e1 - 0.15 else max(0.0, (e1 - t) / 0.15)
            sun = SUN_END.rotate(-t * 70, resample=Image.BILINEAR)
            blend(fr, sun, 540, END_Y, 0.32 * (0.5 + 0.5 * kg.ease_out_back(k)), 0.9 * ko)
            press, wave = tap_state(t, (e0 + 0.7, e0 + 1.4))
            pulse = 1 + 0.05 * math.sin(2 * math.pi * 2.5 * t)
            blend(fr, btn_end2, 540, END_Y, (0.5 + 0.5 * kg.ease_out_back(k)) * pulse * (1 - 0.08 * press), ko)
            if wave is not None:
                ripple(fr, 300, END_Y + 10, wave)
            if t >= e0 + 0.35:
                finger(fr, 300, END_Y + 10, press)
        elif e0 <= t < e1:
            k = min(1.0, (t - e0) / 0.25)
            ko = 1.0 if t < e1 - 0.15 else max(0.0, (e1 - t) / 0.15)
            sun = SUN_END.rotate(-t * 70, resample=Image.BILINEAR)
            blend(fr, sun, 540, 420, 0.5 + 0.5 * kg.ease_out_back(k), 0.9 * ko)
            blend(fr, card, 540, 360, 0.5 + 0.5 * kg.ease_out_back(k), ko)
            press, wave = tap_state(t, (e0 + 0.7, e0 + 1.4))
            pulse = 1 + 0.05 * math.sin(2 * math.pi * 2.5 * t)
            blend(fr, btn_end, 540, 540, (0.5 + 0.5 * kg.ease_out_back(k)) * pulse * (1 - 0.08 * press), ko)
            if wave is not None:
                ripple(fr, 640, 545, wave)
            if t >= e0 + 0.35:
                finger(fr, 640, 545, press)
        enc.stdin.write(fr.tobytes())
        f += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    import os
    os.replace(out + ".tmp.mp4", out)
    print("OK", out, f, "images", round(dur, 2))


if __name__ == "__main__":
    main()
