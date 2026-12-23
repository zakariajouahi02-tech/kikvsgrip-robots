"""Reference propre (sans texte ni reperes) de la piste B, pour le rendu 3D par IA."""
import io
import cairocffi as cairo
from PIL import Image
import lineup as L

W, H = 1536, 1024
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(surf)
c.set_source_rgb(1, 1, 1)
c.paint()
p = L.Pen(c, "B")
floor, KH = 880, 620
L.kid(p, 1080, floor, KH, "B", girl=False)
L.kid(p, 456, floor, KH, "B", girl=True)
L.ramzo(p, 768, floor - KH * 0.42, KH * 0.35, "B", floor)
buf = io.BytesIO()
surf.write_to_png(buf)
Image.open(io.BytesIO(buf.getvalue())).convert("RGB").save("/home/claude/kikvsgrip/apercu/images/rami-rima-ramzo-ref-B.jpg", quality=92)
print("ok")
