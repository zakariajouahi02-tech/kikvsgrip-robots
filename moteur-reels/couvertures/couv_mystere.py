import os, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/kikvsgrip/moteur-reels")
F = "/home/claude/kikvsgrip/moteur-reels/fonts/Lalezar-Regular.ttf"
W, H = 1080, 1920

def vignette(bgr, cx, cy, r, floor=0.18):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 0.8) ** 2) / r
    m = np.clip(1.0 - (d - 0.55) * 0.9, floor, 1.0)
    return (bgr.astype(np.float32) * m[:, :, None]).astype(np.uint8)

def big_q(im, cx, cy, size=720, alpha=70):
    f = ImageFont.truetype(F, size)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((cx, cy), "؟", font=f, fill=(61, 139, 255, alpha), anchor="mm", direction="rtl", language="ar")
    glow = lay.copy()
    a = np.asarray(glow.split()[3]); a = cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4)), (0, 0), 10); a = cv2.resize(a, (W, H))
    g = Image.new("RGBA", (W, H), (61, 139, 255, 0)); g.putalpha(Image.fromarray(a))
    return Image.alpha_composite(Image.alpha_composite(im, g), lay)

def titre(im, l1, l2, y, s1=92, s2=108):
    d = ImageDraw.Draw(im)
    for txt, size, col, yy in ((l1, s1, (255, 255, 255), y), (l2, s2, (61, 139, 255), y + s1 + 44)):
        f = ImageFont.truetype(F, size)
        while d.textlength(txt, font=f, direction="rtl", language="ar") > W - 110:
            size -= 4; f = ImageFont.truetype(F, size)
        d.text((W / 2, yy), txt, font=f, fill=col, anchor="mt", direction="rtl", language="ar", stroke_width=7, stroke_fill=(4, 7, 16))
    return im

def to_im(bgr):
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")

if __name__ == "__main__":
    which = sys.argv[1]
    if which == "grotte":
        import kahf
        kahf.txt2 = lambda *a, **k: None; kahf.text = lambda *a, **k: None
        fr = kahf.frame(8.5)
        new = np.zeros_like(fr); new[:] = (6, 5, 4); new[330:] = fr[:H - 330]
        new = vignette(new, 760, 1350, 900, 0.10)
        im = titre(to_im(new), "انهار عليه كلُّ شيء...", "فماذا وجد خلف الظلام؟", 200)
        out = "Shifrat - couverture La grotte.jpg"
    elif which == "doua":
        import douav
        douav.put = lambda *a, **k: None
        fr = vignette(douav.frame(3.0), 540, 1150, 820, 0.12)
        im = big_q(to_im(fr), 540, 760, size=470, alpha=80)
        im = titre(im, "سطرٌ واحد يجمع الدنيا والآخرة", "هل تعرفه؟", 215, s1=84, s2=124)
        out = "Shifrat - couverture Doua Rabbana.jpg"
    else:
        os.environ["LANGUE"] = "ar"
        import plan
        fr = plan.frame(12.5)
        bg = fr[60, 540].copy()
        fr[:985] = bg                                  # cache le panneau « ton choix » et les etiquettes
        new = np.empty_like(fr); new[:] = bg; new[:H - 180] = fr[180:]
        new = vignette(new, 640, 1120, 950, 0.25)
        im = titre(to_im(new), "فاته القارب...", "فما الذي كان قادمًا؟", 380, s1=110, s2=110)
        out = "Shifrat - couverture Le bateau.jpg"
    im.convert("RGB").save("/home/claude/couv/" + out, quality=93)
    print("ok", out)
