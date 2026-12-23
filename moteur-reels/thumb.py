import sys
import cairocffi as cairo, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import anim as A
import scenes_rat as SR
W, H = A.W, A.H
for theme in ("nuit", "encre"):
    A.THEME = theme
    BG = A.fond()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    SR.SEG = [0, 1, 99]
    c.save()
    c.translate(0, 250)
    SR.scene(c, "open", 1.0, 1.0)
    c.restore()
    surf.flush()
    arr = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data())
    base = BG.copy()
    a = arr[:, :, 3]
    if theme == "nuit":
        sm = cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5)
        gl = cv2.resize(sm, (W, H))
        base = cv2.add(base, cv2.multiply(cv2.merge([gl, gl, gl]), (1.0, 0.88, 0.35, 0), scale=1.1))
    base = cv2.add(cv2.multiply(base, cv2.merge([255 - a] * 3), scale=1 / 255.0), arr[:, :, :3])
    im = Image.fromarray(cv2.cvtColor(base, cv2.COLOR_BGR2RGB)).convert("RGBA")
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    lines = [("THE TRAP", 170, 270), ("WE ALL", 150, 440), ("FALL INTO", 150, 590)]
    for txt, size, y in lines:
        f = ImageFont.truetype(A.ANTON, size)
        w = d.textlength(txt, font=f)
        if theme == "encre":
            d.rectangle((W / 2 - w / 2 - 30, y - size * 0.53, W / 2 + w / 2 + 30, y + size * 0.51), fill=(255, 212, 59, 255))
            d.text((W / 2, y), txt, font=f, fill=(17, 18, 28, 255), anchor="mm")
        else:
            col = (255, 255, 255, 255) if txt == "WE ALL" else (255, 79, 216, 255)
            d.text((W / 2, y), txt, font=f, fill=col, anchor="mm", stroke_width=10, stroke_fill=(10, 12, 30, 255))
    if theme == "nuit":
        g = t.split()[3].filter(ImageFilter.GaussianBlur(16))
        glow = Image.new("RGBA", (W, H), (255, 79, 216, 0))
        glow.putalpha(g.point(lambda v: min(255, int(v * 0.8))))
        im = Image.alpha_composite(im, glow)
    im = Image.alpha_composite(im, t).convert("RGB")
    name = "neon" if theme == "nuit" else "style A"
    im.save(f"/home/claude/Miniature rat ({name}).jpg".replace(" (style A)", " - style A").replace(" (neon)", " - neon"), quality=92)
print("ok")
