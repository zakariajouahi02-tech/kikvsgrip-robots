#!/usr/bin/env python3
"""
Anna Recipes : grilles d'engagement sur une seule image.
  - skip  : « Which One Would You Skip? », 8 plats reconfort numerotes (2 x 4)
  - pick3 : « Pick Three », 9 variantes d'un meme plat (3 x 3), meme contenant partout, question
            « Which three would you choose? » (familles dans recettes/grille_familles.json)
  Style par defaut : cle "grille_style" de recettes/config.json. --auto : programme le prochain creneau
  "grille_heure_local" (heure de Toronto) s'il n'est pas deja pris.

  1. pige 8 plats reconfort dans recettes/grille_plats.txt (pas ceux des 2 dernieres grilles)
  2. fait une photo IA par plat (meme modele gratuit que les photos d'Anna)
  3. monte la grille 1080 x 1350 : titre en haut, 8 photos avec leur numero et leur nom
  4. en test (DRY_RUN=true) : envoie l'image sur Telegram et la garde dans recettes/apercu/grille-test.jpg
     sinon : la programme sur la page Facebook Anna Recipes (Zernio) a l'heure demandee.

Usage : python recettes/grille.py --out build/grille [--plats "Meatloaf,Pot Roast,..."] [--quand "2026-12-14 19:00"]
Variables : POLLINATIONS_TOKEN, ZERNIO_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, DRY_RUN
"""
import argparse
import datetime
import json
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import photos as P  # noqa: E402  photos IA, Zernio, Telegram

FONTS = os.path.join(HERE, "fonts")
PLATS = os.path.join(HERE, "grille_plats.txt")
FAMILLES = os.path.join(HERE, "grille_familles.json")
STATE = os.path.join(ROOT, "state", "grille.json")
W, H = 1080, 1350
CREAM, BROWN, INK = (250, 238, 214), (92, 46, 22), (52, 30, 18)
TITRE = "Which One Would You Skip?"
TITRE3, SOUS3 = "Pick Three Items", "Which Three Would You Choose?"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def load_state():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    return {"grilles": []}


def pick(st, n=8):
    with open(PLATS, encoding="utf-8") as fh:
        plats = [x.strip() for x in fh if x.strip() and not x.startswith("#")]
    recent = {p for g in st["grilles"][-2:] for p in g["plats"]}
    pool = [p for p in plats if p not in recent] or plats
    random.shuffle(pool)
    return pool[:n]


def pick3(st, forcer=""):
    fam = {k: v for k, v in json.load(open(FAMILLES, encoding="utf-8")).items() if not k.startswith("_")}
    if forcer and forcer in fam:
        k = forcer
    else:
        recent = [g.get("famille") for g in st["grilles"][-4:]]
        pool = [k for k in fam if k not in recent] or list(fam)
        k = random.choice(pool)
    plats = list(fam[k]["plats"])[:9]
    if not fam[k].get("ordre_fixe"):
        random.shuffle(plats)
    P.GARN = fam[k].get("garnitures", {})
    return k, fam[k]["contenant"], plats


def prompt3(dish, contenant):
    garn = getattr(P, "GARN", {}).get(dish, "with a pretty topping that matches the dish")
    return (f"Bright food photo shot from slightly above at a 30 degree angle: {dish} in {contenant}, {garn}, "
            "fresh and uncooked looking, the bowl centered and filling most of the frame, "
            "sitting on a white marble kitchen counter, clean bright white background, soft bright daylight, "
            "appetizing, realistic, sharp focus. No text, no letters, no watermark, no logo, no people, no hands")


FOND3 = ("Bright white marble kitchen counter seen from the front, small soft purple and lilac flowers with green "
         "leaves softly blurred only in the far top left and far top right corners, a few fresh strawberries, mint leaves, lemon slices "
         "and caramel cubes scattered near the bottom edges, the center of the image empty white marble, "
         "bright airy soft daylight, pastel. No text, no letters, no watermark, no logo, no bowls in the center")


def prochain_creneau(heure, deja):
    """Prochaine fois a <heure>:00 (Toronto) au moins 90 min plus tard, en UTC. None si deja programme."""
    now = datetime.datetime.now(P.TZ)
    slot = now.replace(hour=int(heure), minute=0, second=0, microsecond=0)
    if slot < now + datetime.timedelta(minutes=90):
        slot += datetime.timedelta(days=1)
    slot = slot.astimezone(datetime.timezone.utc)
    return None if slot.strftime("%Y-%m-%d %H:%M") in deja else slot


def prompt(dish):
    return (f"Close-up food photo taken at home with a phone, shot from slightly above at a 30 degree angle: "
            f"a generous plate of {dish}, golden, juicy and appetizing, real homemade texture. "
            "Warm natural daylight from a kitchen window, plain wooden kitchen table softly blurred behind, "
            "the food fills the frame and is perfectly sharp. "
            "No decorations, no props, no candles, no flowers, no second plate. "
            "No text, no letters, no watermark, no logo, no people, no hands")


def cover(im, w, h):
    k = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * k + 1), int(im.height * k + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def rounded(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = im.convert("RGBA")
    out.putalpha(m)
    return out


def fit_font(text, name, size, maxw):
    f = font(name, size)
    while f.getlength(text) > maxw and size > 20:
        size -= 2
        f = font(name, size)
    return f


def build(photos, plats, dst):
    # fond : la 1re photo tres floue, rechauffee
    bg = cover(Image.open(photos[0]).convert("RGB"), W, H).filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (120, 70, 30)), 0.45)
    img = bg.convert("RGBA")
    d = ImageDraw.Draw(img)
    # titre
    tf = fit_font(TITRE, "Anton-Regular.ttf", 104, 900)
    tw = tf.getlength(TITRE)
    box = (60, 34, 1020, 206)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((box[0] + 6, box[1] + 10, box[2] + 6, box[3] + 10), 30, fill=(0, 0, 0, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d.rounded_rectangle(box, 30, fill=CREAM + (255,))
    d.text((W / 2 - tw / 2, 52), TITRE, font=tf, fill=BROWN)
    d.line((300, 186, 780, 186), fill=(176, 120, 70), width=5)
    # 8 photos
    mx, gx, top, gy = 48, 24, 236, 22
    tw_, th_ = (W - 2 * mx - gx) // 2, (H - top - 26 - 3 * gy) // 4
    lf_name = "Poppins-SemiBold.ttf"
    for i, (path, dish) in enumerate(zip(photos, plats)):
        col, row = i % 2, i // 2
        x, y = mx + col * (tw_ + gx), top + row * (th_ + gy)
        frame = Image.new("RGBA", (tw_, th_), CREAM + (255,))
        ph = rounded(cover(Image.open(path).convert("RGB"), tw_ - 12, th_ - 12), 16)
        frame.alpha_composite(ph, (6, 6))
        frame = rounded(frame, 22)
        s2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(s2).rounded_rectangle((x + 4, y + 8, x + tw_ + 4, y + th_ + 8), 22, fill=(0, 0, 0, 80))
        img.alpha_composite(s2.filter(ImageFilter.GaussianBlur(6)))
        img.alpha_composite(frame, (x, y))
        label = f"{i + 1}. {dish}"
        lf = fit_font(label, lf_name, 34, tw_ - 70)
        lw = lf.getlength(label)
        cx, by = x + tw_ / 2, y + th_ - 14
        chip = (cx - lw / 2 - 22, by - 54, cx + lw / 2 + 22, by)
        d.rounded_rectangle((chip[0] + 3, chip[1] + 4, chip[2] + 3, chip[3] + 4), 16, fill=(0, 0, 0, 70))
        d.rounded_rectangle(chip, 16, fill=CREAM + (255,))
        d.text((cx - lw / 2, by - 49), label, font=lf, fill=INK)
    img.convert("RGB").save(dst, quality=92)


VIOLET, VIOLET_F, LILAS, ENCRE3 = (128, 70, 196), (74, 34, 128), (214, 190, 245), (52, 24, 92)


def vfont(name, size, poids="Bold"):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    try:
        f.set_variation_by_name(poids)
    except Exception:  # noqa: BLE001
        pass
    return f


def coeur(d, cx, cy, r, couleur):
    d.ellipse((cx - r, cy - r * 0.9, cx, cy + r * 0.1), fill=couleur)
    d.ellipse((cx, cy - r * 0.9, cx + r, cy + r * 0.1), fill=couleur)
    d.polygon([(cx - r * 0.97, cy - r * 0.25), (cx + r * 0.97, cy - r * 0.25), (cx, cy + r)], fill=couleur)


def marbre():
    """Fond de marbre blanc fait ici, si l'image de fond IA manque."""
    import numpy as np
    rng = np.random.default_rng(7)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.zeros((H, W), np.float32)
    for _ in range(6):
        a, b, c = rng.uniform(0.004, 0.012), rng.uniform(0, 6.3), rng.uniform(0.002, 0.008)
        v += np.sin(x * a + y * c + b + 3 * np.sin(y * 0.006 + b))
    veines = np.clip(1 - np.abs(v) * 0.9, 0, 1) ** 10 * 16
    base = 246 - veines
    arr = np.stack([base, base, base + 2], -1).clip(0, 255).astype("uint8")
    return Image.fromarray(arr, "RGB").filter(ImageFilter.GaussianBlur(1.2))


def fondu(im, w, h):
    """La photo du bol, aux bords qui se fondent dans le marbre."""
    ph = cover(im.convert("RGB"), w, h).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((14, 14, w - 15, h - 15), 40, fill=255)
    ph.putalpha(m.filter(ImageFilter.GaussianBlur(12)))
    return ph


def ruban(img, box, texte):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    hh = y1 - y0
    # bouts du ruban, plies derriere
    for sens in (-1, 1):
        bx = x0 - 40 if sens < 0 else x1 + 40
        ex = x0 + 10 if sens < 0 else x1 - 10
        pts = [(ex, y0 + 18), (bx, y0 + 18), (bx + 26 * -sens, y0 + 18 + (hh - 18) / 2), (bx, y1 + 10), (ex, y1 + 10)]
        d.polygon(pts, fill=VIOLET_F)
    d.rounded_rectangle(box, 26, fill=VIOLET)
    d.rounded_rectangle((x0 + 8, y0 + 8, x1 - 8, y1 - 8), 20, outline=(196, 160, 240), width=3)
    tf = vfont("Fredoka.ttf", 84, "Bold")
    while tf.getlength(texte) > (x1 - x0) - 60:
        tf = vfont("Fredoka.ttf", tf.size - 4, "Bold")
    bb = d.textbbox((0, 0), texte, font=tf)
    tx = (x0 + x1) / 2 - (bb[2] - bb[0]) / 2 - bb[0]
    ty = (y0 + y1) / 2 - (bb[1] + bb[3]) / 2
    d.text((tx, ty), texte, font=tf, fill=(255, 255, 255), stroke_width=5, stroke_fill=VIOLET_F)


def etiquette(d, cx, y, texte, maxw):
    """Pastille lilas avec le numero et le nom, sur 1 ou 2 lignes."""
    f = vfont("Baloo2.ttf", 30, "Bold")
    mots, lignes = texte.split(), []
    if f.getlength(texte) <= maxw - 30:
        lignes = [texte]
    else:
        best = None
        for i in range(1, len(mots)):
            a, b = " ".join(mots[:i]), " ".join(mots[i:])
            w = max(f.getlength(a), f.getlength(b))
            if best is None or w < best[0]:
                best = (w, [a, b])
        lignes = best[1]
        while max(f.getlength(x) for x in lignes) > maxw - 30 and f.size > 20:
            f = vfont("Baloo2.ttf", f.size - 2, "Bold")
    lh = f.size * 0.95
    lw = max(f.getlength(x) for x in lignes)
    hh = lh * len(lignes) + 16
    box = (cx - lw / 2 - 18, y, cx + lw / 2 + 18, y + hh)
    d.rounded_rectangle((box[0] + 2, box[1] + 4, box[2] + 2, box[3] + 4), 22, fill=(90, 50, 140, 70))
    d.rounded_rectangle(box, 22, fill=LILAS + (255,))
    for i, ln in enumerate(lignes):
        d.text((cx - f.getlength(ln) / 2, y + 6 + i * lh), ln, font=f, fill=ENCRE3)
    return box[3]


def build3(photos, plats, dst, fond=None):
    try:
        bg = cover(Image.open(fond).convert("RGB"), W, H) if fond else marbre()
    except Exception:  # noqa: BLE001
        bg = marbre()
    img = bg.convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # titre en ruban, sous-titre en lettres attachees entre deux traits et deux coeurs
    ruban(img, (170, 22, 910, 136), TITRE3)
    sf = vfont("DancingScript.ttf", 58, "Bold")
    sw = sf.getlength(SOUS3)
    sy = 150
    d.text((W / 2 - sw / 2, sy), SOUS3, font=sf, fill=VIOLET_F, stroke_width=4, stroke_fill=(255, 255, 255))
    my = sy + 40
    for sens in (-1, 1):
        xa = W / 2 + sens * (sw / 2 + 18)
        coeur(d, xa + sens * 22, my - 4, 14, VIOLET)
        d.line((xa + sens * 46, my, xa + sens * 46 + sens * 50, my), fill=VIOLET_F, width=4)
    # 9 bols, 3 x 3
    mx, gx, top, gy = 26, 14, 250, 8
    cw = (W - 2 * mx - 2 * gx) // 3
    ch = (H - top - 64 - 2 * gy) // 3
    for i, (path, dish) in enumerate(zip(photos, plats)):
        col, row = i % 3, i // 3
        x, y = mx + col * (cw + gx), top + row * (ch + gy)
        ph = fondu(Image.open(path), cw, ch - 30)
        img.alpha_composite(ph, (x, y + 30))
        etiquette(d, x + cw / 2, y, f"{i + 1}. {dish}", cw - 8)
    # signature en bas
    ff = vfont("Baloo2.ttf", 40, "Bold")
    t = "Anna Recipes"
    tw = ff.getlength(t)
    fy = H - 56
    d.text((W / 2 - tw / 2, fy - 6), t, font=ff, fill=VIOLET_F)
    for sens in (-1, 1):
        xa = W / 2 + sens * (tw / 2 + 26)
        coeur(d, xa, fy + 20, 13, VIOLET)
        d.line((xa + sens * 26, fy + 20, xa + sens * 200, fy + 20), fill=VIOLET_F, width=3)
    img.convert("RGB").save(dst, quality=92)


def caption3(plats, famille):
    lines = "\n".join(f"{i + 1}. {p}" for i, p in enumerate(plats))
    tag = "#" + "".join(ch for ch in famille.lower() if ch.isalnum())
    return (f"Pick three items! 💜 Which three would you choose?\n\n{lines}\n\n"
            f"#annarecipes {tag} #homemade #recipes #dessertlover")


def caption(plats):
    lines = "\n".join(f"{i + 1}. {p}" for i, p in enumerate(plats))
    return (f"Which one would you skip? 🤔\n\n{lines}\n\n"
            "And which one would you never give up? Tell us below 👇\n\n"
            "#annarecipes #comfortfood #oldfashionedrecipes #homecooking #dinnerideas #recipes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/grille")
    ap.add_argument("--plats", default="")
    ap.add_argument("--quand", default="")
    ap.add_argument("--image", default="", help="grille deja faite a publier telle quelle (avec --plats)")
    ap.add_argument("--style", default="", help="skip ou pick3 (sinon config grille_style)")
    ap.add_argument("--auto", action="store_true", help="prochain creneau grille_heure_local, sauf s'il est pris")
    ap.add_argument("--famille", default="", help="pick3 : famille de recettes/grille_familles.json (ex. Puddings)")
    a = ap.parse_args()
    dry = os.environ.get("DRY_RUN", "true") == "true"
    os.makedirs(a.out, exist_ok=True)
    st = load_state()
    token = os.environ.get("POLLINATIONS_TOKEN")
    cfg = json.load(open(P.CONFIG, encoding="utf-8"))
    style = a.style or cfg.get("grille_style", "skip")
    auto_slot = None
    if a.auto:
        auto_slot = prochain_creneau(cfg.get("grille_heure_local", 19), {g.get("date") for g in st["grilles"]})
        if not auto_slot:
            P.log("Grille deja programmee pour le prochain creneau : rien a faire.")
            return
    famille, contenant = "", ""
    if style == "pick3":
        n = 9
        plats = [p.strip() for p in a.plats.split(",") if p.strip()][:9]
        if plats:
            famille, contenant = (a.famille or "favorites"), "a white ceramic plate"
        else:
            famille, contenant, plats = pick3(st, a.famille)
        P.log(f"Pick Three : {famille} ({contenant})")
    else:
        n = 8
        plats = [p.strip() for p in a.plats.split(",") if p.strip()][:8] or pick(st)
    if len(plats) < n:
        sys.exit(f"Il faut {n} plats.")
    model = cfg.get("photo_model", "flux")
    seed = random.randint(1, 10 ** 6)
    photos = []
    for i, dish in enumerate([] if a.image else plats):
        path = os.path.join(a.out, f"plat{i + 1}.jpg")
        P.log(f"Photo {i + 1}/{n} : {dish}")
        pr = prompt3(dish, contenant) if style == "pick3" else prompt(dish)
        ok = P.fetch_photo(pr, path, token, model, seed=seed if style == "pick3" else None)
        if not ok and model != "flux":
            ok = P.fetch_photo(pr, path, token, "flux")
        if not ok:
            sys.exit(f"Photo impossible pour {dish}.")
        photos.append(path)
    fond = None
    if style == "pick3" and not a.image:
        fond = os.path.join(a.out, "fond.jpg")
        P.log("Fond : marbre et fleurs")
        if not P.fetch_photo(FOND3, fond, token, model, size=(1024, 1280), seed=seed):
            fond = None
    dst = os.path.join(a.out, "grille.jpg")
    if a.image:
        Image.open(os.path.join(ROOT, a.image)).convert("RGB").save(dst, quality=92)
    elif style == "pick3":
        build3(photos, plats, dst, fond)
    else:
        build(photos, plats, dst)
    text = caption3(plats, famille) if style == "pick3" else caption(plats)
    P.log(text)
    if dry:
        os.makedirs(os.path.join(HERE, "apercu"), exist_ok=True)
        Image.open(dst).save(os.path.join(HERE, "apercu", "grille-test.jpg"), quality=88)
        cid = P.C.chat_id()
        if cid:
            with open(dst, "rb") as fh:
                P.C.tg("sendPhoto", data={"chat_id": cid, "caption": ("TEST grille Anna (pas publiee)\n\n" + text)[:1000]},
                       files={"photo": fh})
        return
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        sys.exit("Il manque le secret ZERNIO_API_KEY.")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    account = P.facebook_account(headers, cfg)
    if auto_slot:
        slot = auto_slot
    elif a.quand:
        slot = datetime.datetime.strptime(a.quand, "%Y-%m-%d %H:%M").replace(tzinfo=P.TZ)
    else:
        slot = datetime.datetime.now(P.TZ) + datetime.timedelta(minutes=3)
    slot = slot.astimezone(datetime.timezone.utc)
    if slot.strftime("%Y-%m-%d %H:%M") in {g.get("date") for g in st["grilles"]}:
        sys.exit("Une grille est deja programmee a cette heure : rien de publie.")
    titre = TITRE3 if style == "pick3" else TITRE
    pid = P.schedule(headers, account, dst, text, {"title": f"{titre}: {famille}" if famille else titre}, slot)
    st["grilles"].append({"date": slot.strftime("%Y-%m-%d %H:%M"), "style": style, "famille": famille,
                          "plats": plats, "zernio_post_id": pid})
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)
    P.C.say(f"Grille Anna programmee : {slot.astimezone(P.TZ).strftime('%d %b %H:%M')}\n" + ", ".join(plats))


if __name__ == "__main__":
    main()
