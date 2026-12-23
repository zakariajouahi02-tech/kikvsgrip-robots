"""Miniatures 1280x720 des videos longues Kik vs Grip, dans le style des grosses chaines de quiz
(Quiz Blitz, Quiz Kingdom, Kiddopedia, Smile and Learn) : bandeau rouge en haut avec un titre blanc et jaune,
fond bleu clair a rayons, gros visuels dans des cartes blanches, cercle rouge sur la reponse, mascotte dans un coin."""
import io
import math
import sys

import cairosvg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, "/home/claude/proto/en")
sys.path.insert(0, "/home/claude/kikvsgrip")
import faces as FC  # noqa: E402

W, H, SS = 1280, 720, 2
FI = "/home/claude/proto/long/ext/package/flags/4x3/"
ST = "/home/claude/proto/long/ext/us-state-flags-svg/flags/"
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Italic[wght].ttf"
RED, YEL, WHITE, INK = (226, 30, 45), (255, 222, 23), (255, 255, 255), (20, 20, 30)


def font(size, style=b"Black Italic"):
    f = ImageFont.truetype(MONT, size * SS)
    try:
        f.set_variation_by_name(style)
    except Exception:
        f.set_variation_by_name("ExtraBold Italic")
    return f


def svg(path, w):
    return Image.open(io.BytesIO(cairosvg.svg2png(url=path, output_width=w))).convert("RGBA")


def background():
    im = Image.new("RGB", (W * SS, H * SS), (88, 196, 242))
    d = ImageDraw.Draw(im)
    cx, cy, r = W * SS / 2, H * SS * 0.62, W * SS * 1.2
    for i in range(24):
        if i % 2:
            a0, a1 = math.radians(i * 15), math.radians(i * 15 + 15)
            d.polygon([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)),
                       (cx + r * math.cos(a1), cy + r * math.sin(a1))], fill=(112, 211, 248))
    return im.convert("RGBA")


def banner(im, parts):
    """Bandeau rouge et titre : parts = [(texte, couleur), ...]"""
    d = ImageDraw.Draw(im)
    bh = 150 * SS
    d.rectangle((0, 0, W * SS, bh), fill=RED + (255,))
    f = font(96)
    total = sum(d.textlength(t, font=f) for t, _ in parts)
    while total > (W - 60) * SS:
        f = font(int(f.size / SS * 0.95))
        total = sum(d.textlength(t, font=f) for t, _ in parts)
    x = (W * SS - total) / 2
    for t, col in parts:
        d.text((x, bh / 2 + 6 * SS), t, font=f, fill=col, anchor="lm", stroke_width=5 * SS, stroke_fill=INK)
        x += d.textlength(t, font=f)


def card(im, img, box, pad=14, radius=26):
    """Carte blanche arrondie avec ombre, image centree dedans."""
    x0, y0, x1, y1 = [v * SS for v in box]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 8 * SS, y0 + 10 * SS, x1 + 8 * SS, y1 + 10 * SS), radius * SS,
                                         fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8 * SS)))
    ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), radius * SS, fill=WHITE + (255,))
    iw, ih = int(x1 - x0 - 2 * pad * SS), int(y1 - y0 - 2 * pad * SS)
    fl = img.resize((iw, ih), Image.LANCZOS)
    m = Image.new("L", fl.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, iw, ih), 10 * SS, fill=255)
    im.paste(fl, (int(x0 + pad * SS), int(y0 + pad * SS)), m)


def ellipse(im, box, width=14, rot=-8):
    x0, y0, x1, y1 = [v * SS for v in box]
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((x0, y0, x1, y1), outline=RED + (255,), width=width * SS)
    lay = lay.rotate(rot, center=((x0 + x1) / 2, (y0 + y1) / 2), resample=Image.BICUBIC)
    im.alpha_composite(lay)


def arrow(im, p0, p1, width=30):
    """Grosse fleche rouge a contour noir."""
    (xa, ya), (xb, yb) = [(x * SS, y * SS) for x, y in (p0, p1)]
    ang = math.atan2(yb - ya, xb - xa)
    L = math.hypot(xb - xa, yb - ya)
    hw, hl = width * SS, width * 2.2 * SS

    def pts(scale):
        w, h = hw * scale, hl * scale
        base = [(0, -w / 2), (L - h, -w / 2), (L - h, -w * 1.25), (L, 0), (L - h, w * 1.25), (L - h, w / 2), (0, w / 2)]
        return [(xa + x * math.cos(ang) - y * math.sin(ang), ya + x * math.sin(ang) + y * math.cos(ang)) for x, y in base]
    d = ImageDraw.Draw(im)
    d.polygon(pts(1.0), fill=RED + (255,), outline=INK + (255,), width=5 * SS)


def pill(im, text, center, size=46, bg=YEL, fg=INK):
    d = ImageDraw.Draw(im)
    f = font(size)
    tw = d.textlength(text, font=f)
    cx, cy = center[0] * SS, center[1] * SS
    h = size * 1.5 * SS
    d.rounded_rectangle((cx - tw / 2 - 30 * SS, cy - h / 2, cx + tw / 2 + 30 * SS, cy + h / 2), h / 2, fill=bg + (255,),
                        outline=INK + (255,), width=5 * SS)
    d.text((cx, cy + 2 * SS), text, font=f, fill=fg, anchor="mm")


def mascot(im, sprite, center, size):
    s = sprite.resize((size * SS, int(size * SS * sprite.height / sprite.width)), Image.LANCZOS)
    im.alpha_composite(s, (int(center[0] * SS - s.width / 2), int(center[1] * SS - s.height / 2)))


def odd_one_out(out):
    im = background()
    banner(im, [("FIND THE ", WHITE), ("ODD ONE OUT", YEL)])
    flags = ["fr", "it", "es", "br"]
    cw, ch, gx, gy, x0, y0 = 300, 225, 26, 22, 70, 182
    for i, c in enumerate(flags):
        bx = x0 + (i % 2) * (cw + gx)
        by = y0 + (i // 2) * (ch + gy)
        card(im, svg(FI + c + ".svg", 1200), (bx, by, bx + cw, by + ch))
    # la reponse : le Bresil (pas en Europe), entouree comme chez Smile and Learn
    bx, by = x0 + cw + gx, y0 + ch + gy
    ellipse(im, (bx - 30, by - 26, bx + cw + 30, by + ch + 26))
    arrow(im, (bx + cw + 230, by + ch + 40), (bx + cw + 40, by + ch / 2 + 10))
    mascot(im, FC.kik_face("amazed"), (1065, 330), 330)
    pill(im, "30 ROUNDS", (1065, 580), 50)
    im.convert("RGB").resize((W, H), Image.LANCZOS).save(out, quality=92)


def hidden_flags(out):
    im = background()
    banner(im, [("FIND THE ", WHITE), ("HIDDEN FLAGS", YEL)])
    tx = svg(ST + "Flag_of_Texas.svg", 1500)
    bx, by, bw, bh = 60, 190, 600, 400
    card(im, tx, (bx, by, bx + bw, by + bh), pad=16)
    # cote droit du drapeau du Texas : blanc sur rouge, le premier drapeau cache
    ellipse(im, (bx + bw * 0.36, by - 18, bx + bw + 28, by + bh + 18), rot=-5)
    arrow(im, (bx + bw + 20, by + bh / 2 - 90), (bx + bw + 150, by + bh / 2 - 90), width=34)
    # carte mystere avec un gros point d'interrogation
    qx, qy, qw, qh = 820, 200, 260, 190
    d = ImageDraw.Draw(im)
    card(im, Image.new("RGBA", (10, 10), WHITE + (255,)), (qx, qy, qx + qw, qy + qh), pad=10)
    d.text(((qx + qw / 2) * SS, (qy + qh / 2 + 6) * SS), "?", font=font(150), fill=YEL, anchor="mm",
           stroke_width=7 * SS, stroke_fill=INK)
    pill(im, "25 US STATES", (950, 455), 44)
    mascot(im, FC.kik_face("amazed"), (1120, 600), 220)
    im.convert("RGB").resize((W, H), Image.LANCZOS).save(out, quality=92)


if __name__ == "__main__":
    odd_one_out("thumb/thumb_odd_one_out.jpg")
    hidden_flags("thumb/thumb_25_states.jpg")
    a = Image.open("thumb/thumb_odd_one_out.jpg")
    b = Image.open("thumb/thumb_25_states.jpg")
    s = Image.new("RGB", (1280, 1450), (255, 255, 255))
    s.paste(a, (0, 0))
    s.paste(b, (0, 730))
    s.resize((960, 1088)).save("thumb/both.jpg", quality=88)
    print("ok")
