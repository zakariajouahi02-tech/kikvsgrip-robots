"""Dessins pour la video Argentine : le drapeau qui se transforme (Guatemala, Honduras, Uruguay)
et les petits drapeaux trouves. Soleils et embleme decoupes des SVG flag-icons (MIT) dans ar/."""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/kikvsgrip")
import kikgrip as kg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SKY, WHITE, INK = (116, 172, 223), (255, 255, 255), (10, 12, 26)
GTB = (73, 151, 208)      # Guatemala
HNB = (0, 188, 228)       # Honduras (turquoise depuis 2022)
UYB = (0, 56, 168)        # Uruguay
SUN_AR = Image.open(os.path.join(HERE, "ar", "sun_ar.png")).convert("RGBA")
SUN_UY = Image.open(os.path.join(HERE, "ar", "sun_uy.png")).convert("RGBA")
EMB_GT = Image.open(os.path.join(HERE, "ar", "emblem_gt.png")).convert("RGBA")
SUN_D = 0.84 / 3          # diametre du soleil / hauteur du drapeau (Argentine)
UY_D = 0.763              # diametre du soleil / cote du canton (Uruguay)
# etoiles du Honduras : (dx en largeur, dy en hauteur), rayon en hauteur
HN_STARS = [(0, 0), (-0.208, -0.089), (0.208, -0.089), (-0.208, 0.078), (0.208, 0.078)]
HN_R = 0.0556


def mix(a, b, k):
    return tuple(int(round(x + (y - x) * k)) for x, y in zip(a, b))


def ease(x):
    return kg.ease_in_out(min(1.0, max(0.0, x)))


def paste(lay, spr, cx, cy, d, rot=0.0, alpha=1.0):
    """Colle un sprite carre-ish centre en (cx, cy), largeur d (pixels), tourne de rot degres."""
    if d < 2 or alpha <= 0.01:
        return
    h = d * spr.height / spr.width
    s = spr.resize((max(1, int(d)), max(1, int(h))), Image.LANCZOS)
    if rot:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    lay.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def stars(d, w, h, ox, oy, k, col):
    for i, (dx, dy) in enumerate(HN_STARS):
        si = kg.ease_out_back(min(1.0, max(0.0, (k - i * 0.15) / 0.4)))
        if si > 0.01:
            d.polygon(kg.star_pts(ox + w / 2 + dx * w, oy + h / 2 + dy * h, HN_R * h * si, rot=0, inner=0.4),
                      fill=col + (255,))


def flat(W2, H2, hide=0.0, nstar=0.0, teal=0.0, move=0.0, canton=0.0, stripes=0.0, ublue=0.0, outline=True, ss=2):
    """Drapeau a plat (W2 x H2 deja agrandi). Argentine -> Honduras (hide, nstar, teal) ou -> Uruguay
    (move : soleil vers le coin ; canton : carre blanc ; stripes : 9 bandes qui balaient ; ublue : bleu Uruguay)."""
    lay = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    band = mix(SKY, HNB, teal)
    d.rectangle((0, 0, W2, H2), fill=band + (255,))
    d.rectangle((0, round(H2 / 3), W2, round(2 * H2 / 3)), fill=WHITE + (255,))
    if stripes > 0:
        xw = W2 * stripes
        ub = mix(SKY, UYB, ublue)
        d.rectangle((0, 0, xw, H2), fill=WHITE + (255,))
        for i in range(9):
            if i % 2 == 1:
                d.rectangle((0, round(i * H2 / 9), xw, round((i + 1) * H2 / 9)), fill=ub + (255,))
        if stripes < 1:
            d.rectangle((xw - 5 * ss, 0, xw + 5 * ss, H2), fill=(255, 214, 40, 255))
    cs = H2 * 5 / 9
    if canton > 0:
        ov = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rectangle((0, 0, cs, cs), fill=WHITE + (int(255 * canton),))
        lay.alpha_composite(ov)
    stars(d, W2, H2, 0, 0, nstar, band)
    # soleil : centre -> coin (Uruguay), cache (Honduras)
    e = ease(move)
    cx = W2 / 2 + (cs / 2 - W2 / 2) * e
    cy = H2 / 2 + (cs / 2 - H2 / 2) * e
    dia = SUN_D * H2 + (UY_D * cs - SUN_D * H2) * e
    k = 1 - ease(hide)
    paste(lay, SUN_AR, cx, cy, dia * k, rot=hide * 120, alpha=(1 - ublue) * (1 if k > 0.02 else 0))
    if ublue > 0:
        paste(lay, SUN_UY, cx, cy, dia, alpha=ublue)
    if outline:
        ImageDraw.Draw(lay).rectangle((0, 0, W2 - 1, H2 - 1), outline=INK + (255,), width=int(6 * ss))
    return lay


def vertical(W2, H2, wv, sun_scale, swap, ss=2, outline=True):
    """Bandes verticales (largeur wv au centre d'un canevas W2 x H2), soleil tourne, puis embleme du Guatemala."""
    lay = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0 = (W2 - wv) / 2
    band = mix(SKY, GTB, swap)
    d.rectangle((x0, 0, x0 + wv, H2), fill=band + (255,))
    d.rectangle((x0 + wv / 3, 0, x0 + 2 * wv / 3, H2), fill=WHITE + (255,))
    paste(lay, SUN_AR, W2 / 2, H2 / 2, SUN_D * H2 * sun_scale, rot=90, alpha=1 - swap)
    if swap > 0:
        paste(lay, EMB_GT, W2 / 2, H2 / 2, 0.8 * wv / 3 * (0.6 + 0.4 * swap), alpha=swap)
    if outline:
        d.rectangle((x0, 0, x0 + wv - 1, H2 - 1), outline=INK + (255,), width=int(6 * ss))
    return lay


def argentina(w, h, vert=0.0, swap=0.0, hide=0.0, nstar=0.0, teal=0.0, move=0.0, canton=0.0, stripes=0.0,
              ublue=0.0, ss=2):
    W2, H2 = w * ss, h * ss
    if vert <= 0:
        lay = flat(W2, H2, hide, nstar, teal, move, canton, stripes, ublue, ss=ss)
    elif vert < 0.6:
        a = ease(vert / 0.6) * 90
        base = flat(W2, H2, ss=ss)
        r = base.rotate(a, resample=Image.BICUBIC, expand=True)
        s = min(W2 / r.width, H2 / r.height)
        r = r.resize((max(1, int(r.width * s)), max(1, int(r.height * s))), Image.LANCZOS)
        lay = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        lay.alpha_composite(r, ((W2 - r.width) // 2, (H2 - r.height) // 2))
    else:
        k = ease((vert - 0.6) / 0.4)
        wv0 = H2 * H2 / W2
        lay = vertical(W2, H2, wv0 + k * (W2 - wv0), H2 / W2 + k * (1 - H2 / W2), swap, ss)
    return lay.resize((w, h), Image.LANCZOS)


def guatemala(w, h, ss=2):
    W2, H2 = w * ss, h * ss
    return vertical(W2, H2, W2, 1.0, 1.0, ss, outline=False).convert("RGB").resize((w, h), Image.LANCZOS)


def honduras(w, h, ss=2):
    W2, H2 = w * ss, h * ss
    im = Image.new("RGB", (W2, H2), HNB)
    d = ImageDraw.Draw(im)
    d.rectangle((0, round(H2 / 3), W2, round(2 * H2 / 3)), fill=WHITE)
    stars(d, W2, H2, 0, 0, 2.0, HNB)
    return im.resize((w, h), Image.LANCZOS)


def uruguay(w, h, ss=2):
    W2, H2 = w * ss, h * ss
    return flat(W2, H2, move=1, canton=1, stripes=1, ublue=1, outline=False, ss=ss).convert("RGB").resize(
        (w, h), Image.LANCZOS)


def spain(w, h):
    return Image.open(os.path.join(HERE, "ar", "full_es.png")).convert("RGB").resize((w, h), Image.LANCZOS)


def mystery(w, h):
    im = Image.new("RGB", (w, h), (40, 46, 90))
    q = kg.text_sprite("?", int(h * 0.8), kg.YELLOW, stroke=int(h * 0.05), shadow=False)
    im.paste(q, (int(w / 2 - q.width / 2), int(h / 2 - q.height / 2 + h * 0.04)), q)
    return im


if __name__ == "__main__":
    tests = [dict(), dict(vert=0.3), dict(vert=0.6), dict(vert=1.0), dict(vert=1.0, swap=1.0),
             dict(hide=1, nstar=1, teal=1), dict(move=1, canton=1), dict(move=1, canton=1, stripes=0.5),
             dict(move=1, canton=1, stripes=1, ublue=1)]
    sheet = Image.new("RGB", (3 * 400, 4 * 260), (90, 160, 220))
    for i, kw in enumerate(tests):
        sheet.paste(argentina(390, 240, **kw), ((i % 3) * 400 + 5, (i // 3) * 260 + 10),
                    argentina(390, 240, **kw))
    for j, fn in enumerate((guatemala, honduras, uruguay)):
        sheet.paste(fn(190, 127), (j * 400 + 100, 3 * 260 + 60))
    sheet.save(os.path.join(HERE, "ar", "sheet.jpg"))
    print("ok")
