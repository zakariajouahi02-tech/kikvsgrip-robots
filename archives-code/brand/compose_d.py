"""Planche D (3D) avec les memes reperes que les planches 2D."""
from PIL import Image, ImageDraw
import lineup as L

W, floor, KH = 1600, 760, 470
im = Image.open("d3.ppm").convert("RGB")
d = ImageDraw.Draw(im)
# repere 100 % en pointilles, seulement sur le fond (derriere les personnages)
px = im.load()
y = floor - KH
for x in range(90, W - 90):
    if (x // 10) % 2 == 0:
        for yy in (y, y + 1):
            r, g, b = px[x, yy]
            if r > 245 and g > 245 and b > 245:
                px[x, yy] = (222, 226, 232)
L.text(d, (W / 2, 62), "Piste D : 3D (notre moteur)", 46, (32, 51, 84), L.FONT_LAT, "mm")
L.text(d, (W / 2, 112), "Vrais volumes, lumière studio, matières mates", 26, (90, 100, 120), L.FONT_LAT2, "mm")
L.text(d, (100, y - 16), "100 %", 20, (150, 160, 175), L.FONT_LAT2, "ls")
xs = {"rami": 1180, "ramzo": 800, "rima": 420}
crops = {"rami": (xs["rami"] - 170, floor - KH - 40, xs["rami"] + 170, floor + 10),
         "ramzo": (xs["ramzo"] - 140, floor - KH * 0.42 - 150, xs["ramzo"] + 140, floor - KH * 0.42 + 130),
         "rima": (xs["rima"] - 170, floor - KH - 40, xs["rima"] + 170, floor + 10)}
tiles = []
for key in ("rima", "ramzo", "rami"):
    cr = im.crop(crops[key])
    side = max(cr.size)
    sq = Image.new("RGB", (side, side), (255, 255, 255))
    sq.paste(cr, ((side - cr.width) // 2, (side - cr.height) // 2))
    tiles.append(sq.resize((32, 32), Image.LANCZOS).resize((72, 72), Image.NEAREST))
d.rounded_rectangle((W - 380, 150, W - 70, 280), 18, fill=(240, 243, 247))
L.text(d, (W - 225, 178), "Test 32 × 32 px", 22, (90, 100, 120), L.FONT_LAT2, "mm")
for k, t in enumerate(tiles):
    im.paste(t, (W - 357 + k * 96, 198))
L.text(d, (xs["ramzo"], floor - KH * 0.42 + KH * 0.35 / 2 + 70), "≈ 35 % de leur taille", 20, (150, 160, 175), L.FONT_LAT2, "mm")
for key, ar, lat, col in (("rami", "رامي", "Rami", (32, 184, 176)), ("ramzo", "رمزو", "Ramzo", (230, 170, 0)),
                          ("rima", "ريما", "Rima", (255, 100, 133))):
    L.text(d, (xs[key], floor + 58), ar, 56, col, L.FONT_AR, "mm")
    L.text(d, (xs[key], floor + 112), lat, 28, (32, 51, 84), L.FONT_LAT, "mm")
im.save("piste_D.png")
print("ok")
