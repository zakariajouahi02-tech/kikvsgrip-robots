"""Texte arabe pour Comflix : lignes riches (mots noirs / rouges), mise en page de droite a gauche."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

F = "/home/claude/comflix/fonts/"
FONTS = {
    "titre": F + "Amiri-Bold.ttf",
    "texte": F + "Amiri-Regular.ttf",
    "ruqaa": F + "ArefRuqaa-Bold.ttf",
    "lalezar": F + "Lalezar-Regular.ttf",
    "kufi": F + "ReemKufi[wght].ttf",
}
NOIR = (28, 26, 24)
ROUGE = (200, 30, 36)
GRIS = (120, 112, 104)
_cache = {}


def font(name, size):
    k = (name, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(FONTS[name], size, layout_engine=ImageFont.Layout.RAQM)
    return _cache[k]


def _word_box(w, f):
    return f.getbbox(w, direction="rtl", language="ar")


def rich(lines, fname="titre", size=120, gap=0.25, lead=1.25, stroke=0, stroke_fill=(255, 255, 255)):
    """lines : liste de lignes ; ligne = liste de (texte, couleur). Les mots vont de droite a gauche.
    Rend une image RGBA serree autour du texte, lignes centrees."""
    f = font(fname, size)
    space = size * gap
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * lead)
    laid = []
    wmax = 0
    for line in lines:
        words = []
        for txt, col in line:
            for w in txt.split():
                b = _word_box(w, f)
                words.append((w, col, b))
        width = sum(b[2] - b[0] for _, _, b in words) + space * max(0, len(words) - 1)
        laid.append((words, width))
        wmax = max(wmax, width)
    pad = 20 + stroke
    W = int(wmax + 2 * pad)
    H = int(lh * len(lines) + 2 * pad)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, (words, width) in enumerate(laid):
        x = W / 2 + width / 2  # bord droit de la ligne
        y = pad + i * lh
        for w, col, b in words:
            ww = b[2] - b[0]
            x -= ww
            d.text((x - b[0], y), w, font=f, fill=col + (255,), direction="rtl", language="ar",
                   stroke_width=stroke, stroke_fill=stroke_fill)
            x -= space
    # serrer
    a = np.array(img)[:, :, 3]
    ys, xs = np.nonzero(a)
    if len(xs):
        img = img.crop((max(0, xs.min() - 6), max(0, ys.min() - 6), min(W, xs.max() + 7), min(H, ys.max() + 7)))
    return img


def parse(s, col=NOIR, red=ROUGE):
    """'texte *mot rouge* texte' -> segments ; '|' coupe les lignes."""
    out = []
    for ln in s.split("|"):
        segs = []
        parts = ln.split("*")
        for k, p in enumerate(parts):
            if p.strip():
                segs.append((p.strip(), red if k % 2 else col))
        out.append(segs)
    return out


if __name__ == "__main__":
    bg = Image.new("RGBA", (1080, 1920), (243, 239, 230, 255))
    y = 40
    for fn in ["titre", "ruqaa", "lalezar", "kufi", "texte"]:
        im = rich(parse("دُلَّني على *الســوق*|بلا مـال ولا *بيـت*"), fn, 110)
        bg.alpha_composite(im, ((1080 - im.width) // 2, y))
        y += im.height + 30
    bg.convert("RGB").save("/home/claude/comflix/test_fonts.jpg", quality=90)
