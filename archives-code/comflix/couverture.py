import cv2, numpy as np, cairocffi as cairo
import papier as P, txt
fr = P.background()
surf = cairo.ImageSurface.create_for_data(memoryview(fr.reshape(-1)), cairo.FORMAT_ARGB32, P.W, P.H, P.W * 4)
ctx = cairo.Context(surf)
a = P.Art(seed=9)
P.signpost(a, 560, 1560)
P.draw(ctx, a, 1)
c = P.Art(seed=3, wob=0.5)
P.stack(c, 300, 1540, 6); P.stack(c, 390, 1550, 9); P.stack(c, 780, 1550, 4)
P.draw(ctx, c, 1)
surf.flush(); del ctx, surf
P.paste(fr, P.small("Comflix", 40, txt.GRIS, "lalezar"), 540, 80, 0.8)
P.paste(fr, P.small("رفض نصفَ ثروةٍ... وقال:", 70, txt.NOIR, "titre"), 540, 250)
P.paste(fr, P.head("*دُلَّني على السوق*", 160), 540, 370)
P.paste(fr, P.small("عبد الرحمن بن عوف  ·  4 قواعد", 62, txt.GRIS, "titre"), 540, 640)
P.paste(fr, P.small("السوق", 92, txt.ROUGE, "lalezar"), 545, 1130, 1.0, 1.0, "center")
cv2.imwrite("couverture_comflix_awf.jpg", fr[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])
