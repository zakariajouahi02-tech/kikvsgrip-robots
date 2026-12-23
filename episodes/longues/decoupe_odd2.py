#!/usr/bin/env python3
"""Decoupe la longue « Odd One Out Part 2 » (16:9) en 11 Shorts verticaux, avec couvertures et fiches JSON.
La version verticale d'origine n'existe pas : on recompose l'image 16:9 en 9:16 (drapeaux en haut, Kik et Grip en bas).
Aucun credit : on reutilise la video publiee.

  python3 decoupe_odd2.py stills      -> planche d'images fixes (une par partie)
  python3 decoupe_odd2.py go          -> les 11 videos TikTok (fin « FOLLOW FOR PART n »), dans a-publier/tiktok
  python3 decoupe_odd2.py youtube [n…] -> les Shorts YouTube (fin : Grip dit « SUBSCRIBE FOR PART n » + bouton
                                         SUBSCRIBE anime, voir carton_subscribe.py), dans a-publier/youtube
  python3 decoupe_odd2.py covers      -> les 11 couvertures 1080x1440
  python3 decoupe_odd2.py json        -> les 11 fiches

Debuts de manches (s) lus dans la video par OCR de l'en-tete « ROUND n/30 », puis cales a l'image pres."""
import io
import json
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carton_subscribe as CS

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "recettes/a-publier/kik-long-6-odd-one-out-2.mp4")
OUT = os.path.join(ROOT, "recettes/a-publier/tiktok")
FONT = os.path.join(ROOT, "recettes/fonts/Anton-Regular.ttf")
FLAGS = os.environ.get("FLAGS_DIR", "/home/claude/verif/a/package/flags/4x3/")
PREFIX = "odd2-tiktok"
OUT_YT = os.path.join(ROOT, "recettes/a-publier/youtube")
PREFIX_YT = "odd2-short"
TOTAL = 496.4
BOUNDS = {1: 15.667, 2: 30.367, 3: 44.867, 4: 61.067, 5: 76.467, 6: 90.433, 7: 107.9, 8: 122.133, 9: 138.967,
          10: 153.167, 11: 168.367, 12: 185.233, 13: 199.667, 14: 214.3, 15: 230.267, 16: 244.7, 17: 261.667,
          18: 281.767, 19: 296.7, 20: 314.2, 21: 328.3, 22: 343.067, 23: 358.067, 24: 373.767, 25: 388.3,
          26: 404.533, 27: 419.3, 28: 434.2, 29: 449.0, 30: 467.767}
LEAD = 0.0
# (premiere manche, derniere manche, niveau, etiquette)
PARTS = [(1, 3, "EASY", "Easy, 1/3"), (4, 6, "EASY", "Easy, 2/3"), (7, 8, "EASY", "Easy, 3/3"),
         (9, 11, "MEDIUM", "Medium, 1/3"), (12, 14, "MEDIUM", "Medium, 2/3"), (15, 16, "MEDIUM", "Medium, 3/3"),
         (17, 19, "HARD", "Hard, 1/4"), (20, 22, "HARD", "Hard, 2/4"), (23, 25, "HARD", "Hard, 3/4"),
         (26, 28, "HARD", "Hard, 4/4"), (29, 30, "IMPOSSIBLE", "The Impossible Round")]
N = len(PARTS)


def span(k):
    a, b = PARTS[k][0], PARTS[k][1]
    t0 = BOUNDS[a] - LEAD
    t1 = TOTAL if b == 30 else BOUNDS[b + 1] - LEAD
    return t0, t1


def esc(t):
    return t.replace(":", "\\:").replace("'", "’")


def accroche(k):
    """Ce que Grip (le presentateur) dit au public a la fin de la partie k : (ligne noire, accroche rouge)."""
    if k + 1 >= N:
        return "SUBSCRIBE FOR MORE FLAGS!", "A NEW FLAG QUIZ EVERY DAY"
    suivant = PARTS[k + 1][2]
    if suivant != PARTS[k][2]:
        teaser = {"MEDIUM": "MEDIUM ROUNDS ARE NEXT", "HARD": "HARD ROUNDS ARE NEXT",
                  "IMPOSSIBLE": "THE IMPOSSIBLE ROUND IS NEXT"}[suivant]
    else:
        teaser = "THINK YOU CAN BEAT IT?"
    return f"SUBSCRIBE FOR PART {k + 2}!", teaser


VOIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voix_subscribe")


def voix(k):
    """La replique de Grip (voix Harry, vidIQ) pour la fin de la partie k, et sa duree ; None s'il n'y en a pas."""
    f = os.path.join(VOIX, f"odd2-{k + 1:02d}.mp3")
    if not os.path.exists(f):
        return None, 0.0
    return f, float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


AVANCE = 0.5                     # le carton arrive 0,5 s avant la fin de la manche (apres la reponse et la replique)


def rallonge(k):
    """Secondes ajoutees a la fin pour que Grip dise sa replique sans couvrir la reponse. Pendant ce temps la video
    continue : on voit la question de la manche suivante (celle de la prochaine partie), sans son. A la toute fin de
    la longue, l'image reste figee."""
    vd = voix(k)[1]
    return max(CS.DUREE - AVANCE, 0.25 + vd + 0.35 - AVANCE) if vd else CS.DUREE - AVANCE


def duree_carton(k):
    return AVANCE + rallonge(k)


def son(k, d, i_voix):
    """Filtre audio : le son de la video se ferme a la fin de la manche, puis Grip dit sa replique."""
    e = d - AVANCE
    return (f"[0:a]afade=t=in:d=0.12,afade=t=out:st={d - 0.3:.2f}:d=0.3,apad=pad_dur={rallonge(k):.2f}[a0];"
            f"[{i_voix}:a]adelay={round((e + 0.25) * 1000)}:all=1,volume=0.8[a1];"
            f"[a0][a1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")


def graph(k, d, youtube=True):
    e = f"{d - 2.4:.2f}"
    D2 = d + (rallonge(k) if youtube else 0)          # duree finale (les overlays se calent dessus)
    base = (
        f"[0:v]tpad=stop_mode=clone:stop_duration={D2 - d:.2f},split=4[a][b][c][d];"
        "[a]crop=786:752:566:0,scale=1080:1033[top];"
        "[b]crop=578:872:0:180[gl];[c]crop=544:872:1376:180[kr];"
        "[gl][kr]hstack,scale=1080:840,pad=1080:1920:0:1080:color=0x5EA8FF[x1];"
        "[d]crop=240:60:1570:8,scale=168:42[chip];"
        "[x1][top]overlay=0:46[x2];[x2][chip]overlay=908:64[x3];"
        f"[x3]drawtext=fontfile={FONT}:text='{esc(f'PART {k + 1}/{N}')}':fontsize=34:fontcolor=white:borderw=4:bordercolor=black"
        f":x=14:y=66:box=1:boxcolor=0xE21E2D@0.95:boxborderw=10")
    if youtube:
        return base + "[x4];" + CS.filtre("x4", "v", D2, 1, 2, duree_carton(k))
    nxt = f"PART {k + 2}" if k + 1 < N else "MORE FLAGS"
    return (base + f":enable='lt(t,{e})',"
            f"drawtext=fontfile={FONT}:text='FOLLOW FOR':fontsize=64:fontcolor=0xFFDE17:borderw=7:bordercolor=black"
            f":x=(w-text_w)/2-10:y=1390:enable='gte(t,{e})',"
            f"drawtext=fontfile={FONT}:text='{nxt}':fontsize=64:fontcolor=0xFFDE17:borderw=7:bordercolor=black"
            f":x=(w-text_w)/2-10:y=1470:enable='gte(t,{e})'[v]")


def carton_inputs(k, d, work="/tmp/carton_odd2"):
    """Entrees ffmpeg du carton de fin (bulle de Grip, bouton SUBSCRIBE), calees sur les dernieres secondes."""
    bulle, bouton = CS.carton(work, *accroche(k), tag=f"bulle{k + 1:02d}")
    off = f"{d - AVANCE:.3f}"
    return ["-itsoffset", off, "-framerate", "30", "-i", bulle, "-itsoffset", off, "-framerate", "30", "-i", bouton]


def render(k, still=None, youtube=True):
    t0, t1 = span(k)
    d = t1 - t0
    name = os.path.join(OUT_YT, f"{PREFIX_YT}-{k + 1:02d}.mp4") if youtube else os.path.join(OUT, f"{PREFIX}-{k + 1:02d}.mp4")
    extra = carton_inputs(k, d) if youtube else []
    if still is not None:                              # still negatif = secondes avant la fin (le carton)
        at = d + rallonge(k) + still if still < 0 else still
        out = f"still_{k + 1:02d}_{at:.1f}.png"       # PNG : un JPEG fausse les blancs du carton
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", SRC, "-t", f"{d + (rallonge(k) if youtube else 0):.3f}", *extra,
                        "-filter_complex", graph(k, d, youtube), "-map", "[v]", "-ss", f"{at:.3f}", "-frames:v", "1", out], check=True)
        return out
    os.makedirs(os.path.dirname(name), exist_ok=True)
    vf = voix(k)[0] if youtube else None
    fc = graph(k, d, youtube) + (";" + son(k, d, 3) if vf else "")
    amap = ["-map", "[a]"] if vf else ["-map", "0:a", "-af", "afade=t=in:d=0.12"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", SRC, "-t", f"{d + (rallonge(k) if youtube else 0):.3f}", *extra, *(["-i", vf] if vf else []),
                    "-filter_complex", fc, "-map", "[v]", *amap,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-b:a", "128k", "-t", f"{d + (rallonge(k) if youtube else 0):.3f}", "-movflags", "+faststart", name + ".tmp.mp4"], check=True)
    os.replace(name + ".tmp.mp4", name)
    if youtube:                                        # meme fiche que la version TikTok (titre, description, tags)
        src = os.path.join(OUT, f"{PREFIX}-{k + 1:02d}.json")
        if os.path.exists(src):
            with open(src, encoding="utf-8") as fh, open(name[:-4] + ".json", "w", encoding="utf-8") as out:
                out.write(fh.read())
    return name, round(d + (rallonge(k) if youtube else 0), 1)


def covers():
    import cairosvg
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    for p in ("archives-code/en", "archives-code/ca", "episodes/longues", ""):
        sys.path.insert(0, os.path.join(ROOT, p))
    import faces as FC
    import odd2_script as O
    W, H, SS = 1080, 1440, 2
    MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Italic[wght].ttf"
    RED, YEL, WHITE, INK = (226, 30, 45), (255, 222, 23), (255, 255, 255), (20, 20, 30)

    def font(size):
        f = ImageFont.truetype(MONT, size * SS)
        f.set_variation_by_name(b"Black Italic")
        return f

    def pill(im, text, cy, size):
        d = ImageDraw.Draw(im)
        f = font(size)
        while d.textlength(text, font=f) > (W - 140) * SS:
            size -= 2
            f = font(size)
        tw = d.textlength(text, font=f)
        cx, cy, h = W * SS / 2, cy * SS, size * 1.6 * SS
        d.rounded_rectangle((cx - tw / 2 - 30 * SS, cy - h / 2, cx + tw / 2 + 30 * SS, cy + h / 2), h / 2,
                            fill=YEL + (255,), outline=INK + (255,), width=5 * SS)
        d.text((cx, cy + 2 * SS), text, font=f, fill=INK, anchor="mm")

    def card(im, img, box, pad=12, radius=26):
        x0, y0, x1, y1 = [v * SS for v in box]
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x0 + 8 * SS, y0 + 10 * SS, x1 + 8 * SS, y1 + 10 * SS), radius * SS, fill=(0, 0, 0, 90))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8 * SS)))
        ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), radius * SS, fill=WHITE + (255,))
        if img is None:
            return
        iw, ih = int(x1 - x0 - 2 * pad * SS), int(y1 - y0 - 2 * pad * SS)
        fl = img.resize((iw, ih), Image.LANCZOS)
        m = Image.new("L", fl.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, iw, ih), 14 * SS, fill=255)
        im.paste(fl, (int(x0 + pad * SS), int(y0 + pad * SS)), m)

    os.makedirs(os.path.join(OUT, "couvertures"), exist_ok=True)
    kik = FC.kik_face("amazed")
    for k, (a, b, level, _) in enumerate(PARTS):
        q, flags, _odd = O.ROUNDS[a - 1][0], O.ROUNDS[a - 1][1], O.ROUNDS[a - 1][2]
        if a == 29:  # la derniere partie montre la manche impossible
            q, flags = O.ROUNDS[29][0], O.ROUNDS[29][1]
        im = Image.new("RGB", (W * SS, H * SS), (88, 196, 242))
        d = ImageDraw.Draw(im)
        cx, cy, r = W * SS / 2, H * SS * 0.6, H * SS * 1.3
        for i in range(24):
            if i % 2:
                a0, a1 = math.radians(i * 15), math.radians(i * 15 + 15)
                d.polygon([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)), (cx + r * math.cos(a1), cy + r * math.sin(a1))],
                          fill=(112, 211, 248))
        im = im.convert("RGBA")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W * SS, 150 * SS), fill=RED + (255,))
        f = font(74)
        parts = [("FIND THE ", WHITE), ("ODD ONE OUT", YEL)]
        x = (W * SS - sum(d.textlength(t, font=f) for t, _ in parts)) / 2
        for t, col in parts:
            d.text((x, 78 * SS), t, font=f, fill=col, anchor="lm", stroke_width=5 * SS, stroke_fill=INK)
            x += d.textlength(t, font=f)
        pill(im, f"NEW ROUNDS  |  {level}  |  PART {k + 1}/{N}", 228, 40)
        boxes = [(120, 310, 520, 610), (560, 310, 960, 610), (120, 650, 520, 950), (560, 650, 960, 950)]
        for c, bx in zip(flags, boxes):
            png = cairosvg.svg2png(url=os.path.join(FLAGS, c + ".svg"), output_width=1200)
            card(im, Image.open(io.BytesIO(png)).convert("RGBA"), bx)
        card(im, None, (430, 540, 650, 720), radius=30)
        d = ImageDraw.Draw(im)
        d.text((540 * SS, 632 * SS), "?", font=font(150), fill=YEL, anchor="mm", stroke_width=7 * SS, stroke_fill=INK)
        pill(im, q, 1060, 60)
        s = kik.resize((300 * SS, 300 * SS), Image.LANCZOS)
        im.alpha_composite(s, (int(540 * SS - s.width / 2), int(1265 * SS - s.height / 2)))
        im.convert("RGB").resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "couvertures", f"{PREFIX}-{k + 1:02d}.jpg"), quality=92)
    print("couvertures OK")


def fiches():
    for k, (a, b, level, label) in enumerate(PARTS):
        title = ("Which One Is Luxembourg? The Impossible Flag Round" if a == 29
                 else f"Flag Quiz 2: Find the Odd One Out ({label})")
        desc = ("Pause and try to beat Kik! Full video on the channel: Flag Quiz: Find the Odd One Out Part 2, 30 New Rounds."
                "\n\n#shorts #kikvsgrip #flagquiz #flags #geography")
        meta = {"page": "kikvsgrip", "title": title, "youtube_title": title, "description": desc, "caption": desc,
                "tags": ["kikvsgrip", "kik vs grip", "flags", "flag quiz", "geography", "shorts", "cartoon", "animation",
                         "odd one out", "flag game"],
                "ai_label": True, "epingle": "What was your score? Easy, medium or hard?", "signature": "short-coupe"}
        json.dump(meta, open(os.path.join(OUT, f"{PREFIX}-{k + 1:02d}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("fiches OK")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "stills":
        for k in range(N):
            print(render(k, still=-0.5))
    elif cmd == "go":
        for k in range(N):
            print(render(k, youtube=False), flush=True)
    elif cmd == "youtube":
        for k in ([int(x) - 1 for x in sys.argv[2:]] or range(N)):
            print(render(k), flush=True)
    elif cmd == "covers":
        covers()
    elif cmd == "json":
        fiches()
