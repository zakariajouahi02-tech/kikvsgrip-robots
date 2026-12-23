"""Maquette 9:16 du format « drapeaux caches » facon Kik vs Grip, avec la piste C et la piste D."""
import io

import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import lineup as L

W, H = 1080, 1920
GROUND = 1630
EAGLE = Image.open("/home/claude/proto/ar/eagle_xl.png").convert("RGBA")


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def ar_text(d, xy, s, size, fill, stroke=0, stroke_fill=None, path=L.FONT_AR):
    d.text(xy, s, font=font(path, size), fill=fill, anchor="mm", direction="rtl", language="ar",
           stroke_width=stroke, stroke_fill=stroke_fill)


def background():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):  # ciel
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(105 + 90 * k), int(175 + 55 * k), int(240 + 12 * k)))
    for cx, cy, s in ((150, 1250, 0.9), (930, 1200, 0.8)):  # nuages
        for dx, dy, r in ((-60, 10, 55), (0, -15, 75), (65, 8, 58), (20, 25, 60)):
            d.ellipse((cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s), fill=(255, 255, 255))
    # sol facon jeu video : herbe + briques
    d.rectangle((0, GROUND, W, H), fill=(150, 92, 52))
    for row, y in enumerate(range(GROUND + 34, H, 56)):
        d.line([(0, y), (W, y)], fill=(112, 66, 36), width=5)
        off = 0 if row % 2 else 60
        for x in range(-off, W, 120):
            d.line([(x, y), (x, y + 56)], fill=(112, 66, 36), width=5)
    d.rectangle((0, GROUND, W, GROUND + 34), fill=(98, 190, 70))
    d.rectangle((0, GROUND + 28, W, GROUND + 38), fill=(70, 150, 50))
    return im


def flag(im):
    x0, y0, fw, fh = 110, 260, 860, 573
    lay = Image.new("RGBA", (fw, fh))
    ld = ImageDraw.Draw(lay)
    for i, c in enumerate(((206, 17, 38), (255, 255, 255), (0, 0, 0))):
        ld.rectangle((0, i * fh / 3, fw, (i + 1) * fh / 3), fill=c)
    eg = EAGLE.copy()
    eg.thumbnail((int(fh / 3 * 0.92 * eg.width / eg.height), int(fh / 3 * 0.92)), Image.LANCZOS)
    lay.alpha_composite(eg, ((fw - eg.width) // 2, (fh - eg.height) // 2))
    mask = Image.new("L", (fw, fh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, fw, fh), 26, fill=255)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 - 12, y0 - 12, x0 + fw + 12, y0 + fh + 12), 34, fill=(32, 51, 84))
    im.paste(lay.convert("RGB"), (x0, y0), mask)


def texts(im):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((250, 120, 830, 210), 45, fill=(32, 51, 84), outline=(255, 255, 255), width=5)
    ar_text(d, (540, 160), "فَتِّشْ في عَلَمِ مِصْرَ", 58, (255, 212, 71))
    ar_text(d, (540, 985), "كَمْ عَلَمًا", 120, (255, 255, 255), 10, (32, 51, 84))
    ar_text(d, (540, 1120), "تَجِدُ؟", 130, (255, 212, 71), 10, (32, 51, 84))


def sprites_c():
    """Les persos de la piste C dessines sur fond transparent."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1600, 1000)
    c = cairo.Context(surf)
    p = L.Pen(c, "C")
    floor, KH = 760, 470
    L.kid(p, 1180, floor, KH, "C", girl=False)
    L.kid(p, 420, floor, KH, "C", girl=True)
    L.ramzo(p, 800, floor - KH * 0.42, KH * 0.35, "C", floor)
    buf = io.BytesIO()
    surf.write_to_png(buf)
    return Image.open(io.BytesIO(buf.getvalue())).convert("RGBA")


def place(im, sheet, scale):
    """Recadre les 3 persos de la planche (pieds a y=760) et les pose sur le sol de la scene."""
    cuts = {"rima": (230, 290, 610, 800), "ramzo": (640, 400, 960, 800), "rami": (990, 290, 1370, 800)}
    xs = {"rima": 230, "ramzo": 540, "rami": 850}
    base = im.convert("RGBA")
    for k, box in cuts.items():
        spr = sheet.crop(box)
        a = spr.getchannel("A")  # bords en fondu pour ne pas couper l'ombre au sol net
        fade = Image.new("L", spr.size, 255)
        fd = ImageDraw.Draw(fade)
        for i in range(60):
            v = int(255 * i / 60)
            fd.line([(i, 0), (i, spr.height)], fill=v)
            fd.line([(spr.width - 1 - i, 0), (spr.width - 1 - i, spr.height)], fill=v)
        from PIL import ImageChops
        spr.putalpha(ImageChops.multiply(a, fade))
        spr = spr.resize((int(spr.width * scale), int(spr.height * scale)), Image.LANCZOS)
        foot = int((760 - box[1]) * scale)  # la ligne du sol dans le sprite
        base.alpha_composite(spr, (int(xs[k] - spr.width / 2), GROUND + 18 - foot))
    d = ImageDraw.Draw(base)
    # bulle de Ramzo
    d.rounded_rectangle((585, 1255, 800, 1345), 40, fill=(255, 255, 255), outline=(32, 51, 84), width=5)
    d.polygon([(610, 1335), (585, 1385), (650, 1342)], fill=(255, 255, 255), outline=(32, 51, 84))
    ar_text(d, (692, 1298), "هيّا!", 56, (32, 51, 84))
    return base.convert("RGB")


def main():
    bg = background()
    flag(bg)
    texts(bg)
    c = place(bg, sprites_c(), 0.78)
    dsheet = Image.open("d3a.png").convert("RGBA")
    d3 = place(bg, dsheet, 0.78)
    c.save("format_C.jpg", quality=92)
    d3.save("format_D.jpg", quality=92)
    # les deux cote a cote, avec la vraie capture Kik vs Grip en reference
    tw = 540
    th = int(H * tw / W)
    out = Image.new("RGB", (tw * 2 + 90, th + 140), (236, 240, 245))
    dd = ImageDraw.Draw(out)
    for i, (im, lab) in enumerate(((c, "C : Autocollant"), (d3, "D : 3D, notre moteur"))):
        x = 30 + i * (tw + 30)
        out.paste(im.resize((tw, th), Image.LANCZOS), (x, 110))
        L.text(dd, (x + tw / 2, 62), lab, 36, (32, 51, 84), L.FONT_LAT, "mm")
    out.save("Format drapeaux - C ou D.jpg", quality=90)
    print("ok")


if __name__ == "__main__":
    main()
