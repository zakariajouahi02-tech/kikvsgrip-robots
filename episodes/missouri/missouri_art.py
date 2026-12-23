"""Dessins pour la video Missouri : le drapeau (rouge, blanc, bleu + armoiries dans l'anneau de 24 etoiles)
qui se transforme (on enleve le cercle, on le tourne, on coupe le bleu), et les petits drapeaux trouves."""
import math
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/kikvsgrip")
import kikgrip as kg  # noqa: E402

RED, WHITE, BLUE = (191, 10, 48), (255, 255, 255), (0, 40, 104)
INK = (10, 12, 26)
GOLD, BROWN = (240, 190, 50), (120, 72, 36)
SEAL_C, R_OUT, R_IN = (6.0, 3.5), 2.05, 1.6      # unites du drapeau 12 x 7


def _seal(d, P, sc, a):
    """L'anneau bleu, ses 24 etoiles et des armoiries simplifiees (bouclier, deux ours, casque, ruban)."""
    cx, cy = P(*SEAL_C)
    ro, ri = R_OUT * sc, R_IN * sc
    d.ellipse((cx - ro, cy - ro, cx + ro, cy + ro), fill=BLUE + (a,))
    d.ellipse((cx - ri, cy - ri, cx + ri, cy + ri), fill=WHITE + (a,))
    rm = (ro + ri) / 2
    for k in range(24):
        ang = math.radians(90 - k * 15)
        x, y = cx + rm * math.cos(ang), cy - rm * math.sin(ang)
        d.polygon(kg.star_pts(x, y, 0.15 * sc, rot=0, inner=0.4), fill=WHITE + (a,))
    # bouclier coupe en deux : a gauche bleu avec un croissant, a droite les bandes rouges et blanches
    sw, sh = 0.62 * sc, 0.8 * sc
    top = cy - 0.55 * sc
    d.rounded_rectangle((cx - sw, top, cx, top + sh), int(0.12 * sc), fill=BLUE + (a,))
    for i in range(5):
        col = RED if i % 2 == 0 else WHITE
        x0 = cx + i * sw / 5
        d.rectangle((x0, top, x0 + sw / 5, top + sh), fill=col + (a,))
    d.ellipse((cx - sw * 0.75, top + sh * 0.25, cx - sw * 0.25, top + sh * 0.75), fill=WHITE + (a,))
    d.ellipse((cx - sw * 0.62, top + sh * 0.22, cx - sw * 0.16, top + sh * 0.68), fill=BLUE + (a,))
    d.rounded_rectangle((cx - sw, top, cx + sw, top + sh), int(0.12 * sc), outline=INK + (a,), width=max(2, int(0.05 * sc)))
    # deux ours de chaque cote
    for s in (-1, 1):
        bx = cx + s * 0.98 * sc
        d.ellipse((bx - 0.24 * sc, cy - 0.42 * sc, bx + 0.24 * sc, cy + 0.5 * sc), fill=BROWN + (a,))
        d.ellipse((bx - 0.2 * sc, cy - 0.78 * sc, bx + 0.2 * sc, cy - 0.38 * sc), fill=BROWN + (a,))
        for e in (-1, 1):
            ex = bx + e * 0.12 * sc
            d.ellipse((ex - 0.07 * sc, cy - 0.84 * sc, ex + 0.07 * sc, cy - 0.7 * sc), fill=BROWN + (a,))
    # casque dore au-dessus et ruban dore en bas
    d.ellipse((cx - 0.3 * sc, cy - 1.32 * sc, cx + 0.3 * sc, cy - 0.72 * sc), fill=GOLD + (a,))
    d.rounded_rectangle((cx - 1.1 * sc, cy + 0.55 * sc, cx + 1.1 * sc, cy + 0.85 * sc), int(0.1 * sc), fill=GOLD + (a,))


def missouri(w, h, remove=0.0, rot=0.0, cut=0.0, ss=2):
    """remove : le cercle disparait (Pays-Bas) ; rot : le drapeau tourne d'un quart de tour vers la droite (France) ;
    cut : la bande bleue tombe (Monaco). Le dessin tient toujours dans une boite w x h."""
    fw, fh = 1200, 700
    U = fw / 12.0
    lay = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle((0, 0, fw, fh / 3), fill=RED + (255,))
    d.rectangle((0, fh / 3, fw, 2 * fh / 3), fill=WHITE + (255,))
    a_b = int(255 * (1 - cut))
    if a_b > 3:
        dy = 1.6 * U * cut * cut
        d.rectangle((0, 2 * fh / 3 + dy, fw, fh + dy), fill=BLUE + (a_b,))
    a_s = int(255 * (1 - remove))
    if a_s > 3:
        ov = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        _seal(ImageDraw.Draw(ov), lambda x, y: (x * U, y * U), U, a_s)
        lay.alpha_composite(ov)
    bottom = 2 * fh / 3 if cut > 0.98 else fh
    d.rectangle((0, 0, fw - 1, bottom - 1), outline=INK + (255,), width=10)
    if cut > 0.98:
        lay = lay.crop((0, 0, fw, int(bottom)))
    if rot > 0.001:
        lay = lay.rotate(-90 * kg.ease_in_out(rot), resample=Image.BICUBIC, expand=True)
    k = min(w * ss / lay.width, h * ss / lay.height)
    lay = lay.resize((max(1, int(lay.width * k)), max(1, int(lay.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    out.alpha_composite(lay, ((w * ss - lay.width) // 2, (h * ss - lay.height) // 2))
    return out.resize((w, h), Image.LANCZOS)


def netherlands(w, h):
    im = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h // 3), fill=(174, 28, 40))
    d.rectangle((0, 2 * h // 3, w, h), fill=(33, 70, 139))
    return im


def france(w, h):
    im = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w // 3, h), fill=(0, 35, 149))
    d.rectangle((2 * w // 3, 0, w, h), fill=(237, 41, 57))
    return im


def monaco(w, h):
    im = Image.new("RGB", (w, h), WHITE)
    ImageDraw.Draw(im).rectangle((0, 0, w, h // 2), fill=(206, 17, 38))
    return im


def england(w, h):
    im = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(im)
    t = max(2, h // 5)
    d.rectangle((0, h // 2 - t // 2, w, h // 2 + t // 2), fill=(206, 17, 38))
    d.rectangle((w // 2 - t // 2, 0, w // 2 + t // 2, h), fill=(206, 17, 38))
    return im


def mystery(w, h):
    im = Image.new("RGB", (w, h), (40, 46, 90))
    q = kg.text_sprite("?", int(h * 0.8), kg.YELLOW, stroke=int(h * 0.05), shadow=False)
    im.paste(q, (int(w / 2 - q.width / 2), int(h / 2 - q.height / 2 + h * 0.04)), q)
    return im


if __name__ == "__main__":
    for name, kw in (("mo", {}), ("mo_nl", {"remove": 1}), ("mo_rot", {"remove": 1, "rot": 1}),
                     ("mo_half", {"remove": 1, "rot": 0.5}), ("mo_mc", {"remove": 1, "cut": 1})):
        missouri(780, 455, **kw).save(f"/tmp/{name}.png")
    print("ok")
