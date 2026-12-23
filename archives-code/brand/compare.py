"""Planche de comparaison : 6 rendus des memes personnages."""
from PIL import Image, ImageDraw
import lineup as L

IA = "/home/claude/kikvsgrip/apercu/images/"
TW, TH = 900, 520
tiles = [
    ("A", "Flat 2D", Image.open("piste_A.png").crop((180, 290, 1420, 900))),
    ("B", "Soft 2.5D", Image.open("piste_B.png").crop((180, 290, 1420, 900))),
    ("C", "Autocollant", Image.open("piste_C.png").crop((180, 290, 1420, 900))),
    ("D", "3D, notre moteur (gratuit, animable)", Image.open("piste_D.png").crop((180, 290, 1420, 900))),
    ("E", "3D jouet par IA (fidèle à nos dessins)", Image.open(IA + "rami-rima-ramzo-3D-IA-mai-image-2.7-2.jpg").crop((60, 60, 1476, 920))),
    ("F", "3D cinéma par IA (style Pixar)", Image.open(IA + "rami-rima-ramzo-3D-IA-flux.1-kontext-pro-2.jpg").crop((60, 90, 1188, 790))),
]
pad, head = 30, 70
W = 2 * TW + 3 * pad
H = 150 + 3 * (TH + head + pad)
sheet = Image.new("RGB", (W, H), (236, 240, 245))
d = ImageDraw.Draw(sheet)
L.text(d, (W / 2, 60), "Rami, Rima et Ramzo : 2D ou 3D ?", 50, (32, 51, 84), L.FONT_LAT, "mm")
L.text(d, (W / 2, 112), "Mêmes personnages, 6 rendus", 26, (90, 100, 120), L.FONT_LAT2, "mm")
for i, (k, name, im) in enumerate(tiles):
    x = pad + (i % 2) * (TW + pad)
    y = 150 + (i // 2) * (TH + head + pad)
    d.rounded_rectangle((x, y, x + TW, y + TH + head), 22, fill=(255, 255, 255))
    im = im.convert("RGB")
    im.thumbnail((TW - 40, TH - 10), Image.LANCZOS)
    sheet.paste(im, (x + (TW - im.width) // 2, y + head + (TH - im.height) // 2 - 6))
    d.rounded_rectangle((x + 20, y + 16, x + 72, y + 60), 12, fill=(32, 51, 84))
    L.text(d, (x + 46, y + 38), k, 28, (255, 255, 255), L.FONT_LAT, "mm")
    L.text(d, (x + 88, y + 38), name, 28, (32, 51, 84), L.FONT_LAT, "lm")
sheet.save("Rami Rima Ramzo - 2D ou 3D.png")
print(sheet.size)
