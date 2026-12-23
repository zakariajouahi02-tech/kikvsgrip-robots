import math, random
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from identite_redkop import figure, line, hx, W, H, ANTON, POP


def coins(c, x, y, n=3):
    for i in range(n):
        yy = y - i * 9
        c.save()
        c.translate(x, yy)
        c.scale(22, 8)
        c.arc(0, 0, 1, 0, 2 * math.pi)
        c.restore()
        c.set_source_rgba(*hx("B8862A"))
        c.fill()
        c.save()
        c.translate(x, yy - 3)
        c.scale(22, 8)
        c.arc(0, 0, 1, 0, 2 * math.pi)
        c.restore()
        c.set_source_rgba(*hx("F2C14E"))
        c.fill()


def scene(p, name):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *p["bg0"])
    g.add_color_stop_rgba(0.75, *p["bg1"])
    c.set_source(g)
    c.paint()
    random.seed(4)
    if p["stars"]:
        for _ in range(40):
            c.arc(random.uniform(0, W), random.uniform(320, 640), random.uniform(0.6, 1.6), 0, 2 * math.pi)
            c.set_source_rgba(1, 1, 1, random.uniform(0.15, 0.5))
            c.fill()
    mg = cairo.RadialGradient(455, 615, 8, 455, 615, 100)
    mg.add_color_stop_rgba(0, *p["moon"][:3], 0.3)
    mg.add_color_stop_rgba(1, *p["moon"][:3], 0)
    c.set_source(mg)
    c.arc(455, 615, 100, 0, 2 * math.pi)
    c.fill()
    c.arc(455, 615, 20, 0, 2 * math.pi)
    c.set_source_rgba(*p["moon"])
    c.fill()
    c.move_to(0, 720)
    for i in range(0, W + 30, 30):
        c.line_to(i, 700 - 30 * math.sin(i / 90.0) - 15 * math.sin(i / 37.0))
    c.line_to(W, 760)
    c.line_to(0, 760)
    c.close_path()
    c.set_source_rgba(*p["hills"])
    c.fill()
    gy = 790
    c.rectangle(0, gy - 30, W, H)
    c.set_source_rgba(*p["ground"])
    c.fill()
    line(c, [(0, gy - 30), (W, gy - 30)], 2, p["gline"])
    figure(c, 190, gy, 400, p["hero"], p["hero_rim"], body=p["body"], glow=p["hero"], arm=p["hero"])
    figure(c, 355, gy, 400, p["other"], p["other_rim"], body=p["body"])
    coins(c, 262, gy - 40)
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    im = Image.fromarray(a[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(im)
    acc = tuple(int(v * 255) for v in p["hero"][:3])
    txt = tuple(int(v * 255) for v in p["text"][:3])
    sub = tuple(int(v * 255) for v in p["sub"][:3])
    f1 = ImageFont.truetype(ANTON, 80)
    for t, y, col in (("SAME SALARY.", 120, txt), ("WHO'S BROKE?", 210, acc)):
        w = d.textlength(t, font=f1)
        d.text(((W - w) / 2, y), t, font=f1, fill=col)
    f3 = ImageFont.truetype(POP, 20)
    for t, x, col in (("HIM", 190, acc), ("HIS FRIEND", 355, sub)):
        t2 = " ".join(t)
        w = d.textlength(t2, font=f3)
        d.text((x - w / 2, 345), t2, font=f3, fill=col)
    f4 = ImageFont.truetype(POP, 26)
    t = "Same job. Same city."
    w = d.textlength(t, font=f4)
    d.text(((W - w) / 2, 810), t, font=f4, fill=txt)
    f2 = ImageFont.truetype(POP, 28)
    w = d.textlength(name, font=f2)
    d.rounded_rectangle(((W - w) / 2 - 22, 878, (W + w) / 2 + 22, 928), 25, fill=(255, 255, 255))
    d.text(((W - w) / 2, 884), name, font=f2, fill=(15, 15, 18))
    return im


NUIT = dict(bg0=hx("0F1628"), bg1=hx("1D2944"), stars=True, moon=hx("EAF0FF"), hills=hx("223252"),
            ground=hx("141C30"), gline=hx("33456B"), body=hx("080B12"), other=hx("9AA3B5"),
            other_rim=hx("3F4D6E"), text=hx("F4F6FB"), sub=hx("A8B1C4"))

if __name__ == "__main__":
    opts = [
        (dict(NUIT, hero=hx("3D8BFF"), hero_rim=hx("3D8BFF")), "1. NUIT + BLEU ÉLECTRIQUE"),
        (dict(NUIT, hero=hx("2FD4C8"), hero_rim=hx("2FD4C8")), "2. NUIT + CYAN"),
        (dict(bg0=hx("EEF0F2"), bg1=hx("CDD2D8"), stars=False, moon=hx("FFFFFF"), hills=hx("B9BFC7"),
              ground=hx("9AA1AA"), gline=hx("7D848E"), body=hx("121418"), other=hx("6B717B"),
              other_rim=hx("121418"), text=hx("15171C"), sub=hx("4A5059"),
              hero=hx("2F6BFF"), hero_rim=hx("121418")), "3. BRUME CLAIRE + BLEU"),
    ]
    ims = [scene(*o) for o in opts]
    sheet = Image.new("RGB", (W * 3 + 30, H + 20), (255, 255, 255))
    for i, im in enumerate(ims):
        sheet.paste(im, (10 + i * (W + 5), 10))
    sheet.save("/home/claude/Page - palettes qui marchent.jpg", quality=88)
    sheet.resize((sheet.width // 2, sheet.height // 2)).save("palettes_chk.jpg", quality=80)
