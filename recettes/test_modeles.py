#!/usr/bin/env python3
"""
Compare les modeles d'images de Pollinations sur le meme plat, pour trouver celui qui fait
la photo la plus « vraie », facon page Anna Recipes (gros plan coupe, comme recettes/inspiration/).

Deux facons pour chaque modele :
  - texte seul : un prompt qui decrit le style de la photo d'inspiration
  - avec la photo d'inspiration : le modele recoit la photo et garde son cadrage et sa lumiere
    (seulement les modeles qui acceptent une image)

Fait une planche numerotee et l'envoie sur Telegram. Rien n'est publie.

Usage : python recettes/test_modeles.py --out build/modeles
"""
import argparse
import glob
import json
import os
import random
import sys
import time
from urllib.parse import quote

import requests
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anna_ai as A  # noqa: E402
import clips as C  # noqa: E402

API = "https://zernio.com/api/v1"
DISH = ("Gingerbread Cheesecake Bars", "a thick square bar with a dark gingerbread cookie crust, a tall creamy "
        "cheesecake layer swirled with molasses and cinnamon, a glossy caramel drizzle on top, "
        "chopped gingersnap cookie pieces on top")
TEXT_PROMPT = ("Macro food photograph, tight crop at eye level: one {title} fills most of the frame, "
               "a big bite taken out of it showing the cross-section and every layer, {desc}. "
               "Crisp sharp texture, crumbs and broken pieces on a dark wooden board in front, "
               "two more pieces close behind slightly out of focus, warm brown tones, "
               "bright warm light from the front left, deep shadows, high contrast, "
               "real photo from a home baker's food blog, natural imperfections, "
               "no fairy lights, no bokeh lights, no baking pan, no text, no watermark, no people, no hands")
REF_PROMPT = ("Make a new real food photograph in exactly the same style as this photo: same camera angle, "
              "same tight macro crop, same lighting, same colors, same sharpness, same dark background. "
              "But the food is completely different: one {title}, {desc}, with a bite taken out to show "
              "the cross-section, crumbs and pieces in front, more of the same bars close behind out of focus. "
              "Nothing from the original dessert stays. No text, no logo, no watermark, no hands")
FALLBACK = ["flux", "zimage", "klein", "klein-large", "gptimage", "seedream", "kontext", "nanobanana", "turbo"]


def log(m):
    print(m, flush=True)


def models(token):
    """Liste des modeles d'images, avec ceux qui acceptent une photo en entree."""
    out, takes_image = [], set()
    try:
        r = requests.get("https://gen.pollinations.ai/image/models", timeout=60,
                         headers={"Authorization": f"Bearer {token}"} if token else {})
        data = r.json() if r.ok else []
        if data:
            log("Exemple de fiche modele : " + json.dumps(data[0], ensure_ascii=False)[:700])
        for m in data:
            if not isinstance(m, dict):
                continue
            name = m.get("name") or m.get("id")
            outs = m.get("output_modalities") or m.get("outputModalities") or ["image"]
            ins = m.get("input_modalities") or m.get("inputModalities") or []
            if m.get("paid_only") or "anim" in (name or "").lower():
                continue
            if name and "image" in outs and "video" not in outs:
                out.append(name)
                if "image" in ins:
                    takes_image.add(name)
    except Exception as e:
        log(f"liste indisponible : {e}")
    if not out:
        out, takes_image = FALLBACK, {"gptimage", "seedream", "kontext", "nanobanana", "klein"}
    return out, takes_image


def host(path):
    """Met la photo d'inspiration en ligne (media Zernio) pour que le modele puisse la lire."""
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        return None
    h = {"Authorization": f"Bearer {key}"}
    p = requests.post(f"{API}/media/presign", headers=h, timeout=60,
                      json={"filename": f"anna-inspiration-{int(time.time())}.jpg", "contentType": "image/jpeg",
                            "size": os.path.getsize(path)})
    p.raise_for_status()
    p = p.json()
    with open(path, "rb") as fh:
        requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300).raise_for_status()
    return p["publicUrl"]


def fetch(prompt, model, seed, path, token, ref=None):
    q = f"width=1024&height=1280&seed={seed}&model={quote(model, safe='')}&nologo=true&private=true&enhance=false"
    if ref:
        q += f"&image={quote(ref, safe='')}"
    url = f"https://gen.pollinations.ai/image/{quote(prompt, safe='')}?{q}"
    h = {"User-Agent": "anna-recipes-robot/1.0"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    msg = "?"
    for attempt in range(2):
        try:
            r = requests.get(url, headers=h, timeout=150)
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image") and len(r.content) > 15000:
                with open(path, "wb") as fh:
                    fh.write(r.content)
                Image.open(path).verify()
                return "ok"
            msg = f"{r.status_code} {r.text[:150] if r.status_code != 200 else r.headers.get('content-type')}"
            if r.status_code in (400, 401, 402, 403, 404):
                return msg
        except Exception as e:
            msg = str(e)[:150]
            return msg  # trop lent : on passe au suivant
        time.sleep(10)
    return msg


def sheet(cells, out, title):
    tw, th = 330, 412
    cols = 4
    rows = (len(cells) + cols - 1) // cols
    im = Image.new("RGB", (cols * (tw + 12) + 12, rows * (th + 50) + 70), (250, 246, 238))
    d = ImageDraw.Draw(im)
    d.text((14, 18), title, font=A.font(A.MED, 26), fill=(33, 27, 23))
    f = A.font(A.MED, 20)
    for k, (label, path) in enumerate(cells):
        x, y = 12 + (k % cols) * (tw + 12), 70 + (k // cols) * (th + 50)
        pic = Image.open(path).convert("RGB")
        s = max(tw / pic.width, th / pic.height)
        pic = pic.resize((round(pic.width * s), round(pic.height * s)))
        pic = pic.crop(((pic.width - tw) // 2, (pic.height - th) // 2, (pic.width - tw) // 2 + tw, (pic.height - th) // 2 + th))
        im.paste(pic, (x, y))
        d.text((x + 4, y + th + 8), label[:30], font=f, fill=(33, 27, 23))
    im.save(out, quality=90)


def send(path, caption):
    cid = C.chat_id()
    if cid and os.environ.get("TELEGRAM_BOT_TOKEN"):
        with open(path, "rb") as fh:
            C.tg("sendPhoto", data={"chat_id": cid, "caption": caption[:1024]},
                 files={"photo": (os.path.basename(path), fh, "image/jpeg")})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/modeles")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    token = os.environ.get("POLLINATIONS_TOKEN", "").strip()
    for path in ("/account/balance", "/account/profile"):
        try:
            r = requests.get(f"https://gen.pollinations.ai{path}", timeout=30,
                             headers={"Authorization": f"Bearer {token}"})
            log(f"Compte Pollinations {path} : {r.status_code} {r.text[:200]}")
        except Exception as e:
            log(f"Compte Pollinations {path} : {e}")
    names, takes_image = models(token)
    log("Modeles : " + ", ".join(names))
    log("Acceptent une photo : " + ", ".join(sorted(takes_image)))

    refs = sorted(glob.glob(os.path.join(HERE, "inspiration", "*.jpg")))
    ref_url = None
    if refs:
        try:
            ref_url = host(refs[0])
            log(f"Photo d'inspiration en ligne : {os.path.basename(refs[0])}")
        except Exception as e:
            log(f"Photo d'inspiration pas en ligne : {e}")

    title, desc = DISH
    seed = random.randint(1, 10 ** 6)
    jobs = [(m, None) for m in names]
    if ref_url:
        jobs += [(m, ref_url) for m in names if m in takes_image]
    wanted = [w.strip() for w in os.environ.get("MODELES", "").split(",") if w.strip()]
    if wanted:  # seulement les modeles demandes ; « +inspi » = avec la photo d'inspiration
        picked = []
        for w in wanted:
            inspi = w.endswith("+inspi")
            key = w[:-6] if inspi else w
            for m in names:
                if key in m and (not inspi or (ref_url and m in takes_image)):
                    picked.append((m, ref_url if inspi else None))
                    break
        jobs = picked
    log("A faire : " + ", ".join(m + (" + inspi" if r else "") for m, r in jobs))
    def run(job):
        m, ref = job
        tag = "photo" if ref else "texte"
        prompt = (REF_PROMPT if ref else TEXT_PROMPT).format(title=title, desc=desc)
        path = os.path.join(a.out, f"{tag}_{m.replace('/', '_')}.jpg")
        t0 = time.time()
        res = fetch(prompt, m, seed, path, token, ref)
        log(f"{m} ({tag}) : {res} en {time.time() - t0:.0f} s")
        return m, ref, path, res

    # une photo a la fois : chaque demande reserve du solde Pollinations, en parallele elles se bloquent
    done = [run(j) for j in jobs]
    cells, results = [], {}
    for m, ref, path, res in done:
        results[f"{m} ({'photo' if ref else 'texte'})"] = res
        if res == "ok":
            cells.append((f"{chr(65 + len(cells))}. {m.split('/')[-1]}" + (" + inspi" if ref else ""), path))

    with open(os.path.join(a.out, "resultats.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)
    if not cells:
        sys.exit("Aucune photo.")
    for start in range(0, len(cells), 12):
        part = cells[start:start + 12]
        sp = os.path.join(a.out, f"planche_{start // 12 + 1}.jpg")
        sheet(part, sp, f"Anna : {title}")
        send(sp, "🧪 Anna Recipes : quelle lettre fait la plus vraie photo? "
                 "« + inspi » = le modele a recu ta photo du cheesecake comme modele de style.")
    if refs:
        send(refs[0], "La photo d'inspiration utilisee (ton cheesecake Reese's).")


if __name__ == "__main__":
    main()
