"""Dessins pour la video Ohio : le drapeau (burgee) qui se transforme, et les petits drapeaux trouves."""
import math
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/kikvsgrip")
import kikgrip as kg  # noqa: E402

RED, WHITE, BLUE = (187, 19, 62), (255, 255, 255), (0, 33, 71)
INK = (10, 12, 26)
O_C, O_R, D_R = (2.3, 4.0), 1.3, 0.8          # le « O » : centre, cercle blanc, disque rouge (unites du drapeau 13 x 8)
NOTCH = 9.75                                  # pointe de la queue d'aronde


def star_list():
    """13 etoiles autour du O, puis 4 vers la pointe du triangle : (x, y, rayon)."""
    out = []
    for k in range(13):
        a = math.radians(180 - k * 360 / 13)
        out.append((O_C[0] + 1.9 * math.cos(a), O_C[1] - 1.9 * math.sin(a), 0.24))
    for x, r in ((4.85, 0.2), (5.3, 0.17), (5.7, 0.14), (6.05, 0.11)):
        out.append((x, 4.0, r))
    return out


STARS = star_list()
KEEP = 0  # l'etoile de gauche, celle qui devient l'etoile de Porto Rico
PR_STAR = (2.17, 4.0, 1.25)


def ohio(w, h, remove=0.0, cut=0.0, move=0.0, zoom=1.0, frame=False, ss=2):
    """remove : O et etoiles qui disparaissent (0 a 1) ; cut : la queue coupee qui tombe ;
    move : l'etoile gardee qui glisse et grossit (Porto Rico) ; zoom : 1 = drapeau entier, plus = on entre dans le O."""
    W2, H2 = w * ss, h * ss
    U = W2 / 13.0
    # centre du zoom : du centre du drapeau vers le O
    k = 0.0 if zoom <= 1 else min(1.0, (zoom - 1) / 0.6)
    ox, oy = 6.5 + (O_C[0] - 6.5) * k, 4.0
    sc = U * zoom

    def P(x, y, dx=0.0, dy=0.0):
        return (W2 / 2 + (x + dx - ox) * sc, H2 / 2 + (y + dy - oy) * sc)

    lay = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    body = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(body)
    for i in range(5):
        d.polygon([P(0, i * 1.6), P(NOTCH, i * 1.6), P(NOTCH, (i + 1) * 1.6), P(0, (i + 1) * 1.6)],
                  fill=(RED if i % 2 == 0 else WHITE) + (255,))
    d.polygon([P(0, 0), P(6.5, 4), P(0, 8)], fill=BLUE + (255,))
    lay.alpha_composite(body)
    # la queue : deux pointes qui tombent quand on coupe
    a_t = int(255 * (1 - cut))
    if a_t > 3:
        tail = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        td = ImageDraw.Draw(tail)
        dx, dy = 2.6 * cut, 3.0 * cut * cut
        # bandes de la queue, decoupees par les deux pointes
        m = Image.new("L", (W2, H2), 0)
        md = ImageDraw.Draw(m)
        md.polygon([P(NOTCH, 0, dx, dy), P(13, 0, dx, dy), P(NOTCH, 4, dx, dy)], fill=255)
        md.polygon([P(NOTCH, 4, dx, dy), P(13, 8, dx, dy), P(NOTCH, 8, dx, dy)], fill=255)
        for i in range(5):
            td.polygon([P(NOTCH - 0.02, i * 1.6, dx, dy), P(13, i * 1.6, dx, dy), P(13, (i + 1) * 1.6, dx, dy),
                        P(NOTCH - 0.02, (i + 1) * 1.6, dx, dy)], fill=(RED if i % 2 == 0 else WHITE) + (a_t,))
        clip = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        clip.paste(tail, (0, 0), m)
        ImageDraw.Draw(clip).line([P(NOTCH, 0, dx, dy), P(13, 0, dx, dy), P(NOTCH, 4, dx, dy), P(13, 8, dx, dy),
                                   P(NOTCH, 8, dx, dy)], fill=INK + (a_t,), width=int(5 * ss), joint="curve")
        lay.alpha_composite(clip)
    od = ImageDraw.Draw(lay)
    a_o = int(255 * (1 - remove))
    if a_o > 3:
        ov = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        vd = ImageDraw.Draw(ov)
        r_w, r_r = O_R * sc, D_R * sc
        cx, cy = P(*O_C)
        vd.ellipse((cx - r_w, cy - r_w, cx + r_w, cy + r_w), fill=WHITE + (a_o,))
        vd.ellipse((cx - r_r, cy - r_r, cx + r_r, cy + r_r), fill=RED + (a_o,))
        for j, (sx, sy, sr) in enumerate(STARS):
            if j == KEEP:
                continue
            x, y = P(sx, sy)
            vd.polygon(kg.star_pts(x, y, sr * sc, rot=0, inner=0.4), fill=WHITE + (a_o,))
        lay.alpha_composite(ov)
    # l'etoile gardee
    sx, sy, sr = STARS[KEEP]
    e = kg.ease_in_out(move)
    x0, y0, r0 = sx + (PR_STAR[0] - sx) * e, sy + (PR_STAR[1] - sy) * e, sr + (PR_STAR[2] - sr) * e
    x, y = P(x0, y0)
    od.polygon(kg.star_pts(x, y, r0 * sc, rot=0, inner=0.4), fill=WHITE + (255,))
    # contour du corps (et de la queue tant qu'elle est la)
    if cut < 0.02:
        pts = [P(0, 0), P(13, 0), P(NOTCH, 4), P(13, 8), P(0, 8)]
    else:
        pts = [P(0, 0), P(NOTCH, 0), P(NOTCH, 8), P(0, 8)]
    od.line(pts + [pts[0]], fill=INK + (255,), width=int(6 * ss), joint="curve")
    if frame:
        od.rounded_rectangle((0, 0, W2 - 1, H2 - 1), 22 * ss, outline=INK + (255,), width=int(10 * ss))
    out = lay.resize((w, h), Image.LANCZOS)
    if frame:  # coins arrondis du cadre de zoom
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=255)
        out.putalpha(Image.composite(out.getchannel("A"), Image.new("L", (w, h), 0), m))
    return out


def indonesia(w, h):
    im = Image.new("RGB", (w, h), WHITE)
    ImageDraw.Draw(im).rectangle((0, 0, w, h // 2), fill=(206, 17, 38))
    return im


def puerto_rico(w, h, ss=2):
    W2, H2 = w * ss, h * ss
    im = Image.new("RGB", (W2, H2), WHITE)
    d = ImageDraw.Draw(im)
    for i in range(5):
        if i % 2 == 0:
            d.rectangle((0, round(i * H2 / 5), W2, round((i + 1) * H2 / 5)), fill=(237, 0, 0))
    tw = H2 * 0.866
    d.polygon([(0, 0), (tw, H2 / 2), (0, H2)], fill=(0, 80, 240))
    d.polygon(kg.star_pts(tw / 3, H2 / 2, H2 * 0.17, rot=0, inner=0.4), fill=WHITE)
    return im.resize((w, h), Image.LANCZOS)


def japan(w, h, ss=2):
    W2, H2 = w * ss, h * ss
    im = Image.new("RGB", (W2, H2), WHITE)
    r = H2 * 0.3
    ImageDraw.Draw(im).ellipse((W2 / 2 - r, H2 / 2 - r, W2 / 2 + r, H2 / 2 + r), fill=(188, 0, 45))
    return im.resize((w, h), Image.LANCZOS)


def mexico(w, h):
    import flags_in_flag as F
    return F.FLAGS["mexico"](w, h)


def mystery(w, h):
    im = Image.new("RGB", (w, h), (40, 46, 90))
    q = kg.text_sprite("?", int(h * 0.8), kg.YELLOW, stroke=int(h * 0.05), shadow=False)
    im.paste(q, (int(w / 2 - q.width / 2), int(h / 2 - q.height / 2 + h * 0.04)), q)
    return im


if __name__ == "__main__":
    ohio(780, 480).save("/tmp/ohio_test.png")
    ohio(780, 480, remove=1, cut=1, move=1).save("/tmp/ohio_pr.png")
    ohio(780, 480, zoom=2.9, frame=True).save("/tmp/ohio_zoom.png")
    puerto_rico(300, 200).save("/tmp/pr.png")
    print("ok")
