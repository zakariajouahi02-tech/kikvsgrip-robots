#!/usr/bin/env python3
"""
Anna Recipes : collage « etape par etape ».

Deux styles (cle "etapes_style" de recettes/config.json, defaut "ella") :
  - ella   : 8 grandes cases (2 colonnes x 4 rangees), le meme bol du debut a la fin, camera en angle,
             fond de bois fonce avec decor flou (chandelles et sapin au temps des Fetes), derniere case = le plat
             decore, le « wow ». Inspire des collages d'Ella Cooking (on prend l'idee, pas les photos).
  - grille : l'ancien style, 9 petites etapes vues de haut + la plaque + le plat fini.

  1. pige une recette (idees du theme du moment, pas une des 10 dernieres) ou prend --recette
  2. l'IA texte ecrit la recette + 9 descriptions visuelles des etapes, la plaque et le plat fini
  3. une photo IA par case (meme modele gratuit que les photos d'Anna, meme graine pour garder le meme decor)
  4. monte le collage 1080 x 1620 : 3 x 3 etapes en haut, la plaque a gauche et le plat fini en bas
  5. en test (DRY_RUN=true) : envoie l'image sur Telegram et la garde dans recettes/apercu/etapes-test.jpg
     sinon : la programme sur la page Facebook Anna Recipes (Zernio), avec la recette complete en texte, et sur Pinterest.

Usage : python recettes/etapes.py --out build/etapes [--recette "Christmas Morning Cinnamon Rolls"] [--quand "2026-12-18 13:00"]
Variables : POLLINATIONS_TOKEN, ZERNIO_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, DRY_RUN
"""
import argparse
import datetime
import json
import os
import random
import sys
import time

import requests
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import photos as P  # noqa: E402  photos IA, recette, Zernio, Telegram

FONTS = os.path.join(HERE, "fonts")
STATE = os.path.join(ROOT, "state", "etapes.json")
W, CELL, GUT = 1080, 360, 6
H = CELL * 3 + 540


def load_state():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    return {"collages": []}


def pick(st, theme):
    recent = {c["recette"] for c in st["collages"][-10:]}
    pool = [x for x in P.ideas(theme) if x not in recent] or P.ideas(theme)
    return random.choice(pool)


def recette(name, token, theme, style="grille"):
    """La recette + ce que la camera voit a chaque etape. None si l'IA texte ne repond pas."""
    system = ("You write recipes for 'Anna Recipes', a Facebook page of easy home recipes for families in the US "
              "and Canada, and you plan step-by-step photo collages. Reply with JSON only.")
    fete = "It is the Christmas season: keep it a festive holiday version.\n" if theme else ""
    if style == "ella":
        user = ella_demande(name, fete)
    else:
        user = None
    user = user or (f"Recipe: {name}.\n{fete}"
            "Return a JSON object with these keys:\n"
            "title: short catchy title, max 45 characters, no emoji\n"
            "time: total time like 45 MIN or 1 HR 30 MIN\n"
            "ingredients: 5 to 10 short ingredient lines with US measures\n"
            "steps: 5 to 8 short, clear numbered-free steps\n"
            "question: one short, genuine question to readers about how THEY make or serve it, ends with ?, "
            "never 'comment', 'type', 'share' or 'tag'\n"
            "panels: exactly 9 short descriptions, in order, of what a camera sees from directly above at each "
            "stage of making it at home. Panel 1 is all the ingredients in separate small glass bowls. The others "
            "show the food changing step by step (mixing in a big glass bowl, the dough or batter, shaping, "
            "filling, cutting, arranging), ending with the unbaked batch on a lined baking tray. Describe only "
            "food, bowls, the board and simple tools. No hands, no people, no text. Each panel is drawn alone by "
            "an image model that never sees the others, so always name the dish and how it looks at that stage, "
            "e.g. 'unbaked cinnamon roll slices with visible cinnamon swirls, nested in rows in a baking pan'; "
            "never just 'the dough' or 'the batch'.\n"
            "tray: one sentence, the finished batch on the baking tray right out of the oven, with its topping\n"
            "hero: one sentence, the finished food piled on a plate, one piece cut or bitten open to show the inside")
    headers = {"Content-Type": "application/json"}
    url = "https://text.pollinations.ai/openai"
    if token:
        headers["Authorization"] = f"Bearer {token}"
        url = "https://gen.pollinations.ai/v1/chat/completions"
    for attempt in range(3):
        P.throttle()
        try:
            r = requests.post(url, headers=headers, timeout=120, json={
                "model": "openai", "seed": random.randint(1, 10 ** 6),
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                "response_format": {"type": "json_object"}})
            if r.ok:
                txt = r.json()["choices"][0]["message"]["content"]
                d = json.loads(txt[txt.find("{"): txt.rfind("}") + 1])
                panels = [str(x).strip() for x in d.get("panels", []) if str(x).strip()]
                if style == "ella":
                    if len(panels) >= 8 and d.get("ingredients") and d.get("steps"):
                        return {"title": str(d.get("title") or name)[:60], "time": str(d.get("time") or ""),
                                "ingredients": [str(x) for x in d["ingredients"]][:12],
                                "steps": [str(x) for x in d["steps"]][:9], "question": str(d.get("question") or ""),
                                "panels": panels[:8],
                                "vessel": str(d.get("vessel") or "a large round woven bamboo bowl"),
                                "plate": str(d.get("plate") or "a round white ceramic plate")}
                    P.log(f"  texte IA, essai {attempt + 1} : reponse incomplete")
                    time.sleep(10 * (attempt + 1))
                    continue
                if len(panels) >= 9 and d.get("ingredients") and d.get("steps") and d.get("hero"):
                    return {"title": str(d.get("title") or name)[:60], "time": str(d.get("time") or ""),
                            "ingredients": [str(x) for x in d["ingredients"]][:12],
                            "steps": [str(x) for x in d["steps"]][:9], "question": str(d.get("question") or ""),
                            "panels": panels[:9], "tray": str(d.get("tray") or panels[-1]), "hero": str(d["hero"])}
                P.log(f"  texte IA, essai {attempt + 1} : reponse incomplete")
            else:
                P.log(f"  texte IA, essai {attempt + 1} : reponse {r.status_code}")
                if r.status_code in (401, 402, 403):
                    return None
        except Exception as e:  # noqa: BLE001
            P.log(f"  texte IA, essai {attempt + 1} : {e}")
        time.sleep(10 * (attempt + 1))
    return None


def ella_demande(name, fete):
    """Ce qu'on demande a l'IA texte pour un collage style Ella : 8 cases, le meme contenant partout."""
    return (f"Recipe: {name}.\n{fete}"
            "Return a JSON object with these keys:\n"
            "title: short catchy title, max 45 characters, no emoji\n"
            "time: total time like 45 MIN or 1 HR 30 MIN\n"
            "ingredients: 5 to 10 short ingredient lines with US measures\n"
            "steps: 5 to 8 short, clear numbered-free steps\n"
            "question: one short, genuine question to readers about how THEY make or serve it, ends with ?, "
            "never 'comment', 'type', 'share' or 'tag'\n"
            "vessel: the ONE big mixing or cooking vessel used in panels 1 to 6, described precisely in under 12 "
            "words so it looks identical every time, e.g. 'a large round woven bamboo bowl' or 'a deep white "
            "enamel dutch oven'\n"
            "plate: the serving dish for panels 7 and 8, under 10 words, e.g. 'a round white ceramic plate'\n"
            "panels: exactly 8 short descriptions, in order, of what the camera sees. The 8 panels must look "
            "CLEARLY different from each other in color, texture and shape, like a visual story where the food "
            "transforms. Panel 1: the raw or prepped ingredients only, uncooked and NOT mixed, each in its own "
            "neat colorful pile or section inside the otherwise empty vessel (e.g. 'raw diced carrots, cubed "
            "potatoes, chopped pickles and diced beef in four separate piles'). Panels 2 to 6: what is "
            "physically in the SAME vessel at each moment (mixed, sauce or cream poured in a pool on top, "
            "stirred, pressed, layered, etc.). In panels 1 to 5 never describe the finished dish and never use "
            "its name: describe only the visible ingredients and their state. Panel 7: the finished dish plain "
            "on the plate (molded, sliced or served), no garnish yet. Panel 8: the same dish on the same plate "
            "with a festive, beautiful garnish that a real home cook would use for THIS dish and that makes sense "
            "to eat (e.g. cranberries, herbs, piped cream, fruit, a simple pattern). Describe only food and the "
            "vessel or plate. No hands, no people, no text. Each panel is drawn alone by an image model that "
            "never sees the others, so be concrete about colors and textures; never just 'the mixture'.")


def ella_decor(theme):
    if theme:
        fond = ("on a dark rustic wooden table, softly blurred background of glowing red candles, pine "
                "branches, red holly berries and a dark brick wall, cozy warm Christmas evening light")
    else:
        fond = ("on a dark rustic wooden table, softly blurred background of a cozy kitchen with warm "
                "glowing lights and a dark brick wall, warm evening light")
    return (f"Realistic close-up food photograph at a 45 degree angle, {fond}, rich saturated true colors, "
            "sharp focus on the food, shallow depth of field, appetizing, professional food blog style. "
            "No hands, no people, no text, no letters, no watermark, no logo")


def ella_prompts(rec, theme):
    base = ella_decor(theme)
    out = []
    for i, pan in enumerate(rec["panels"]):
        lieu = rec["vessel"] if i < 6 else rec["plate"]
        prep = "in" if i < 6 else "on"
        out.append(f"{pan}, {prep} {lieu}, the {lieu.split(' ', 1)[-1]} fills most of the frame. {base}")
    return out


def ella_build(cases, dst):
    """2 colonnes x 4 rangees, fines lignes foncees entre les cases, comme les collages d'Ella."""
    cols, rows, gut = 2, 4, 6
    cw, ch = W // cols, H // rows
    img = Image.new("RGB", (W, H), (24, 18, 14))
    for i, path in enumerate(cases[:8]):
        x, y = (i % cols) * cw, (i // cols) * ch
        img.paste(cover(Image.open(path).convert("RGB"), cw - gut, ch - gut), (x + gut // 2, y + gut // 2))
    d = ImageDraw.Draw(img, "RGBA")
    f = ImageFont.truetype(os.path.join(FONTS, "Poppins-SemiBold.ttf"), 22)
    t = "Anna Recipes"
    tw = f.getlength(t)
    d.rounded_rectangle((W - tw - 42, H - 52, W - 14, H - 14), 18, fill=(255, 250, 240, 190))
    d.text((W - tw - 28, H - 48), t, font=f, fill=(92, 46, 22, 255))
    img.save(dst, quality=92)


def decor(theme):
    fete = ", a few red holly berries and a pine twig in one corner" if theme else ""
    return ("Realistic food photograph taken from directly above, on a warm rustic wooden kitchen table lightly "
            f"dusted with flour, soft warm natural daylight{fete}, cozy home baking, sharp focus, true colors. "
            "No hands, no people, no text, no letters, no watermark, no logo")


def prompts(rec, theme):
    base = decor(theme)
    cases = [f"{p}. {base}" for p in rec["panels"]]
    fete = ", red berries softly blurred behind" if theme else ""
    tray = f"{rec['tray']}. Shot from above at an angle on a dark metal baking tray lined with parchment. {base}"
    hero = (f"{rec['hero']}. Close-up food photograph at a 30 degree angle, on a cream ceramic plate on a wooden "
            f"table{fete}, warm natural light, appetizing, realistic homemade texture. "
            "No hands, no people, no text, no watermark")
    return cases, tray, hero


def cover(im, w, h):
    k = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * k + 1), int(im.height * k + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def build(cases, tray, hero, dst):
    img = Image.new("RGB", (W, H), (255, 255, 255))
    for i, path in enumerate(cases):
        x, y = (i % 3) * CELL, (i // 3) * CELL
        img.paste(cover(Image.open(path).convert("RGB"), CELL - GUT, CELL - GUT), (x + GUT // 2, y + GUT // 2))
    y0 = 3 * CELL
    img.paste(cover(Image.open(tray).convert("RGB"), CELL - GUT, 540 - GUT), (GUT // 2, y0 + GUT // 2))
    img.paste(cover(Image.open(hero).convert("RGB"), W - CELL - GUT, 540 - GUT), (CELL + GUT // 2, y0 + GUT // 2))
    # petite signature discrete dans le coin du plat fini
    d = ImageDraw.Draw(img, "RGBA")
    f = ImageFont.truetype(os.path.join(FONTS, "Poppins-SemiBold.ttf"), 24)
    t = "Anna Recipes"
    tw = f.getlength(t)
    d.rounded_rectangle((W - tw - 46, H - 58, W - 14, H - 16), 20, fill=(255, 250, 240, 200))
    d.text((W - tw - 30, H - 53), t, font=f, fill=(92, 46, 22, 255))
    img.save(dst, quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/etapes")
    ap.add_argument("--recette", default="")
    ap.add_argument("--quand", default="")
    ap.add_argument("--style", default="", help="ella ou grille (sinon config etapes_style, defaut ella)")
    ap.add_argument("--auto", action="store_true", help="prochain creneau etapes_heure_local, sauf s'il est pris")
    a = ap.parse_args()
    dry = os.environ.get("DRY_RUN", "true") == "true"
    os.makedirs(a.out, exist_ok=True)
    cfg = json.load(open(P.CONFIG, encoding="utf-8"))
    theme = P.active_theme(cfg)
    st = load_state()
    deja = {c.get("date") for c in st["collages"]}
    auto_slot = None
    if a.auto:
        now = datetime.datetime.now(P.TZ)
        s_ = now.replace(hour=int(cfg.get("etapes_heure_local", 15)), minute=0, second=0, microsecond=0)
        if s_ < now + datetime.timedelta(minutes=90):
            s_ += datetime.timedelta(days=1)
        auto_slot = s_.astimezone(datetime.timezone.utc)
        if auto_slot.strftime("%Y-%m-%d %H:%M") in deja:
            P.log("Collage deja programme pour le prochain creneau : rien a faire.")
            return
    name = a.recette.strip() or pick(st, theme)
    token = os.environ.get("POLLINATIONS_TOKEN")
    P.log(f"Recette : {name}")
    style = a.style or cfg.get("etapes_style", "ella")
    P.log(f"Style : {style}")
    rec = recette(name, token, theme, style)
    if not rec:
        sys.exit("L'IA texte n'a pas repondu : rien de publie.")
    model = cfg.get("photo_model", "flux")
    seed = random.randint(1, 10 ** 6)  # meme graine partout : meme table, meme lumiere

    def photo(prompt_, path, size):
        ok = P.fetch_photo(prompt_, path, token, model, size=size, seed=seed)
        if not ok and model != "flux":
            ok = P.fetch_photo(prompt_, path, token, "flux", size=size, seed=seed)
        if not ok:
            sys.exit(f"Photo impossible : {prompt_[:80]}")
        return path

    dst = os.path.join(a.out, "etapes.jpg")
    if style == "ella":
        P.log(f"Contenant : {rec['vessel']} / service : {rec['plate']}")
        cases = []
        for i, pr in enumerate(ella_prompts(rec, theme)):
            P.log(f"Case {i + 1}/8 : {rec['panels'][i]}")
            cases.append(photo(pr, os.path.join(a.out, f"case{i + 1}.jpg"), (1024, 768)))
        ella_build(cases, dst)
    else:
        cases_p, tray_p, hero_p = prompts(rec, theme)
        cases = []
        for i, pr in enumerate(cases_p):
            P.log(f"Etape {i + 1}/9 : {rec['panels'][i]}")
            cases.append(photo(pr, os.path.join(a.out, f"etape{i + 1}.jpg"), (1024, 1024)))
        P.log("La plaque")
        tray = photo(tray_p, os.path.join(a.out, "plaque.jpg"), (768, 1152))
        P.log("Le plat fini")
        hero = photo(hero_p, os.path.join(a.out, "plat.jpg"), (1280, 960))
        build(cases, tray, hero, dst)
    text = P.caption(rec, cfg, theme)
    P.log(text)
    if dry:
        os.makedirs(os.path.join(HERE, "apercu"), exist_ok=True)
        Image.open(dst).save(os.path.join(HERE, "apercu", "etapes-test.jpg"), quality=88)
        cid = P.C.chat_id()
        if cid:
            with open(dst, "rb") as fh:
                P.C.tg("sendPhoto", data={"chat_id": cid, "caption": ("TEST collage etapes Anna (pas publie)\n\n" + text)[:1000]},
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
    if slot.strftime("%Y-%m-%d %H:%M") in deja:
        sys.exit("Un collage est deja programme a cette heure : rien de publie.")
    pid = P.schedule(headers, account, dst, text, rec, slot)
    st["collages"].append({"date": slot.strftime("%Y-%m-%d %H:%M"), "recette": name, "titre": rec["title"],
                           "zernio_post_id": pid})
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)
    P.C.say(f"Collage etapes Anna programme : {slot.astimezone(P.TZ).strftime('%d %b %H:%M')}\n{rec['title']}")


if __name__ == "__main__":
    main()
