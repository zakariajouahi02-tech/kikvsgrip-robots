"""Ajoute des drapeaux a l'image VEXO 3D : USA sur l'antenne (a la place du fanion violet), Allemagne dans la main gauche."""
import math, os
import cairocffi as cairo
from PIL import Image
import rk
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def drapeau_ondule(c, code, x, y, w, h, amp=8):
    fl = rk.flag_surface(code, int(w), int(h))
    n = 24
    for i in range(n):  # bandes verticales decalees = drapeau qui ondule
        x0 = i * w / n
        dy = amp * math.sin(i / n * math.pi * 1.6)
        c.save(); c.rectangle(x + x0, y + dy - 2, w / n + 1, h + 4); c.clip()
        c.set_source_surface(fl, x, y + dy); c.paint()
        sh = 0.18 * math.cos(i / n * math.pi * 1.6)  # ombre / lumiere des plis
        c.set_source_rgba(*((1, 1, 1) if sh > 0 else (0, 0, 0)), abs(sh)); c.rectangle(x + x0, y + dy, w / n + 1, h); c.fill()
        c.restore()
    c.set_source_rgba(0.08, 0.06, 0.2, 0.9); c.set_line_width(5)  # contour
    c.move_to(x, y)
    for i in range(n + 1):
        c.line_to(x + i * w / n, y + amp * math.sin(i / n * math.pi * 1.6))
    for i in range(n, -1, -1):
        c.line_to(x + i * w / n, y + h + amp * math.sin(i / n * math.pi * 1.6))
    c.close_path(); c.stroke()


def main(src, dst):
    im = Image.open(src).convert("RGBA"); p = "/tmp/_v3d.png"; im.save(p)
    s = cairo.ImageSurface.create_from_png(p); c = cairo.Context(s)
    # USA sur l'antenne, colle au mat (x 862), couvre le fanion violet
    drapeau_ondule(c, "US", 872, 82, 210, 132, amp=9)
    # Allemagne dans la main gauche : petit mat qui part du poing
    c.set_source_rgb(0.1, 0.08, 0.22); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(452, 1010); c.line_to(398, 735); c.stroke()
    c.set_source_rgb(0.85, 0.85, 0.9); c.set_line_width(9)
    c.move_to(452, 1010); c.line_to(398, 735); c.stroke()
    drapeau_ondule(c, "DE", 214, 728, 186, 116, amp=8)
    s.write_to_png(p)
    Image.open(p).convert("RGB").save(dst, quality=94)
    return dst


if __name__ == "__main__":
    print(main(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref", "vexo_3d.jpg"), os.path.join(OUT, "vexo_3d_drapeaux.jpg")))
