#!/usr/bin/env python3
"""
Anna Recipes : une recette en photo chaque heure, 100 % automatique et gratuit.

A chaque passage (toutes les 6 heures), pour chacune des prochaines heures pas encore prises :
  1. prend la prochaine idee de recettes/photo_ideas.txt
  2. fait ecrire la recette par l'IA texte gratuite de Pollinations (sinon : bibliotheque recipes.json)
  3. fait une photo « wow » d'apres le nom de la recette (IA image gratuite de Pollinations)
  4. ajoute le titre sur la photo, ecrit le texte (ingredients, etapes, hashtags)
  5. programme la publication dans Zernio a l'heure pile (Facebook, page Anna Recipes)
Puis t'envoie un resume sur Telegram.

Usage : python recettes/photos.py --hours 7 --out build/photos
Variables : ZERNIO_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, POLLINATIONS_TOKEN (optionnels), DRY_RUN
"""
import argparse
import datetime
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
from urllib.parse import quote
from zoneinfo import ZoneInfo

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "robot"))
import anna_ai as A  # noqa: E402  polices, couleurs, textes
import clips as C  # noqa: E402  Telegram
sys.path.append(os.path.join(ROOT, "maison"))
import pinterest as PIN  # noqa: E402  Pinterest via Zernio (meme outil que Cozy)
from pin_texte import pin_texte  # noqa: E402  description Pinterest courte et lisible

STATE = os.path.join(ROOT, "state", "photos.json")
IDEAS = os.path.join(HERE, "photo_ideas.txt")
IDEAS_THEME = os.path.join(HERE, "photo_ideas_{}.txt")
LIB = os.path.join(HERE, "recipes.json")
CONFIG = os.path.join(HERE, "config.json")
API = "https://zernio.com/api/v1"
TZ = ZoneInfo("America/Toronto")
PW, PH = 1080, 1350          # format portrait 4:5, le meilleur pour le fil Facebook
GEN_W, GEN_H = 672, 840      # taille demandee a Pollinations (limite du niveau gratuit)
GAP = float(os.environ.get("POLLI_GAP") or 16)
_last_call = [0.0]


CLEAN = True  # style gros plan sans titre sur la photo (config "photo_style": "closeup" ou "titre")
BAND = False  # style « bande » : titre en gros dans une bande sombre en haut (config "photo_style": "bande")
CONSEILS = []  # conseils photo de Zak (config "photo_conseils"), ajoutes a chaque photo
BAND_COLOR = (44, 29, 22)


def log(msg):
    print(msg, flush=True)


def throttle():
    wait = GAP - (time.time() - _last_call[0])
    if wait > 0:
        time.sleep(wait)
    _last_call[0] = time.time()


def load_state():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    return {"next_idea": 0, "scheduled": {}}


def save_state(st):
    # on garde 14 jours d'historique
    cutoff = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=14)).isoformat()
    st["scheduled"] = {k: v for k, v in st["scheduled"].items() if k >= cutoff[:13]}
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)


def active_theme(cfg):
    """Theme du moment (ex. Noel jusqu'au 26 decembre), sinon None."""
    th = cfg.get("theme") or {}
    if th.get("name") and datetime.date.today().isoformat() < th.get("until", "9999"):
        return th
    return None


def ideas(theme=None):
    path = IDEAS_THEME.format(theme["name"]) if theme else IDEAS
    if not os.path.exists(path):
        path = IDEAS
    with open(path, encoding="utf-8") as fh:
        return [x.strip() for x in fh if x.strip() and not x.startswith("#")]


def fits_theme(title, theme):
    t = (title or "").lower()
    return any(w in t for w in theme.get("words", []))


# ---------------------------------------------------------------- la recette (texte)

def clean_recipe(d, name):
    if not isinstance(d, dict):
        return None
    ing = [str(x).strip(" -•") for x in d.get("ingredients", []) if str(x).strip()]
    steps = [re.sub(r"^\d+[.)]\s*", "", str(x)).strip() for x in d.get("steps", []) if str(x).strip()]
    if len(ing) < 3 or len(steps) < 2:
        return None
    title = re.sub(r"[\U0001F000-\U0001FFFF]", "", str(d.get("title") or name))
    title = re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip(" -:|")[:60] or name  # pas de (parentheses)
    return {"title": title, "hook": str(d.get("hook") or "").upper()[:20], "time": str(d.get("time") or "").upper()[:12],
            "ingredients": ing[:10], "steps": steps[:7], "question": question(d.get("question")),
            "photo": str(d.get("photo") or "").strip()[:400], "source": "ia"}


def question(q):
    """Une vraie question pour les lecteurs (pas d'appat du genre « commente OUI »)."""
    q = re.sub(r"[\U0001F000-\U0001FFFF]", "", str(q or "")).strip()
    if not q.endswith("?") or len(q) > 110 or re.search(r"\b(comment|type|share|tag|like)\b.*\b(if|yes|below|friend)\b", q, re.I):
        return ""
    return q


def llm_recipe(name, token, theme=None):
    system = ("You write recipes for 'Anna Recipes', a Facebook page of easy, quick and delicious home recipes "
              "for families in the US and Canada. Reply with JSON only.")
    extra = ("It is the Christmas season: make it a festive Christmas holiday recipe, perfect for "
             "Christmas parties, Christmas morning or holiday baking.\n") if theme else ""
    user = (f"Write an easy, foolproof recipe for: {name}.\n{extra}"
            "Return a JSON object with these keys:\n"
            "title: short catchy recipe title, max 45 characters, no emoji, no parentheses\n"
            "hook: 1 to 3 words that make people stop scrolling, like EASY, 5-INGREDIENT, NO-BAKE, ONE-PAN, 20-MINUTE\n"
            "time: total time like 25 MIN or 1 HR\n"
            "ingredients: list of 4 to 9 short ingredient lines with US measures\n"
            "steps: list of 3 to 6 short, clear steps\n"
            "question: one short, genuine question to readers about how THEY make or serve this dish, "
            "max 14 words, ends with ?, e.g. 'Do you make yours with ricotta or cottage cheese?' "
            "Never 'comment YES', 'type', 'share' or 'tag a friend'\n"
            "photo: one short sentence describing only the food itself as it really looks when made at home "
            "(shape, colors, texture, topping), no garnish, no decorations, no setting")
    headers = {"Content-Type": "application/json"}
    url = "https://text.pollinations.ai/openai"
    if token:  # compte gratuit Pollinations : nouvelle adresse, plus fiable
        headers["Authorization"] = f"Bearer {token}"
        url = "https://gen.pollinations.ai/v1/chat/completions"
    for attempt in range(3):
        throttle()
        try:
            r = requests.post(url, headers=headers, timeout=120, json={
                "model": "openai", "seed": random.randint(1, 10 ** 6),
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                "response_format": {"type": "json_object"}})
            if r.ok:
                txt = r.json()["choices"][0]["message"]["content"]
                txt = txt[txt.find("{"): txt.rfind("}") + 1]
                rec = clean_recipe(json.loads(txt), name)
                if rec:
                    return rec
                log(f"  texte IA, essai {attempt + 1} : recette incomplete")
            else:
                log(f"  texte IA, essai {attempt + 1} : reponse {r.status_code}")
                if r.status_code in (401, 402, 403):
                    return None  # quota du niveau gratuit atteint : on passe a la bibliotheque
        except Exception as e:
            log(f"  texte IA, essai {attempt + 1} : {e}")
        time.sleep(10 * (attempt + 1))
    return None


def library_recipe(used, theme=None):
    with open(LIB, encoding="utf-8") as fh:
        lib = json.load(fh)["recipes"]
    random.shuffle(lib)
    want = theme["name"] if theme else None
    lib.sort(key=lambda r: (want is not None and r.get("season") != want, used.count(A.title(r["name"]))))
    r = lib[0]
    return {"title": A.title(r["name"]), "hook": r.get("hook", ""), "time": r.get("time", ""),
            "ingredients": [A.sentence(i["label"]) for i in r["ingredients"]],
            "steps": [s.get("desc") or A.sentence(s["text"]) for s in r["steps"]],
            "photo": "", "source": "bibliotheque", "season": r.get("season", "any")}


# ---------------------------------------------------------------- la photo

# Forme des portions : toutes pareilles sur la photo (tout rond ou tout carre, jamais melange).
# L'ordre compte : le premier groupe qui matche le titre gagne (ex. « cheesecake bars » = carre).
SHAPES = [
    (r"\bbars?\b|brownie|blondie|fudge|\bsquares?\b|sheet cake|slab|poke cake|dump cake|casserole|lasagna",
     "square piece", "square pieces", "square, cut from the same pan with straight sides", "bite"),
    (r"cupcake|muffin|cookie|crinkle|snickerdoodle|macaron|truffle|\bballs?\b|\bbites\b|donut|doughnut|pancake|"
     r"cinnamon rolls?|biscuit|whoopie|thumbprint|tartlet",
     "round individual {t}", "round individual {t}", "round, individual, all the same size", "bite"),
    (r"yule log|cake roll|swiss roll|roulade|\blog\b",
     "round spiral slice", "round spiral slices", "round slices showing the spiral", "bite"),
    (r"cheesecake|\bpie\b|\btart\b|quiche|galette|pizza|scone|layer cake|bundt",
     "triangle slice", "triangle slices", "triangle wedges cut from the same round", "bite"),
    (r"\bbread\b|\bloaf\b",
     "thick slice", "thick slices", "thick rectangular slices cut from the same loaf", "bite"),
    (r"\bcake\b",  # gateau sans precision : carres coupes dans le meme moule
     "square piece", "square pieces", "square, cut from the same pan with straight sides", "bite"),
    (r"soup|stew|chili|pudding|trifle|\bdip\b|salad|oatmeal|parfait",
     "bowl", "bowls", "the same bowl, same size", "spoon"),
    (r"punch|cocoa|hot chocolate|latte|eggnog|cider|smoothie|lemonade|drink|cocktail|mocktail|milkshake|\bshake\b|"
     r"\btea\b|coffee|spritzer|sangria|mocha|\bwine\b|mulled|toddy|wassail|\bchai\b|mimosa|margarita|martini|bellini|"
     r"frappe|spritz|nog\b",
     "glass", "glasses", "the same glass, same size, same garnish", "glass"),
]


def serving(rec):
    """Comment montrer une portion de cette recette, pour que toutes les portions se ressemblent."""
    t = rec["title"].lower()
    for pat, one, more, shape, how in SHAPES:
        m = re.search(pat, t)
        if m:
            word = m.group(0).strip()
            word = word if word.endswith("s") else word + "s"
            return one.format(t=word[:-1]), more.format(t=word), shape, how
    return "square piece", "square pieces", "square, all the same size", "bite"


def photo_prompt(rec, theme=None, inspired=False):
    """Gros plan maison facon The Cuisine Mile : UNE portion qui remplit la photo, au cellulaire, sans deco."""
    look = rec.get("photo") or f"{rec['title'].lower()}"
    one, more, shape, how = serving(rec)
    if how == "bite":
        inside = "" if shape.startswith("round, individual") else "the cut side facing the camera showing the inside layers, "
        food = (f"one generous {one} of {rec['title']} on a plain white plate, {inside}{look}, "
                "a fork resting on the plate, a few crumbs on the plate")
    elif how == "spoon":
        food = f"one bowl of {rec['title']}, a spoon in it, {look}"
    else:
        food = f"one glass of {rec['title']}, {look}"
    tips = (". ".join(CONSEILS) + ". ") if CONSEILS else ""
    return (f"Close-up food photo taken at home with a phone, shot from slightly above at a 30 degree angle: {food}. "
            "The food fills most of the frame and is perfectly sharp. "
            "Glossy sauce or topping dripping down the sides only if this recipe has one. "
            "Real texture you can almost taste: moist crumb, creamy layers, crumbs. "
            "Soft natural daylight from a kitchen window, plain kitchen counter softly blurred behind, "
            f"nothing else in the frame. {tips}"
            "No decorations, no props, no Christmas decorations, no pine branches, no cinnamon sticks, "
            "no fairy lights, no candles, no flowers, no second plate. "
            "No text, no letters, no watermark, no logo, no people, no hands")


SWEET = (r"cake|cookie|cupcake|brownie|blondie|fudge|\bpie\b|cheesecake|\bbars?\b|muffin|donut|doughnut|truffle|bark|"
         r"toffee|candy|sweet|chocolate|caramel|ice cream|buttercream|pudding|trifle|cocoa|\btart|macaron|crinkle|"
         r"snickerdoodle|cinnamon roll|yule log|biscotti|shortbread|meringue|pavlova|eggnog|peppermint|gingerbread|"
         r"sugar|frosting|glaze|dessert")


def glam_prompt(rec, theme=None):
    """Style « vitrine » facon Simple Dessert Recipes : plat complet, parfait, colore, decore, qui fait « wow »."""
    title = rec["title"]
    one, more, shape, how = serving(rec)
    sweet = bool(re.search(SWEET, title.lower()))
    xmas = bool(theme and theme.get("name") == "christmas")
    if sweet and shape.startswith("round, individual"):
        deco = ("each one decorated a little differently but matching as a set: piped buttercream swirls"
                + (" in festive red, green and cream colors, " if xmas else ", ")
                + ("holly leaves and red berries, little bows, gold sprinkles, sugar snowflakes, a tiny gingerbread man, "
                   if xmas else "fresh berries, chocolate curls, colorful sprinkles, glossy drizzle, ")
                + "all made of edible decorations")
    elif sweet and how in ("spoon", "glass"):
        deco = ("topped with a swirl of whipped cream, "
                + ("crushed candy cane, a cinnamon stick and gold sprinkles" if xmas else "chocolate shavings and fresh berries"))
    elif sweet:
        deco = ("beautifully decorated on top: piped swirls, "
                + ("sugared cranberries, rosemary sprigs like little trees, white chocolate snowflakes, gold sprinkles"
                   if xmas else "fresh berries, chocolate curls, a glossy drizzle"))
    else:
        deco = ("generously garnished: fresh herbs, glossy sauce, golden crispy edges"
                + (", served on a festive holiday table" if xmas else ""))
    if shape.startswith("round, individual"):
        items = title if title.lower().endswith("s") else f"{more} of {title}"
        food = f"a white rectangular serving tray with a thin gold rim holding twelve {items} in neat rows of three, all the same size, {deco}"
    elif how == "spoon":
        food = f"a large bowl of {title} with a ladle, two full serving bowls beside it, {deco}"
    elif how == "glass":
        food = f"three glasses of {title} on a small tray, all the same, {deco}"
    elif "triangle" in one:
        food = f"a whole {title} on a white cake stand with one slice cut and pulled out, {deco}"
    elif "slice" in one:
        food = f"a whole {title} on a wooden board with a few slices cut, {deco}"
    else:
        food = (f"a full baking dish of {title} cut into neat {more}, one piece lifted out on a server "
                f"showing the layers, {deco}")
    props = ("a cozy holiday kitchen softly blurred behind with a hint of warm string lights"
             if xmas else "a bright cozy kitchen softly blurred behind")
    return (f"Professional styled food photography for a recipe blog, photographed from a 45 degree angle above: {food}. "
            "Vibrant saturated colors, glossy and perfect, every piece flawless, ultra detailed real textures, "
            f"bright soft natural light, {props}. Mouth-watering, the kind of photo that makes people say wow. "
            "Only ingredients that are in this recipe. No people, no hands, no text, no letters, no watermark, no logo")

# La photo d'inspiration est une mini cheesecake ronde : le modele copie sa forme pour la portion de devant.
# On ne s'en sert donc que pour les desserts qui ont deja cette forme, sinon : texte seul.
INSPI_FORME = r"cupcake|muffin|tartlet|mini cheesecake|cheesecake cup|cheesecake bite|mini pie"


def inspiration_ok(rec):
    return bool(re.search(INSPI_FORME, rec["title"].lower()))


INSPI_DIR = os.path.join(HERE, "inspiration")
_INSPI = {}


def inspiration_url():
    """Pige une photo d'inspiration au hasard (recettes/inspiration/) et la met en ligne pour le modele."""
    key = os.environ.get("ZERNIO_API_KEY")
    files = sorted(f for f in os.listdir(INSPI_DIR) if f.lower().endswith((".jpg", ".jpeg", ".png"))) \
        if os.path.isdir(INSPI_DIR) else []
    if not files or not key:
        return None
    name = random.choice(files)
    if name not in _INSPI:
        path = os.path.join(INSPI_DIR, name)
        ctype = "image/png" if name.lower().endswith(".png") else "image/jpeg"
        try:
            h = {"Authorization": f"Bearer {key}"}
            p = requests.post(f"{API}/media/presign", headers=h, timeout=60,
                              json={"filename": f"anna-inspiration-{int(time.time())}-{name}", "contentType": ctype,
                                    "size": os.path.getsize(path)})
            p.raise_for_status()
            p = p.json()
            with open(path, "rb") as fh:
                requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": ctype}, timeout=300).raise_for_status()
            _INSPI[name] = p["publicUrl"]
        except Exception as e:
            log(f"  photo d'inspiration {name} pas en ligne : {e}")
            return None
    log(f"  inspiration : {name}")
    return _INSPI[name]


def fetch_photo(prompt, path, token, model="flux", ref=None, size=None, seed=None):
    w, h = size or ((1024, 1280) if token else (GEN_W, GEN_H))  # compte gratuit : photo plus grande et plus nette
    q = (f"width={w}&height={h}&seed={seed or random.randint(1, 10 ** 6)}&model={quote(model, safe='')}"
         "&nologo=true&private=true&enhance=false")
    if ref:
        q += f"&image={quote(ref, safe='')}"
    headers = {"User-Agent": "anna-recipes-robot/1.0"}
    if token:  # compte gratuit Pollinations : nouvelle adresse, sans filigrane
        headers["Authorization"] = f"Bearer {token}"
        url = f"https://gen.pollinations.ai/image/{quote(prompt, safe='')}?{q}"
    else:
        url = f"https://image.pollinations.ai/prompt/{quote(prompt, safe='')}?{q}"
    refused = 0
    for attempt in range(4):
        throttle()
        try:
            r = requests.get(url, headers=headers, timeout=240)
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image") and len(r.content) > 15000:
                with open(path, "wb") as fh:
                    fh.write(r.content)
                Image.open(path).verify()
                return True
            log(f"  photo, essai {attempt + 1} : reponse {r.status_code}")
            if r.status_code in (401, 402, 403):
                refused += 1
                if refused >= 2:
                    return False  # quota atteint : inutile d'insister
        except Exception as e:
            log(f"  photo, essai {attempt + 1} : {e}")
        time.sleep(20 * (attempt + 1))
    return False


def compose_band(src, dst, rec, watermark):
    """Style des grosses pages de patisserie : bande sombre en haut avec le titre, la photo dessous."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if watermark:
        h = int(h * 0.93)
    title = re.sub(r"[^\w\s'&-]", "", rec["title"]).strip().upper()
    f, size, lines = A.fit(title, A.SEMI, [70, 64, 58, 52], PW - 100, 2)
    band_h = 60 + int(size * 1.12) * len(lines) + 34
    ph = PH - band_h
    nw, nh = (int(h * PW / ph), h) if w * ph > h * PW else (w, int(w * ph / PW))
    x0, y0 = (w - nw) // 2, max(0, (h - nh) // 2)
    photo = im.crop((x0, y0, x0 + nw, y0 + nh)).resize((PW, ph), Image.LANCZOS)
    photo = photo.filter(ImageFilter.UnsharpMask(radius=2.0, percent=60, threshold=2))
    photo = ImageEnhance.Color(photo).enhance(1.05)
    out = Image.new("RGB", (PW, PH), BAND_COLOR)
    out.paste(photo, (0, band_h))
    d = ImageDraw.Draw(out)
    y = 48
    for ln in lines:
        d.text((PW // 2, y), ln, font=f, fill=(255, 255, 255), anchor="ma")
        y += int(size * 1.12)
    L = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    fb = A.font(A.MED, 20)
    text = "ANNA RECIPES"
    tw = A.tracked_len(text, fb, 5)
    dl = ImageDraw.Draw(L)
    dl.rounded_rectangle((PW - tw - 60, PH - 74, PW - 30, PH - 34), 20, fill=(0, 0, 0, 90))
    A.tracked(dl, PW - tw - 45, PH - 47, text, fb, (255, 255, 255, 220), 5)
    out = out.convert("RGBA")
    out.alpha_composite(L)
    out.convert("RGB").save(dst, quality=92)


def compose(src, dst, rec, watermark, style=None):
    if BAND and style != "glam":
        return compose_band(src, dst, rec, watermark)
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if watermark:  # le niveau gratuit peut mettre un petit logo en bas : on coupe le bas
        h = int(h * 0.93)
    nw, nh = (int(h * 4 / 5), h) if w * 5 > h * 4 else (w, int(w * 5 / 4))
    x0 = (w - nw) // 2
    im = im.crop((x0, 0, x0 + nw, nh)).resize((PW, PH), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.0, percent=70, threshold=2))
    im = ImageEnhance.Contrast(im).enhance(1.05)
    im = ImageEnhance.Color(im).enhance(1.07).convert("RGBA")

    acc = A.ACCENT.get(rec.get("season", "any"), A.ACCENT["any"])
    L = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    if CLEAN or style == "glam":
        # Style gros plan (et style vitrine) : la photo parle toute seule, le titre est dans le texte de la publication
        fb = A.font(A.MED, 20)
        text = "ANNA RECIPES"
        tw = A.tracked_len(text, fb, 5)
        d = ImageDraw.Draw(L)
        d.rounded_rectangle((PW - tw - 60, PH - 74, PW - 30, PH - 34), 20, fill=(0, 0, 0, 90))
        A.tracked(d, PW - tw - 45, PH - 47, text, fb, (255, 255, 255, 220), 5)
        im.alpha_composite(L)
        im.convert("RGB").save(dst, quality=92)
        return
    # degrade sombre en bas pour lire le titre
    grad = Image.new("L", (1, PH), 0)
    for y in range(PH):
        t = max(0.0, (y - PH * 0.55) / (PH * 0.45))
        grad.putpixel((0, y), int(205 * t ** 1.4))
    L.paste(Image.new("RGBA", (PW, PH), (0, 0, 0, 255)), (0, 0), grad.resize((PW, PH)))
    f, size, lines = A.fit(rec["title"], A.SERIF, [92, 84, 76, 68], PW - 140, 2)
    if len(lines) > 2:
        f, size, lines = A.fit(rec["title"], A.SERIF, [72, 64, 58], PW - 140, 3)
    lh = int(size * 1.06)
    bottom = PH - 70
    base = [bottom - (len(lines) - 1 - i) * lh for i in range(len(lines))]
    A.shadow_text(L, [(70, y, t) for y, t in zip(base, lines)], f, A.WHITE)
    hook, tm = rec.get("hook", ""), rec.get("time", "")
    num = re.findall(r"\d+", tm)
    tag = hook if (num and num[0] in hook) else " · ".join(x for x in (hook, tm) if x)
    if tag:
        A.pill(L, 72, base[0] - int(size * 0.95) - 22, tag, acc)
    fb = A.font(A.MED, 24)
    text = "ANNA RECIPES"
    tw = A.tracked_len(text, fb, 6)
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((PW - tw - 70, 34, PW - 34, 82), 24, fill=(0, 0, 0, 110))
    A.tracked(d, PW - tw - 52, 66, text, fb, (255, 255, 255, 240), 6)
    im.alpha_composite(L)
    im.convert("RGB").save(dst, quality=92)


# ---------------------------------------------------------------- le Reel gros plan (7 s)

RW, RH, RFPS, RDUR = 1080, 1920, 30, 7.0


def make_reel(src, dst, work, watermark):
    """Reel court comme les grosses pages de recettes : la photo gros plan, un zoom lent vers la bouchee, une musique douce."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if watermark:
        h = int(h * 0.93)
    cw = min(w, int(h * 9 / 16))
    x0 = (w - cw) // 2
    im = im.crop((x0, 0, x0 + cw, h))
    big = im.resize((round(RW * 1.18), round(RH * 1.18)), Image.LANCZOS)
    big = big.filter(ImageFilter.UnsharpMask(radius=2.0, percent=60, threshold=2))
    big = ImageEnhance.Color(big).enhance(1.06)
    badge = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    fb = A.font(A.MED, 26)
    text = "ANNA RECIPES"
    tw = A.tracked_len(text, fb, 6)
    d = ImageDraw.Draw(badge)
    d.rounded_rectangle((60, 170, 60 + tw + 44, 222), 26, fill=(0, 0, 0, 95))
    A.tracked(d, 82, 205, text, fb, (255, 255, 255, 225), 6)
    wav = os.path.join(work, "reel_musique.wav")
    A.music(wav, RDUR, random.randint(1, 999))
    silent = dst + ".tmp.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{RW}x{RH}", "-r", str(RFPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                             "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    n = int(RDUR * RFPS)
    for i in range(n):
        t = i / (n - 1)
        e = t * t * (3 - 2 * t)
        z = 1.0 + 0.22 * e                      # zoom lent vers le centre (la bouchee)
        cw2, ch2 = big.width / z, big.height / z
        cx, cy = big.width / 2, big.height * (0.5 - 0.02 * e)
        box = (cx - cw2 / 2, cy - ch2 / 2, cx + cw2 / 2, cy + ch2 / 2)
        fr = big.resize((RW, RH), Image.BILINEAR, box=box).convert("RGBA")
        fr.alpha_composite(badge)
        proc.stdin.write(fr.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("ffmpeg a echoue (images)")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", dst],
                   check=True)
    os.remove(silent)


SLIDE, SWIPE = 2.0, 0.35  # secondes par photo, duree du glissement


def _cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def make_slideshow(imgs, dst, work, head, foot):
    """Reel : 5 photos qui passent (zoom lent + glissement), titre en haut, question en bas, musique."""
    n = len(imgs)
    dur = n * SLIDE
    box_w = 960
    cards, bgs = [], []
    for i, path in enumerate(imgs):
        im = Image.open(path).convert("RGB")
        box_h = round(im.height * box_w / im.width)
        cards.append(im.resize((round(box_w * 1.08), round(box_h * 1.08)), Image.LANCZOS))
        bg = _cover(im, RW, RH).filter(ImageFilter.GaussianBlur(28))
        bgs.append(ImageEnhance.Brightness(bg).enhance(0.45))
    box_h = round(cards[0].height / 1.08)
    top = (RH - box_h) // 2 + 40
    over = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    f, size, lines = A.fit(head, A.SEMI, [76, 68, 60], RW - 120, 2)
    y = max(60, top - 40 - int(size * 1.1) * len(lines))
    for ln in lines:
        A.shadow_text(over, [(RW // 2 - int(f.getlength(ln)) // 2, y + size, ln)], f, (255, 255, 255))
        y += int(size * 1.1)
    f2, s2, l2 = A.fit(foot, A.SEMI, [52, 46, 40], RW - 140, 1)
    A.shadow_text(over, [(RW // 2 - int(f2.getlength(l2[0])) // 2, top + box_h + 40 + s2, l2[0])], f2, (255, 214, 102))
    num_font = A.font(A.SEMI, 54)

    def card_frame(i, t):
        """La photo i, avec un zoom lent selon t (0 a 1)."""
        c = cards[i]
        z = 1.0 + 0.035 * t  # zoom doux : le titre de la bande reste lisible
        cw, ch = c.width / z, c.height / z
        cx, cy = c.width / 2, c.height / 2
        fr = c.resize((box_w, box_h), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
        badge = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        ImageDraw.Draw(badge).ellipse((0, 0, 95, 95), fill=(176, 38, 44, 235))
        ImageDraw.Draw(badge).text((48, 50), str(i + 1), font=num_font, fill=(255, 255, 255), anchor="mm")
        fr = fr.convert("RGBA")
        fr.alpha_composite(badge, (24, box_h - 120))
        return fr

    wav = os.path.join(work, "diapo_musique.wav")
    A.music(wav, dur, random.randint(1, 999))
    silent = dst + ".tmp.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{RW}x{RH}", "-r", str(RFPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                             "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    total = int(dur * RFPS)
    x0 = (RW - box_w) // 2
    for k in range(total):
        t = k / RFPS
        i = min(n - 1, int(t // SLIDE))
        local = (t - i * SLIDE) / SLIDE
        frame = bgs[i].copy().convert("RGBA")
        cur = card_frame(i, local)
        sw = (t - (i + 1) * SLIDE + SWIPE) / SWIPE  # glissement vers la photo suivante
        if i < n - 1 and sw > 0:
            e = sw * sw * (3 - 2 * sw)
            nxt = card_frame(i + 1, 0.0)
            frame = Image.blend(bgs[i], bgs[i + 1], e).convert("RGBA")
            frame.alpha_composite(cur, (int(x0 - e * RW), top))
            frame.alpha_composite(nxt, (int(x0 + (1 - e) * RW), top))
        else:
            frame.alpha_composite(cur, (x0, top))
        frame.alpha_composite(over)
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("ffmpeg a echoue (diaporama)")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", dst],
                   check=True)
    os.remove(silent)


FULL_SLIDE, FULL_SWIPE = 1.6, 0.18  # Reel plein ecran : photos plus rapides, coupe vive


def make_slideshow_full(imgs, titles, dst, work, head):
    """Reel plein ecran : la photo remplit tout l'ecran des la 1re image, zoom marque, question en haut,
    nom de la recette et numero en bas, photos qui changent vite. Fait pour garder les gens dans les 3 1res secondes."""
    n = len(imgs)
    dur = n * FULL_SLIDE + 0.6
    full = [_cover(Image.open(p).convert("RGB"), int(RW * 1.14), int(RH * 1.14)) for p in imgs]
    f_head, s_head, l_head = A.fit(head, A.SEMI, [84, 76, 68], RW - 120, 2)
    num_font = A.font(A.SEMI, 78)
    shade = Image.new("L", (1, RH), 0)  # degrade sombre en haut et en bas pour lire le texte
    for y in range(RH):
        top_a = max(0.0, 1 - y / 520) * 170
        bot_a = max(0.0, (y - RH * 0.62) / (RH * 0.38)) * 200
        shade.putpixel((0, y), int(max(top_a, bot_a)))
    shade = shade.resize((RW, RH))
    black = Image.new("RGBA", (RW, RH), (0, 0, 0, 255))

    def layer_for(i):
        L = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
        L.paste(black, (0, 0), shade)
        y = 170
        for ln in l_head:
            A.shadow_text(L, [(RW // 2 - int(f_head.getlength(ln)) // 2, y + s_head, ln)], f_head, (255, 255, 255))
            y += int(s_head * 1.12)
        d = ImageDraw.Draw(L)
        f_t, s_t, l_t = A.fit(titles[i].upper(), A.SEMI, [58, 52, 46], RW - 260, 2)
        ty = 1430 - int(s_t * 1.15) * (len(l_t) - 1)
        d.ellipse((60, ty - 22, 60 + 128, ty + 106), fill=(176, 38, 44, 240))
        d.text((124, ty + 42), str(i + 1), font=num_font, fill=(255, 255, 255), anchor="mm")
        for k, ln in enumerate(l_t):
            A.shadow_text(L, [(214, ty + 64 + k * int(s_t * 1.15), ln)], f_t, (255, 255, 255))
        for k in range(n):  # petits points de progression
            cx = RW // 2 + (k - (n - 1) / 2) * 34
            col = (255, 214, 102, 255) if k == i else (255, 255, 255, 120)
            d.ellipse((cx - 8, 1590 - 8, cx + 8, 1590 + 8), fill=col)
        return L

    layers = [layer_for(i) for i in range(n)]

    def photo(i, t):
        """Zoom avant marque (12 %) : ca bouge des la 1re seconde."""
        im = full[i]
        z = 1.0 + 0.12 * t
        w, h = im.width / z, im.height / z
        cx = im.width / 2
        cy = min(max(im.height / 2 - 20 * t, h / 2), im.height - h / 2)
        return im.resize((RW, RH), Image.BILINEAR, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))

    wav = os.path.join(work, "diapo_musique.wav")
    A.music(wav, dur, random.randint(1, 999))
    silent = dst + ".tmp.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{RW}x{RH}", "-r", str(RFPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                             "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    for k in range(int(dur * RFPS)):
        t = k / RFPS
        i = min(n - 1, int(t // FULL_SLIDE))
        local = min(1.0, (t - i * FULL_SLIDE) / FULL_SLIDE)
        sw = (t - (i + 1) * FULL_SLIDE + FULL_SWIPE) / FULL_SWIPE
        if i < n - 1 and sw > 0:
            e = sw * sw * (3 - 2 * sw)
            frame = Image.new("RGB", (RW, RH))
            frame.paste(photo(i, local), (int(-e * RW), 0))
            frame.paste(photo(i + 1, 0.0), (int((1 - e) * RW), 0))
            frame = frame.convert("RGBA")
            frame.alpha_composite(layers[i] if e < 0.5 else layers[i + 1])
        else:
            frame = photo(i, local).convert("RGBA")
            frame.alpha_composite(layers[i])
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("ffmpeg a echoue (diaporama plein ecran)")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", dst],
                   check=True)
    os.remove(silent)


def slideshow_caption(recs, cfg, theme=None):
    kind = "Christmas treats" if theme and theme.get("name") == "christmas" else "easy recipes"
    emoji = "\U0001F384" if theme else "\U0001F60D"
    lines = [f"{len(recs)} {kind} you need to make this week {emoji}",
             f"Which one would you make first? Comment 1 to {len(recs)} \U0001F447", ""]
    lines += [f"{n}. {r['title']}" for n, r in enumerate(recs, 1)]
    lines += ["", "Save this post for later \U0001F516 and follow Anna Recipes for more!", "",
              " ".join(hashtags(recs[0], cfg, theme))]
    return "\n".join(lines)


def schedule_reel(headers, account, video, text, rec, when):
    size = os.path.getsize(video)
    stamp = when.strftime("%Y%m%d%H%M")
    p = requests.post(f"{API}/media/presign", headers=headers, timeout=60,
                      json={"filename": f"annarecipes-reel-{stamp}.mp4", "contentType": "video/mp4", "size": size})
    p.raise_for_status()
    p = p.json()
    with open(video, "rb") as fh:
        requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "video/mp4"}, timeout=600).raise_for_status()
    body = {"content": text, "title": rec["title"],
            "mediaItems": [{"type": "video", "url": p["publicUrl"]}],
            "platforms": [{"platform": "facebook", "accountId": account["_id"], "customContent": text[:5000],
                           "platformSpecificData": {"contentType": "reel", "title": rec["title"][:255],
                                                    "isAiGenerated": True}}],
            "scheduledFor": when.strftime("%Y-%m-%dT%H:%M:%SZ"), "timezone": "UTC"}
    h = dict(headers)
    tag = hashlib.md5(rec["title"].encode()).hexdigest()[:8]
    h["Idempotency-Key"] = f"annarecipes-reel-{stamp}-{tag}"
    r = requests.post(f"{API}/posts", headers=h, json=body, timeout=600)
    if r.status_code in (400, 422) and "isAiGenerated" in r.text:
        body["platforms"][0]["platformSpecificData"].pop("isAiGenerated", None)
        h["Idempotency-Key"] += "-sans-ia"
        r = requests.post(f"{API}/posts", headers=h, json=body, timeout=600)
    if r.status_code not in (200, 201, 207):
        raise RuntimeError(f"Zernio {r.status_code} {r.text[:300]}")
    post = r.json().get("post", {})
    # Pinterest : le meme Reel, a la meme heure, couverture sur le plat fini (vers la fin)
    PIN.epingler(headers, _pin_cfg(), p["publicUrl"], "video", rec["title"], pin_texte(text),
                 when.strftime("%Y-%m-%dT%H:%M:%SZ"), f"annarecipes-reel-{stamp}-{tag}",
                 cover_time=_duree(video) * 0.8)
    return post.get("_id") or post.get("id")


_CFG_PIN = {}


def _pin_cfg():
    """Le reglage « pinterest » de recettes/config.json (lu une fois)."""
    if not _CFG_PIN:
        try:
            with open(CONFIG, encoding="utf-8") as fh:
                _CFG_PIN.update(json.load(fh))
        except (OSError, ValueError):
            _CFG_PIN["pinterest"] = {"actif": False}
    return _CFG_PIN


def _duree(video):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "default=nw=1:nk=1", video], capture_output=True, text=True, timeout=60)
        return float(out.stdout.strip())
    except (ValueError, OSError, subprocess.SubprocessError):
        return 5.0


# ---------------------------------------------------------------- le texte de la publication

def hashtags(rec, cfg, theme=None):
    tags = []
    words = re.sub(r"[^a-z0-9 ]", "", rec["title"].lower()).split()
    main = "".join(words)
    if main and len(main) <= 30:
        tags.append("#" + main)
    if cfg.get("brand_hashtag") and cfg["brand_hashtag"] not in tags:
        tags.append(cfg["brand_hashtag"])
    for t in (cfg.get("hashtags_theme", []) if theme else []) + cfg.get("hashtags", []):
        if t not in tags:
            tags.append(t)
    return tags[: cfg.get("max_hashtags", 6)]


QUESTIONS = ["Would you make this for a weeknight or save it for the holidays?",
             "What would you serve on the side with this?",
             "Who in your family would ask for seconds?",
             "Would you change anything in this recipe?"]


def caption(rec, cfg, theme=None):
    emoji = random.choice(["🎄", "✨", "🎅", "❄️", "😍"] if theme else ["😍", "🤤", "🔥", "✨", "😋"])
    lines = [f"{rec['title']} {emoji}"]
    if rec.get("time"):
        lines.append(f"Ready in {rec['time'].lower()}!")
    lines += ["", "INGREDIENTS"] + [f"• {i}" for i in rec["ingredients"]]
    lines += ["", "HOW TO MAKE IT"] + [f"{n}. {s}" for n, s in enumerate(rec["steps"], 1)]
    q = rec.get("question") or random.choice(QUESTIONS)
    lines += ["", q]
    lines += ["", "Save this recipe for later 🔖 and follow Anna Recipes for more easy recipes!", "",
              " ".join(hashtags(rec, cfg, theme))]
    return "\n".join(lines)


# ---------------------------------------------------------------- Zernio

def premier_commentaire(cfg, theme=None):
    """Texte du premier commentaire (config "premier_commentaire"), ou None.
    "texte" sert jusqu'a "until" (et seulement pour "theme" s'il est donne) ; sinon "ensuite" sert tout le temps."""
    pc = cfg.get("premier_commentaire") or {}
    today = datetime.date.today().isoformat()
    ok_theme = not pc.get("theme") or (theme and theme.get("name") == pc["theme"])
    if pc.get("texte") and today < pc.get("until", "9999") and ok_theme:
        return pc["texte"]
    return pc.get("ensuite") or None


def facebook_account(headers, cfg):
    r = requests.get(f"{API}/accounts", headers=headers, timeout=60)
    r.raise_for_status()
    want = cfg.get("zernio_usernames", {}).get("facebook", "Anna Recipes").strip().lower()
    for a in r.json().get("accounts", []):
        if a.get("platform") == "facebook" and want in ((a.get("username") or "").lower(),
                                                         (a.get("displayName") or "").lower()):
            return a
    sys.exit(f"Page Facebook « {want} » introuvable dans Zernio.")


def delete_post(headers, post_id):
    r = requests.delete(f"{API}/posts/{post_id}", headers=headers, timeout=60)
    return r.status_code in (200, 202, 204, 404)


def schedule(headers, account, img, text, rec, slot, first_comment=None):
    size = os.path.getsize(img)
    name = f"annarecipes-photo-{slot.strftime('%Y%m%d%H')}.jpg"
    p = requests.post(f"{API}/media/presign", headers=headers, timeout=60,
                      json={"filename": name, "contentType": "image/jpeg", "size": size})
    p.raise_for_status()
    p = p.json()
    with open(img, "rb") as fh:
        u = requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300)
    u.raise_for_status()
    body = {"content": text, "title": rec["title"],
            "mediaItems": [{"type": "image", "url": p["publicUrl"]}],
            "platforms": [{"platform": "facebook", "accountId": account["_id"], "customContent": text[:5000],
                           "platformSpecificData": {"isAiGenerated": True}}],
            "scheduledFor": slot.strftime("%Y-%m-%dT%H:%M:%SZ"), "timezone": "UTC"}
    if first_comment:
        # Premier commentaire de la page sous la publication (lien du PDF gratuit, etc.)
        body["platforms"][0]["platformSpecificData"]["firstComment"] = first_comment
    h = dict(headers)
    tag = hashlib.md5(rec["title"].encode()).hexdigest()[:8]
    h["Idempotency-Key"] = f"annarecipes-photo-{slot.strftime('%Y%m%d%H')}-{tag}"
    r = requests.post(f"{API}/posts", headers=h, json=body, timeout=300)
    if first_comment and r.status_code in (400, 422):
        # Zernio refuse le premier commentaire : on publie sans lui plutot que de rater le creneau
        log(f"Premier commentaire refuse ({r.status_code} {r.text[:200]}), je publie sans.")
        body["platforms"][0]["platformSpecificData"].pop("firstComment", None)
        h["Idempotency-Key"] += "-sans-com"
        r = requests.post(f"{API}/posts", headers=h, json=body, timeout=300)
    if r.status_code in (400, 422) and "isAiGenerated" in r.text:
        # Zernio ne connait pas l'etiquette IA : on publie sans elle plutot que de rater le creneau
        body["platforms"][0].pop("platformSpecificData", None)
        h["Idempotency-Key"] += "-sans-ia"
        r = requests.post(f"{API}/posts", headers=h, json=body, timeout=300)
    if r.status_code not in (200, 201, 207):
        raise RuntimeError(f"Zernio {r.status_code} {r.text[:300]}")
    post = r.json().get("post", {})
    # Pinterest : la meme photo, a la meme heure
    PIN.epingler(headers, _pin_cfg(), p["publicUrl"], "image", rec["title"], pin_texte(text),
                 slot.strftime("%Y-%m-%dT%H:%M:%SZ"), f"annarecipes-photo-{slot.strftime('%Y%m%d%H')}-{tag}")
    return post.get("_id") or post.get("id")


# ---------------------------------------------------------------- tout ensemble

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=int, default=7, help="combien d'heures a l'avance remplir")
    ap.add_argument("--out", default="build/photos")
    ap.add_argument("--une", default="", help="une seule recette, choisie a la main (son nom en anglais)")
    ap.add_argument("--quand", default="", help="avec --une : heure de Montreal, ex. '2026-12-11 18:30'")
    ap.add_argument("--refaire", action="store_true",
                    help="remplace les publications deja programmees qui ne suivent pas le theme du moment")
    a = ap.parse_args()
    dry = os.environ.get("DRY_RUN", "false").lower() == "true"
    token = os.environ.get("POLLINATIONS_TOKEN", "").strip()
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    global CLEAN, BAND, CONSEILS
    CLEAN = cfg.get("photo_style", "closeup") == "closeup"
    BAND = cfg.get("photo_style") == "bande"
    CONSEILS = [c.strip().rstrip(".") for c in cfg.get("photo_conseils", []) if c.strip()]
    reel_mode = cfg.get("reel_mode", "zoom")  # "diaporama" = 5 photos qui passent
    if cfg.get("en_pause") and not dry:
        log(f"Robot en pause, rien de nouveau n'est programme : {cfg['en_pause']}")
        return
    os.makedirs(a.out, exist_ok=True)
    st = load_state()
    theme = active_theme(cfg)
    idea_list = ideas(theme)
    idx_key = f"next_idea_{theme['name']}" if theme else "next_idea"
    prio = cfg.get("priorite") or {}
    prio_list = []
    if prio.get("fichier") and datetime.date.today().isoformat() < prio.get("until", "0000"):
        with open(os.path.join(HERE, prio["fichier"]), encoding="utf-8") as fh:
            prio_list = [x.strip() for x in fh if x.strip() and not x.startswith("#")]
        prio["chaque"] = max(1, int(prio.get("chaque", 2)))
        motif = prio.get("motif") or ([1] + [0] * (prio["chaque"] - 1))
        prio["motif"] = motif
        log(f"Priorite : {prio['fichier']}, {sum(motif)} idees sur {len(motif)}, jusqu'au {prio['until']}")
    st.setdefault(idx_key, 0)
    if theme:
        log(f"Theme du moment : {theme['name']} (jusqu'au {theme['until']})")

    now = datetime.datetime.now(datetime.timezone.utc).replace(minute=0, second=0, microsecond=0)
    headers = account = None
    if not dry:
        key = os.environ.get("ZERNIO_API_KEY")
        if not key:
            sys.exit("Il manque le secret ZERNIO_API_KEY.")
        headers = {"Authorization": f"Bearer {key}"}
        account = facebook_account(headers, cfg)

    if a.refaire and not dry:  # refait toutes les photos deja programmees (pas celles qui partent dans 15 min)
        soon = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=15)).isoformat()[:16]
        for k, v in sorted(st["scheduled"].items()):
            if k + ":00" <= soon:
                continue
            ok = not v.get("zernio_post_id") or delete_post(headers, v["zernio_post_id"])
            if v.get("reel_post_id"):
                delete_post(headers, v["reel_post_id"])
            if ok:
                log(f"Remplacee : {v.get('local')} {v.get('title')}")
                del st["scheduled"][k]
        save_state(st)
    used = [v.get("title", "") for v in st["scheduled"].values()]

    slots = [now + datetime.timedelta(hours=h) for h in range(1, a.hours + 1)]
    hours_ok = cfg.get("photo_hours_local")  # heures de publication (Toronto), ex. 12 par jour
    if hours_ok:
        slots = [s for s in slots if s.astimezone(TZ).hour in hours_ok]
    slots = [s for s in slots if s.isoformat()[:13] not in st["scheduled"]]
    if dry:
        slots = slots[:5 if reel_mode == "diaporama" else 2]  # en test : juste assez pour un Reel
    if a.une:  # une recette demandee par Zak, a une heure precise, en plus des heures habituelles
        when = datetime.datetime.strptime(a.quand, "%Y-%m-%d %H:%M").replace(tzinfo=TZ) if a.quand else \
            datetime.datetime.now(TZ) + datetime.timedelta(minutes=20)
        slots = [when.astimezone(datetime.timezone.utc)]
    if not slots:
        log("Toutes les prochaines heures sont deja programmees.")
        return

    done, reel_jobs = [], []
    test_names = list(cfg.get("test_idees", [])) if dry else []
    for slot in slots:
        if a.une:
            name = a.une
        elif test_names:
            name = test_names.pop(0)
        elif prio_list and prio["motif"][st.get("compte_prio", 0) % len(prio["motif"])]:
            name = prio_list[st.get("next_idea_prio", 0) % len(prio_list)]
            st["next_idea_prio"] = st.get("next_idea_prio", 0) + 1
            st["compte_prio"] = st.get("compte_prio", 0) + 1
        else:
            name = idea_list[st[idx_key] % len(idea_list)]
            st[idx_key] += 1
            st["compte_prio"] = st.get("compte_prio", 0) + 1
        local = slot.astimezone(TZ).strftime("%H h")
        log(f"{local} : {name}")
        rec = llm_recipe(name, token, theme) or library_recipe(used, theme)
        if theme:
            rec["season"] = "christmas" if theme["name"] == "christmas" else rec.get("season", "any")
        if rec["source"] != "ia":
            log("  texte IA indisponible : recette de la bibliotheque")
        raw = os.path.join(a.out, f"{slot.strftime('%H')}_brut.jpg")
        model = cfg.get("photo_model", "flux")
        ref = inspiration_url() if (cfg.get("photo_inspiration") and inspiration_ok(rec)) else None
        glam = slot.astimezone(TZ).hour in cfg.get("photo_glam_hours_local", []) or os.environ.get("GLAM") == "true"
        if glam:  # style vitrine : plat complet decore, sans bande titre
            ref = None
            model = cfg.get("photo_glam_model", model)
            log("  style vitrine")
        prompt = glam_prompt(rec, theme) if glam else photo_prompt(rec, theme, inspired=bool(ref))
        ok = fetch_photo(prompt, raw, token, model, ref)
        if not ok and (ref or model != "flux"):  # modele choisi indisponible : photo de secours
            log(f"  ::warning::{model} indisponible, photo de secours avec flux")
            ok = fetch_photo(glam_prompt(rec, theme) if glam else photo_prompt(rec, theme), raw, token)
        if not ok:
            log("  ::warning::Pas de photo de Pollinations, je saute cette heure.")
            continue
        img = os.path.join(a.out, f"{slot.strftime('%Y%m%d_%H')}.jpg")
        compose(raw, img, rec, watermark=not token, style="glam" if glam else None)
        text = caption(rec, cfg, theme)
        with open(img[:-4] + ".txt", "w", encoding="utf-8") as fh:
            fh.write(text)
        entry = {"title": rec["title"], "idea": name, "source": rec["source"], "local": local,
                 "theme": theme["name"] if theme else "", "style": "glam" if glam else cfg.get("photo_style", "")}
        reel = None
        want_reel = (slot.astimezone(TZ).hour in cfg.get("reel_hours_local", []) or (dry and not done)) and not a.une
        if want_reel and reel_mode == "diaporama":
            reel_jobs.append((len(done), slot, rec, raw))
            want_reel = False
        if want_reel:
            reel = os.path.join(a.out, f"{slot.strftime('%Y%m%d_%H')}_reel.mp4")
            try:
                make_reel(raw, reel, a.out, watermark=not token)
                log("  Reel gros plan fait")
            except Exception as e:
                log(f"  ::warning::Reel rate : {e}")
                reel = None
        if not dry:
            try:
                entry["zernio_post_id"] = schedule(headers, account, img, text, rec, slot, premier_commentaire(cfg, theme))
            except Exception as e:
                log(f"  ::warning::Programmation ratee : {e}")
                continue
            if reel:
                when = slot + datetime.timedelta(minutes=int(cfg.get("reel_offset_minutes", 30)))
                try:
                    entry["reel_post_id"] = schedule_reel(headers, account, reel, text, rec, when)
                    entry["reel"] = when.astimezone(TZ).strftime("%H h %M")
                except Exception as e:
                    log(f"  ::warning::Reel pas programme : {e}")
            st["scheduled"][slot.isoformat()[:16] if a.une else slot.isoformat()[:13]] = entry
            save_state(st)
        used.append(rec["title"])
        done.append([entry, img, text, reel, rec, slot])
        log(f"  ok : {rec['title']}")

    # Reels diaporama : 5 photos de ce passage qui passent, la photo de l'heure en premier
    used_pick = set()
    for idx, slot, rec, raw in reel_jobs:
        if idx >= len(done) or len(done) < 3:
            continue
        # photos pas encore vues dans un autre Reel de ce passage d'abord : pas deux Reels qui se ressemblent
        order = [idx] + sorted((j for j in range(len(done)) if j != idx), key=lambda j: (j in used_pick, abs(j - idx)))
        pick = order[:5]
        used_pick.update(pick)
        if cfg.get("reel_style") == "plein":  # la photo vitrine la plus « wow » en premier
            pick.sort(key=lambda j: done[j][0].get("style") != "glam")
        reel = os.path.join(a.out, f"{slot.strftime('%Y%m%d_%H')}_diaporama.mp4")
        recs = [done[j][4] for j in pick]
        head = (f"{len(pick)} CHRISTMAS TREATS TO MAKE THIS WEEK" if theme and theme.get("name") == "christmas"
                else f"{len(pick)} EASY RECIPES TO MAKE THIS WEEK")
        try:
            if cfg.get("reel_style") == "plein":  # photos brutes plein ecran (sans la bande titre)
                raws = [os.path.join(a.out, f"{done[j][5].strftime('%H')}_brut.jpg") for j in pick]
                make_slideshow_full(raws, [done[j][4]["title"] for j in pick], reel, a.out,
                                    "WHICH ONE WOULD YOU MAKE FIRST?")
            else:
                make_slideshow([done[j][1] for j in pick], reel, a.out, head, f"WHICH ONE FIRST? 1 TO {len(pick)}")
            log(f"  Reel diaporama fait ({len(pick)} photos)")
        except Exception as e:
            log(f"  ::warning::Reel diaporama rate : {e}")
            continue
        done[idx][3] = reel
        if dry:
            continue
        text = slideshow_caption(recs, cfg, theme)
        when = slot + datetime.timedelta(minutes=int(cfg.get("reel_offset_minutes", 30)))
        try:
            done[idx][0]["reel_post_id"] = schedule_reel(headers, account, reel, text, rec, when)
            done[idx][0]["reel"] = when.astimezone(TZ).strftime("%H h %M")
            st["scheduled"][slot.isoformat()[:13]] = done[idx][0]
            save_state(st)
        except Exception as e:
            log(f"  ::warning::Reel pas programme : {e}")

    if not dry:
        save_state(st)
    if not done:
        C.say("❌ Anna Recipes photos : aucune photo n'a pu être faite cette fois. Le robot réessaie au prochain passage.")
        sys.exit("Aucune photo faite.")

    if dry:
        entry, img, text, reel = done[0][:4]
        cid = C.chat_id()
        if cid and os.environ.get("TELEGRAM_BOT_TOKEN"):
            with open(img, "rb") as fh:
                C.tg("sendPhoto", data={"chat_id": cid, "caption": ("🧪 Photo test, pas publiée.\n\n" + text)[:1000]},
                     files={"photo": ("photo.jpg", fh, "image/jpeg")})
            if reel:
                with open(reel, "rb") as fh:
                    C.tg("sendVideo", data={"chat_id": cid, "supports_streaming": "true", "width": RW, "height": RH,
                                            "caption": "🧪 Reel test, pas publié."},
                         files={"video": ("reel.mp4", fh, "video/mp4")})
        imgs = [Image.open(d[1]).convert("RGB") for d in done]  # planche de toutes les photos du test
        w = 360
        hs = [int(im.height * w / im.width) for im in imgs]
        sheet = Image.new("RGB", (w * len(imgs) + 10 * (len(imgs) - 1), max(hs)), "white")
        for i, im in enumerate(imgs):
            sheet.paste(im.resize((w, hs[i])), (i * (w + 10), 0))
        sheet.save(os.path.join(a.out, "apercu.jpg"), quality=88)
        log("Test : photo envoyee sur Telegram, rien n'est programme.")
        return
    nreels = sum(1 for d in done if d[0].get("reel"))
    lines = [f"📸 Anna Recipes : {len(done)} recette(s) photo programmée(s)" + (f" + {nreels} Reel(s)" if nreels else "")]
    lines += [f"• {d[0]['local']} : {d[0]['title']}" + (f" (Reel à {d[0]['reel']})" if d[0].get("reel") else "")
              for d in done]
    C.say("\n".join(lines))


if __name__ == "__main__":
    main()
