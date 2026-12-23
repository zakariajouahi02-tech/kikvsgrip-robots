#!/usr/bin/env python3
"""
Cozy Home & Garden : une idee deco en photo toutes les 2 heures, 100 % automatique et gratuit.

A chaque passage (toutes les 6 heures), pour chacun des prochains creneaux pas encore pris :
  1. prend la prochaine idee de maison/ideas.txt (ou maison/ideas_christmas.txt pendant les Fetes)
  2. fait ecrire le titre et les astuces par l'IA texte gratuite de Pollinations
  3. fait une photo « wow » de la piece ou du coin decrit (IA image gratuite de Pollinations)
  4. ajoute le titre sur la photo, ecrit le texte (astuces, question, hashtags)
  5. programme la publication dans Zernio a l'heure pile (Facebook, page Cozy Home & Garden)
Puis t'envoie un resume sur Telegram.

Usage : python maison/photos_maison.py --hours 8 --out build/maison
Variables : ZERNIO_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, POLLINATIONS_TOKEN (optionnels), DRY_RUN
"""
import argparse
import datetime
import hashlib
import json
import os
import random
import re
import sys
import time
from urllib.parse import quote
from zoneinfo import ZoneInfo

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "recettes"))
import anna_ai as A  # noqa: E402  polices et outils de texte
import clips as C  # noqa: E402  Telegram
import pinterest as PIN  # noqa: E402  Pinterest via Zernio

STATE = os.path.join(ROOT, "state", "maison.json")
IDEAS = os.path.join(HERE, "ideas.txt")
IDEAS_THEME = os.path.join(HERE, "ideas_{}.txt")
CONFIG = os.path.join(HERE, "config.json")
API = "https://zernio.com/api/v1"
TZ = ZoneInfo("America/Toronto")
PW, PH = 1080, 1350
SAGE = (96, 124, 88)
GAP = float(os.environ.get("POLLI_GAP") or 16)
_last_call = [0.0]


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
    return {"scheduled": {}}


def save_state(st):
    cutoff = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=14)).isoformat()
    st["scheduled"] = {k: v for k, v in st["scheduled"].items() if k >= cutoff[:13]}
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)


def active_theme(cfg):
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


# ---------------------------------------------------------------- le texte

def clean_post(d, idea):
    if not isinstance(d, dict):
        return None
    tips = [re.sub(r"^\d+[.)]\s*", "", str(x)).strip(" -•") for x in d.get("tips", []) if str(x).strip()]
    if len(tips) < 3:
        return None
    title = re.sub(r"[\U0001F000-\U0001FFFF]", "", str(d.get("title") or idea))
    title = re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip(" -:|")[:60] or idea
    return {"title": title, "hook": str(d.get("hook") or "").upper()[:22], "tips": tips[:6],
            "question": str(d.get("question") or "").strip()[:140],
            "photo": str(d.get("photo") or "").strip()[:400], "source": "ia"}


def llm_post(idea, token, theme=None):
    system = ("You write posts for 'Cozy Home & Garden', a Facebook page of cozy home decor, small space and "
              "garden ideas for women 30 to 65 in the US and Canada. Warm, simple, practical. Reply with JSON only.")
    extra = ("It is the Christmas season: make it festive and cozy Christmas home decor.\n") if theme else ""
    user = (f"Write a post about this home idea: {idea}.\n{extra}"
            "Return a JSON object with these keys:\n"
            "title: short catchy title, max 45 characters, no emoji, no parentheses\n"
            "hook: 1 to 3 words that make people stop scrolling, like BUDGET IDEA, SMALL SPACE, DIY, 5-MINUTE MAKEOVER\n"
            "tips: list of 4 or 5 short, concrete tips to get this look (each under 90 characters)\n"
            "question: one short friendly question to make people comment, like 'Would you try this in your living room?'\n"
            "photo: one sentence describing exactly what the photo should show (room, colors, materials, lighting, details)")
    headers = {"Content-Type": "application/json"}
    url = "https://text.pollinations.ai/openai"
    if token:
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
                post = clean_post(json.loads(txt), idea)
                if post:
                    return post
                log(f"  texte IA, essai {attempt + 1} : texte incomplet")
            else:
                log(f"  texte IA, essai {attempt + 1} : reponse {r.status_code}")
                if r.status_code in (401, 402, 403):
                    return None
        except Exception as e:
            log(f"  texte IA, essai {attempt + 1} : {e}")
        time.sleep(10 * (attempt + 1))
    return None


def fallback_post(idea, theme=None):
    """Si l'IA texte est indisponible : un texte simple et propre a partir de l'idee."""
    title = A.title(idea)[:60]
    tips = ["Start with one small corner, not the whole room",
            "Layer soft textures: a throw, a cushion, a rug",
            "Add warm light with a lamp or string lights",
            "Bring in something green, real or faux",
            "Keep surfaces clear so the look feels calm"]
    if theme:
        tips[3] = "Add a touch of pine, a candle or a few ornaments"
    return {"title": title, "hook": "COZY IDEA", "tips": tips, "question": "Would you try this at home?",
            "photo": "", "source": "secours"}


# ---------------------------------------------------------------- la photo

def photo_prompt(post, theme=None):
    look = post.get("photo") or f"a beautifully styled {post['title'].lower()}"
    festive = ("tasteful Christmas decor, warm fairy lights, pine garland, soft candlelight, ") if theme else ""
    return (f"{look}. Interior design magazine photo of {post['title']}, {festive}cozy, inviting and aspirational, "
            "warm natural window light, soft shadows, neutral warm palette with sage green and cream accents, "
            "styled by a professional interior stylist, realistic, ultra detailed, 35mm lens, "
            "no text, no letters, no watermark, no people")


def fetch_photo(prompt, path, token):
    w, h = (1024, 1280) if token else (672, 840)
    q = f"width={w}&height={h}&seed={random.randint(1, 10 ** 6)}&model=flux&nologo=true&private=true&enhance=false"
    headers = {"User-Agent": "cozy-home-robot/1.0"}
    if token:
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
                    return False
        except Exception as e:
            log(f"  photo, essai {attempt + 1} : {e}")
        time.sleep(20 * (attempt + 1))
    return False


def compose(src, dst, post, watermark):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if watermark:
        h = int(h * 0.93)
    nw, nh = (int(h * 4 / 5), h) if w * 5 > h * 4 else (w, int(w * 5 / 4))
    x0 = (w - nw) // 2
    im = im.crop((x0, 0, x0 + nw, nh)).resize((PW, PH), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.0, percent=60, threshold=2))
    im = ImageEnhance.Color(im).enhance(1.04).convert("RGBA")

    L = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    grad = Image.new("L", (1, PH), 0)
    for y in range(PH):
        t = max(0.0, (y - PH * 0.58) / (PH * 0.42))
        grad.putpixel((0, y), int(200 * t ** 1.4))
    L.paste(Image.new("RGBA", (PW, PH), (0, 0, 0, 255)), (0, 0), grad.resize((PW, PH)))
    f, size, lines = A.fit(post["title"], A.SERIF, [88, 80, 72, 64], PW - 140, 2)
    if len(lines) > 2:
        f, size, lines = A.fit(post["title"], A.SERIF, [68, 60, 54], PW - 140, 3)
    lh = int(size * 1.06)
    bottom = PH - 70
    base = [bottom - (len(lines) - 1 - i) * lh for i in range(len(lines))]
    A.shadow_text(L, [(70, y, t) for y, t in zip(base, lines)], f, A.WHITE)
    if post.get("hook"):
        A.pill(L, 72, base[0] - int(size * 0.95) - 22, post["hook"], SAGE)
    fb = A.font(A.MED, 24)
    text = "COZY HOME & GARDEN"
    tw = A.tracked_len(text, fb, 5)
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((PW - tw - 70, 34, PW - 34, 82), 24, fill=(0, 0, 0, 110))
    A.tracked(d, PW - tw - 52, 66, text, fb, (255, 255, 255, 240), 5)
    im.alpha_composite(L)
    im.convert("RGB").save(dst, quality=92)


# ---------------------------------------------------------------- le texte de la publication

def hashtags(post, cfg, theme=None):
    tags = []
    for t in (cfg.get("hashtags_theme", []) if theme else []) + cfg.get("hashtags", []):
        if t not in tags:
            tags.append(t)
    return tags[: cfg.get("max_hashtags", 6)]


def caption(post, cfg, theme=None):
    emoji = random.choice(["🎄", "✨", "🕯️", "❄️"] if theme else ["🌿", "✨", "🏡", "🤍"])
    lines = [f"{post['title']} {emoji}", "", "How to get this look:"]
    lines += [f"• {t}" for t in post["tips"]]
    if post.get("question"):
        lines += ["", post["question"] + " 👇"]
    lines += ["", "Save this for later 🔖 and follow Cozy Home & Garden for daily inspo!", "",
              " ".join(hashtags(post, cfg, theme))]
    return "\n".join(lines)


# ---------------------------------------------------------------- Zernio

def facebook_account(headers, cfg):
    r = requests.get(f"{API}/accounts", headers=headers, timeout=60)
    r.raise_for_status()
    want = cfg.get("zernio_usernames", {}).get("facebook", "Cozy Home & Garden").strip().lower()
    for a in r.json().get("accounts", []):
        if a.get("platform") == "facebook" and want in ((a.get("username") or "").lower(),
                                                         (a.get("displayName") or "").lower()):
            return a
    sys.exit(f"Page Facebook « {want} » introuvable dans Zernio.")


def schedule(headers, account, img, text, post, slot):
    size = os.path.getsize(img)
    name = f"cozyhome-{slot.strftime('%Y%m%d%H')}.jpg"
    p = requests.post(f"{API}/media/presign", headers=headers, timeout=60,
                      json={"filename": name, "contentType": "image/jpeg", "size": size})
    p.raise_for_status()
    p = p.json()
    with open(img, "rb") as fh:
        u = requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300)
    u.raise_for_status()
    body = {"content": text, "title": post["title"],
            "mediaItems": [{"type": "image", "url": p["publicUrl"]}],
            "platforms": [{"platform": "facebook", "accountId": account["_id"], "customContent": text[:5000],
                           "platformSpecificData": {"isAiGenerated": True}}],
            "scheduledFor": slot.strftime("%Y-%m-%dT%H:%M:%SZ"), "timezone": "UTC"}
    h = dict(headers)
    tag = hashlib.md5(post["title"].encode()).hexdigest()[:8]
    h["Idempotency-Key"] = f"cozyhome-{slot.strftime('%Y%m%d%H')}-{tag}"
    r = requests.post(f"{API}/posts", headers=h, json=body, timeout=300)
    if r.status_code in (400, 422) and "isAiGenerated" in r.text:
        # Zernio ne connait pas l'etiquette IA : on publie sans elle plutot que de rater le creneau
        body["platforms"][0].pop("platformSpecificData", None)
        h["Idempotency-Key"] += "-sans-ia"
        r = requests.post(f"{API}/posts", headers=h, json=body, timeout=300)
    if r.status_code not in (200, 201, 207):
        raise RuntimeError(f"Zernio {r.status_code} {r.text[:300]}")
    p2 = r.json().get("post", {})
    # meme photo, meme heure, sur Pinterest (si le compte est branche dans Zernio)
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    PIN.epingler(headers, cfg, p["publicUrl"], "image", post["title"], text,
                 slot.strftime("%Y-%m-%dT%H:%M:%SZ"), h["Idempotency-Key"])
    return p2.get("_id") or p2.get("id")


# ---------------------------------------------------------------- tout ensemble

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=int, default=8, help="combien d'heures a l'avance remplir")
    ap.add_argument("--out", default="build/maison")
    ap.add_argument("--now", action="store_true", help="publie aussi une photo dans les 10 prochaines minutes")
    a = ap.parse_args()
    dry = os.environ.get("DRY_RUN", "false").lower() == "true"
    token = os.environ.get("POLLINATIONS_TOKEN", "").strip()
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    every = max(1, int(cfg.get("every_hours", 2)))
    os.makedirs(a.out, exist_ok=True)
    st = load_state()
    theme = active_theme(cfg)
    idea_list = ideas(theme)
    idx_key = f"next_idea_{theme['name']}" if theme else "next_idea"
    st.setdefault(idx_key, 0)

    now = datetime.datetime.now(datetime.timezone.utc).replace(minute=0, second=0, microsecond=0)
    headers = account = None
    if not dry:
        key = os.environ.get("ZERNIO_API_KEY")
        if not key:
            sys.exit("Il manque le secret ZERNIO_API_KEY.")
        headers = {"Authorization": f"Bearer {key}"}
        account = facebook_account(headers, cfg)

    slots = [now + datetime.timedelta(hours=h) for h in range(1, a.hours + 1)]
    hours_ok = cfg.get("photo_hours_local")  # heures de publication (Toronto), ex. 12 par jour
    if hours_ok:
        slots = [s for s in slots if s.astimezone(TZ).hour in hours_ok]
    else:
        slots = [s for s in slots if s.hour % every == 0]
    if a.now:
        soon = datetime.datetime.now(datetime.timezone.utc).replace(second=0, microsecond=0) + datetime.timedelta(minutes=10)
        slots = [soon] + slots
    slots = [s for s in slots if s.isoformat()[:13] not in st["scheduled"]]
    if dry:
        slots = slots[:2]
    if not slots:
        log("Tous les prochains creneaux sont deja programmes.")
        return

    used = [v.get("title", "") for v in st["scheduled"].values()]
    done = []
    for slot in slots:
        idea = idea_list[st[idx_key] % len(idea_list)]
        st[idx_key] += 1
        local = slot.astimezone(TZ).strftime("%H h %M").replace(" 00", "")
        log(f"{local} : {idea}")
        post = llm_post(idea, token, theme) or fallback_post(idea, theme)
        if post["source"] != "ia":
            log("  texte IA indisponible : texte de secours")
        raw = os.path.join(a.out, f"{slot.strftime('%H%M')}_brut.jpg")
        if not fetch_photo(photo_prompt(post, theme), raw, token):
            log("  ::warning::Pas de photo de Pollinations, je saute ce creneau.")
            continue
        img = os.path.join(a.out, f"{slot.strftime('%Y%m%d_%H%M')}.jpg")
        compose(raw, img, post, watermark=not token)
        text = caption(post, cfg, theme)
        with open(img[:-4] + ".txt", "w", encoding="utf-8") as fh:
            fh.write(text)
        entry = {"title": post["title"], "idea": idea, "source": post["source"], "local": local,
                 "theme": theme["name"] if theme else ""}
        if not dry:
            try:
                entry["zernio_post_id"] = schedule(headers, account, img, text, post, slot)
            except Exception as e:
                log(f"  ::warning::Programmation ratee : {e}")
                continue
            st["scheduled"][slot.isoformat()[:13]] = entry
            save_state(st)
        used.append(post["title"])
        done.append((entry, img, text))
        log(f"  ok : {post['title']}")

    if not dry:
        save_state(st)
    if not done:
        C.say("❌ Cozy Home & Garden : aucune photo n'a pu être faite cette fois. Le robot réessaie au prochain passage.")
        sys.exit("Aucune photo faite.")

    if dry:
        entry, img, text = done[0]
        cid = C.chat_id()
        if cid and os.environ.get("TELEGRAM_BOT_TOKEN"):
            with open(img, "rb") as fh:
                C.tg("sendPhoto", data={"chat_id": cid, "caption": ("🧪 Cozy Home & Garden, photo test, pas publiée.\n\n" + text)[:1000]},
                     files={"photo": ("photo.jpg", fh, "image/jpeg")})
        with open(os.path.join(a.out, "apercu.jpg"), "wb") as out, open(img, "rb") as fh:
            out.write(fh.read())
        log("Test : photo envoyee sur Telegram, rien n'est programme.")
        return
    lines = [f"🏡 Cozy Home & Garden : {len(done)} photo(s) programmée(s)"]
    lines += [f"• {e['local']} : {e['title']}" for e, _, _ in done]
    C.say("\n".join(lines))


if __name__ == "__main__":
    main()
