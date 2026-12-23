#!/usr/bin/env python3
"""
Cozy Home & Garden : Reels « Avant / Apres », 2 par jour (heures dans maison/config.json, reel_hours_local).

Pour chaque heure libre des prochaines heures :
  - choisit une piece et un style (liste plus bas, dans un ordre fixe, on avance d'une idee a chaque Reel),
  - fait la photo AVANT (piece vide) puis la photo APRES (meme piece retouchee par l'IA, 5 petits changements),
  - monte un Reel de 11 s : avant, balayage, apres, les 5 changements, bouton FOLLOW anime apres la revelation,
    carte de fin « Save this / + FOLLOW »,
  - le programme dans Zernio (Reel + Story Facebook a la meme heure, etiquette IA) et previent sur Telegram.

Usage : python maison/reels_avant_apres.py --hours 30 --out build/reels
Variables : ZERNIO_API_KEY, POLLINATIONS_TOKEN, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, DRY_RUN (true = rien n'est programme)
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import random
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

import requests
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "recettes"))
import anna_ai as A  # noqa: E402  polices, cartes, musique
import clips as C  # noqa: E402  Telegram
import demo_avant_apres as D  # noqa: E402  photos IA, zoom, etiquettes
import pinterest as PIN  # noqa: E402  Pinterest via Zernio

TZ = ZoneInfo("America/Toronto")
API = "https://zernio.com/api/v1"
CONFIG = os.path.join(HERE, "config.json")
STATE = os.path.join(ROOT, "state", "maison_reels.json")
W, H, FPS, DUR = D.W, D.H, D.FPS, 11.0
SAGE, GREY = D.SAGE, D.GREY
BLUE, BLUE_DARK = (24, 119, 242), (14, 86, 190)
T_END = 8.7

# ---------------------------------------------------------------- les idees

BARE = ("The space is bare and plain: empty walls, no decorations, no plants, no rug, no cushions, "
        "flat cold daylight. Realistic real estate photo, ultra detailed, no text, no letters, no watermark, no people")

ROOMS = {
    "living": ("living room", "a small apartment living room, a grey fabric sofa against a white wall, a wooden floor, "
                              "a window on the left, a low wooden coffee table, vertical photo taken from the doorway"),
    "bedroom": ("bedroom", "a small bedroom, a double bed with plain white sheets against a white wall, a wooden floor, "
                           "a window with no curtains, a small nightstand, vertical photo taken from the doorway"),
    "entry": ("entryway", "a narrow apartment entryway, white walls, a wooden floor, a plain front door, "
                          "a bare wall with a simple bench, vertical photo"),
    "dining": ("dining room", "a small dining room, a plain wooden table with four chairs, white walls, a window, "
                              "a wooden floor, a bare ceiling light, vertical photo"),
    "office": ("home office", "a small home office corner, a plain white desk and a chair against a white wall, "
                              "a wooden floor, a window on the side, vertical photo"),
    "nook": ("reading corner", "an empty corner of a living room next to a big window, white walls, a wooden floor, "
                               "one plain armchair, vertical photo"),
    "kitchen": ("kitchen corner", "a small kitchen with white cabinets and a plain counter, white walls, "
                                  "a window over the sink, a small round table with two chairs, vertical photo"),
    "bath": ("bathroom", "a small bathroom with white tiles, a white sink with a plain mirror, a white bathtub "
                         "with a plain white shower curtain, vertical photo"),
    "balcony": ("balcony", "a small apartment balcony, a grey concrete floor, a metal railing, a plain white wall, "
                           "one folding chair, city view, vertical photo"),
    "patio": ("backyard", "a small backyard patio, grey concrete slabs, a plain wooden fence, a white plastic table "
                          "with two chairs, some grass, vertical photo"),
    "porch": ("front porch", "a small front porch, wooden steps, a plain front door, a grey wall, a bare concrete "
                             "floor, vertical photo"),
}

STYLES = {
    "cozy": ("cozy", ["Warm table lamp", "Chunky knit throw", "Soft woven rug", "Linen curtains", "Plants and candles"],
             "a warm table lamp, a cream chunky knit throw, a soft beige woven rug, linen curtains, green plants and "
             "a few candles; warm evening light"),
    "scandi": ("Scandinavian", ["Light wood touches", "White linen", "Sheepskin throw", "Simple wall art", "Green plants"],
               "light wood accessories, white linen textiles, a sheepskin throw, simple black and white wall art, "
               "a few green plants; soft bright daylight"),
    "boho": ("boho", ["Rattan pieces", "Macrame wall hanging", "Patterned rug", "Floor cushions", "Hanging plants"],
             "rattan accessories, a macrame wall hanging, a patterned rug, colorful floor cushions, hanging plants; "
             "warm golden light"),
    "japandi": ("japandi", ["Paper lantern lamp", "Earth-tone linen", "Branches in a vase", "Jute rug", "Ceramic pieces"],
                "a paper lantern lamp, earth-tone linen textiles, dried branches in a tall vase, a natural jute rug, "
                "handmade ceramic pieces; calm soft light"),
    "cottage": ("cottage", ["Floral cushions", "Vintage frames", "Lace curtains", "Fresh flowers", "Wooden tray"],
                "floral cushions, vintage picture frames, lace curtains, a vase of fresh flowers, a rustic wooden "
                "tray; soft morning light"),
    "modern": ("modern", ["Arc floor lamp", "Abstract art print", "Textured cushions", "Round mirror", "One big plant"],
               "a black arc floor lamp, a large abstract art print, textured neutral cushions, a round mirror, "
               "one big potted plant; clean bright light"),
    "farm": ("farmhouse", ["Wood shelf", "Woven baskets", "Plaid throw", "Flowers in a jar", "Black lantern"],
             "a rustic wood shelf, woven baskets, a plaid throw, flowers in a glass jar, a black metal lantern; "
             "warm afternoon light"),
    "spa": ("spa", ["Bamboo bath tray", "Fluffy white towels", "Eucalyptus bunch", "Candles", "Woven basket"],
            "a bamboo bath tray, fluffy white towels, a bunch of eucalyptus, a few lit candles, a woven basket; "
            "soft warm light"),
    "garden": ("garden", ["Big potted plants", "Hanging planters", "Outdoor rug", "String lights", "Comfy cushions"],
               "big potted green plants, hanging planters, an outdoor rug, warm string lights, comfy outdoor "
               "cushions; golden hour light"),
    "terrace": ("terrace", ["Bistro set", "Lantern lights", "Flower boxes", "Outdoor rug", "Herb pots"],
                "a small wooden bistro table and chairs, lantern lights, flower boxes full of flowers, an outdoor "
                "rug, potted herbs; warm sunset light"),
}

FIT = {  # quels styles vont avec quelle piece
    "living": ["cozy", "scandi", "boho", "japandi", "modern", "farm", "cottage"],
    "bedroom": ["cozy", "scandi", "boho", "japandi", "cottage", "modern"],
    "entry": ["scandi", "farm", "modern", "boho"],
    "dining": ["farm", "scandi", "cottage", "modern"],
    "office": ["scandi", "modern", "japandi", "boho"],
    "nook": ["cozy", "boho", "cottage", "japandi"],
    "kitchen": ["farm", "cottage", "scandi"],
    "bath": ["spa", "japandi", "scandi"],
    "balcony": ["garden", "boho", "terrace"],
    "patio": ["garden", "terrace", "boho"],
    "porch": ["farm", "garden", "cottage"],
}


def all_ideas():
    out = [(r, s) for r in FIT for s in FIT[r]]
    random.Random(2026).shuffle(out)  # ordre fixe, pieces melangees
    return out


def idea(room, style):
    rname, rdesc = ROOMS[room]
    sname, changes, sdesc = STYLES[style]
    return {
        "key": f"{room}-{style}",
        "room": rname, "style": sname, "changes": changes,
        "before": f"{rdesc}. {BARE}",
        "edit": (f"Keep exactly the same room, same walls, same floor, same window, same furniture and the same "
                 f"camera angle. Only add these decor touches: {sdesc}. Realistic interior photo, ultra detailed, "
                 f"no text, no letters, no watermark, no people"),
        "after": (f"{rdesc}. Styled in a {sname} way with {sdesc}. Interior design magazine photo, realistic, "
                  f"ultra detailed, no text, no letters, no watermark, no people"),
        "title": f"{A.title(rname)} makeover: 5 small {sname} changes",
    }


# ---------------------------------------------------------------- photos

def make_photos(it, work, token):
    before, after = os.path.join(work, "avant.jpg"), os.path.join(work, "apres.jpg")
    seed = random.randint(1, 10 ** 6)
    D.log("Photo AVANT")
    if not D.get(D.image_url(it["before"], "flux", seed, token), before, token):
        raise RuntimeError("pas de photo avant")
    method, url = "meme graine", None
    try:
        url = D.host(before)
    except Exception as e:
        D.log(f"  hebergement de la photo avant rate : {e}")
    if url:
        for model in D.edit_models(token):
            D.log(f"Photo APRES, retouche avec {model}")
            time.sleep(16)
            if D.get(D.image_url(it["edit"], model, seed, token, "&image=" + requests.utils.quote(url, safe="")),
                     after, token, tries=2):
                method = f"retouche {model}"
                break
    if method == "meme graine":
        D.log("Photo APRES, meme graine")
        time.sleep(16)
        if not D.get(D.image_url(it["after"], "flux", seed, token), after, token):
            raise RuntimeError("pas de photo apres")
    D.log(f"Methode : {method}")
    return before, after, method


# ---------------------------------------------------------------- dessins

def list_layer(changes, n):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if n <= 0:
        return L
    f, fn = A.font(A.SEMI, 32), A.font(A.SEMI, 26)
    x0, row = 70, 66
    y0 = D.BOTTOM - 20 - row * 5
    A.card(L, (x0 - 10, y0 - 66, D.SAFE_R - 60, D.BOTTOM), radius=30, alpha=228)
    d = ImageDraw.Draw(L)
    d.text((x0 + 22, y0 - 24), "5 SMALL CHANGES", font=A.font(A.MED, 22), fill=SAGE + (255,), anchor="ls")
    for i in range(min(n, 5)):
        y = y0 + 36 + i * row
        d.ellipse((x0 + 18, y - 34, x0 + 62, y + 10), fill=SAGE + (255,))
        d.text((x0 + 40, y - 12), str(i + 1), font=fn, fill=A.WHITE, anchor="mm")
        d.text((x0 + 82, y), changes[i], font=f, fill=A.INK + (255,), anchor="ls")
    return L


def plus(d, cx, cy, s, color, w=7):
    d.line((cx - s, cy, cx + s, cy), fill=color, width=w)
    d.line((cx, cy - s, cx, cy + s), fill=color, width=w)


def check(d, cx, cy, s, color, w=7):
    d.line((cx - s, cy, cx - s * 0.3, cy + s * 0.7, cx + s, cy - s * 0.7), fill=color, width=w, joint="curve")


def follow_button(scale, following, w=330, h=86):
    """Le bouton « + FOLLOW » (ou « FOLLOWING ») sur un calque transparent, a l'echelle demandee."""
    S = 2  # dessine en grand puis reduit : bords lisses
    bw, bh = int(w * S), int(h * S)
    pad = 30 * S
    im = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 10 * S, pad + bw, pad + bh + 10 * S), bh // 2, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12 * S)))
    d = ImageDraw.Draw(im)
    fill = (255, 255, 255, 255) if following else BLUE + (255,)
    ink = BLUE_DARK + (255,) if following else (255, 255, 255, 255)
    d.rounded_rectangle((pad, pad, pad + bw, pad + bh), bh // 2, fill=fill,
                        outline=(255, 255, 255, 255), width=4 * S)
    text = "FOLLOWING" if following else "FOLLOW"
    f = A.font(A.SEMI, int(38 * S))
    tw = A.tracked_len(text, f, 3 * S)
    icon = 30 * S
    x = pad + (bw - (icon + 18 * S + tw)) / 2
    cy = pad + bh / 2
    (check if following else plus)(d, x + icon / 2, cy, icon / 2, ink, w=7 * S)
    A.tracked(d, x + icon + 18 * S, cy + 14 * S, text, f, ink, 3 * S)
    out = im.resize((int(im.width * scale / S), int(im.height * scale / S)), Image.LANCZOS)
    return out


def finger(layer, cx, cy, press):
    """Le doigt qui tape : un rond blanc qui s'enfonce (press de 0 a 1)."""
    r = int(34 - 8 * press)
    d = ImageDraw.Draw(layer)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 215), outline=(0, 0, 0, 90), width=3)


def ripple(layer, cx, cy, p):
    if not 0 < p < 1:
        return
    r = int(30 + 120 * p)
    a = int(220 * (1 - p))
    ImageDraw.Draw(layer).ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, a), width=6)


def follow_overlay(im, t, cx, cy, t0, tap, t_out):
    """Bouton qui surgit a t0, pulse, se fait taper a tap, devient FOLLOWING, part a t_out."""
    if t < t0 or t >= t_out:
        return
    k = (t - t0) / 0.35
    pop = 1.0 if k >= 1 else max(0.01, 1 + 0.18 * math.sin(k * math.pi) - (1 - k) * 0.9)
    pulse = 1 + 0.05 * math.sin((t - t0) * 2 * math.pi * 1.6) if t < tap else 1.0
    press = max(0.0, 1 - abs(t - tap) / 0.12) if abs(t - tap) < 0.12 else 0.0
    scale = pop * pulse * (1 - 0.08 * press)
    fade = min(1.0, (t_out - t) / 0.25)
    b = follow_button(scale, t >= tap + 0.05)
    if fade < 1:
        b.putalpha(b.getchannel("A").point(lambda v: int(v * fade)))
    im.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ripple(L, cx + 40, cy + 10, (t - tap) / 0.6)
    if tap - 0.55 <= t <= tap + 0.35:  # le doigt arrive d'en bas a droite, tape, repart
        if t < tap:
            p = D.ease((t - (tap - 0.55)) / 0.55)
            fx, fy = cx + 40 + (1 - p) * 220, cy + 10 + (1 - p) * 300
        else:
            p = D.ease((t - tap) / 0.35)
            fx, fy = cx + 40 + p * 160, cy + 10 + p * 220
        finger(L, int(fx), int(fy), press)
    im.alpha_composite(L)


def end_layer():
    L = Image.new("RGBA", (W, H), (20, 16, 12, 130))
    A.card(L, (110, 640, W - 110, 1300), radius=40, alpha=246)
    fs, fm = A.font(A.SERIF, 92), A.font(A.MED, 34)
    d = ImageDraw.Draw(L)
    for i, t in enumerate(["Save this", "for later"]):
        d.text(((W - fs.getlength(t)) / 2, 790 + i * 104), t, font=fs, fill=A.INK + (255,), anchor="ls")
    t = "A new makeover every day"
    d.text(((W - fm.getlength(t)) / 2, 1250), t, font=fm, fill=SAGE + (255,), anchor="ls")
    return L


def frame(t, B, Af, tops, labs, lists, end):
    T1, T2 = 2.6, 3.5
    if t < T1:
        im = D.view(B, 1.0 + 0.03 * t / T1)
    elif t < T2:
        p = D.ease((t - T1) / (T2 - T1))
        b, a = D.view(B, 1.03), D.view(Af, 1.03)
        cut = round(W * p)
        im = b.copy()
        im.paste(a.crop((0, 0, cut, H)), (0, 0))
        ImageDraw.Draw(im).rectangle((cut - 4, 0, cut + 4, H), fill=(255, 255, 255))
    else:
        im = D.view(Af, 1.03 + 0.05 * (t - T2) / (DUR - T2))
    im = im.convert("RGBA")
    im.alpha_composite(tops[0] if t < T2 else tops[1])
    if t < T1 + 0.2:
        im.alpha_composite(labs[0])
    elif t >= T2 - 0.1:
        im.alpha_composite(labs[1])
    if 4.6 <= t < T_END:
        im.alpha_composite(lists[min(5, int((t - 4.6) / 0.5) + 1)])
    # bouton FOLLOW apres la revelation (pas au debut : on ne fait pas fuir avant l'apres), a droite de AFTER
    follow_overlay(im, t, 720, 438, 3.9, 5.4, T_END)
    if t >= T_END:
        e = end.copy()
        e.putalpha(e.getchannel("A").point(lambda v: int(v * D.ease((t - T_END) / 0.35))))
        im.alpha_composite(e)
        follow_overlay(im, t, W // 2, 1080, T_END + 0.25, T_END + 1.25, DUR + 1)
    return im.convert("RGB")


def reel(it, before, after, out, work):
    B, Af = D.prep(before), D.prep(after)
    room = it["room"]
    tops = [D.top_layer([f"Same {room}.", "Watch this..."]), D.top_layer(["5 small changes", f"{it['style']} style"])]
    labs = []
    for text, col in (("BEFORE", GREY), ("AFTER", SAGE)):
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        D.label(L, text, col)
        labs.append(L)
    lists = [list_layer(it["changes"], n) for n in range(6)]
    end = end_layer()
    wav = os.path.join(work, "musique.wav")
    A.music(wav, DUR, random.randint(1, 999))
    silent = out[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    keys = {int(s * FPS): s for s in (1.0, 3.05, 4.2, 5.45, 7.5, 10.2)}
    sheet = []
    for i in range(int(DUR * FPS)):
        im = frame(i / FPS, B, Af, tops, labs, lists, end)
        p.stdin.write(im.tobytes())
        if i in keys:
            sheet.append(im.resize((W // 3, H // 3)))
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg a echoue")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                   check=True)
    os.remove(silent)
    cs = Image.new("RGB", (len(sheet) * (W // 3 + 12) + 12, H // 3 + 24), D.CREAM)
    for k, s in enumerate(sheet):
        cs.paste(s, (12 + k * (W // 3 + 12), 12))
    cs.save(out[:-4] + "_planche.jpg", quality=86)


# ---------------------------------------------------------------- texte et Zernio

def caption(it):
    lines = [f"{it['title']} ✨", "", f"Same {it['room']}, 5 small changes:"]
    lines += [f"{i}. {c}" for i, c in enumerate(it["changes"], 1)]
    lines += ["", "Which change would you try first in your home? 👇", "",
              "Follow Cozy Home & Garden for a new makeover every day! 🏡", "",
              "#beforeandafter #homemakeover #homedecor #cozyhome #interiordesign #decorideas"]
    return "\n".join(lines)


def account(headers, cfg):
    r = requests.get(f"{API}/accounts", headers=headers, timeout=60)
    r.raise_for_status()
    want = cfg.get("zernio_usernames", {}).get("facebook", "Cozy Home & Garden").strip().lower()
    for a in r.json().get("accounts", []):
        if a.get("platform") == "facebook" and want in ((a.get("username") or "").lower(),
                                                         (a.get("displayName") or "").lower()):
            return a
    sys.exit(f"Page Facebook « {want} » introuvable dans Zernio.")


def upload(headers, path, name):
    p = requests.post(f"{API}/media/presign", headers=headers, timeout=60,
                      json={"filename": name, "contentType": "video/mp4", "size": os.path.getsize(path)})
    p.raise_for_status()
    p = p.json()
    with open(path, "rb") as fh:
        requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "video/mp4"}, timeout=600).raise_for_status()
    return p["publicUrl"]


def post(headers, acc, url, text, title, when, kind, key):
    psd = {"contentType": kind}
    if kind == "reel":
        psd.update({"title": title[:255], "isAiGenerated": True})
    body = {"content": text if kind == "reel" else title, "title": title if kind == "reel" else "",
            "mediaItems": [{"type": "video", "url": url}],
            "platforms": [{"platform": "facebook", "accountId": acc["_id"],
                           "customContent": (text if kind == "reel" else title)[:5000], "platformSpecificData": psd}],
            "scheduledFor": when.strftime("%Y-%m-%dT%H:%M:%SZ"), "timezone": "UTC"}
    h = dict(headers)
    h["Idempotency-Key"] = key
    r = requests.post(f"{API}/posts", headers=h, json=body, timeout=600)
    if r.status_code in (400, 422) and "isAiGenerated" in r.text:
        psd.pop("isAiGenerated", None)
        h["Idempotency-Key"] += "-sans-ia"
        r = requests.post(f"{API}/posts", headers=h, json=body, timeout=600)
    D.log(f"  {kind}, reponse Zernio : {r.status_code} {r.text[:200]}")
    if r.status_code not in (200, 201, 207):
        raise RuntimeError(f"Zernio {r.status_code}")
    p = r.json().get("post", {})
    return p.get("_id") or p.get("id")


# ---------------------------------------------------------------- tout ensemble

def load_state():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    return {"next": 0, "scheduled": {}}


def save_state(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=int, default=30, help="combien d'heures a l'avance remplir")
    ap.add_argument("--out", default="build/reels")
    a = ap.parse_args()
    dry = os.environ.get("DRY_RUN", "false").lower() == "true"
    token = os.environ.get("POLLINATIONS_TOKEN", "").strip()
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    os.makedirs(a.out, exist_ok=True)
    st = load_state()
    hours = cfg.get("reel_hours_local", [12, 17])
    now = datetime.datetime.now(TZ)
    slots = []
    for d in range(3):
        day = (now + datetime.timedelta(days=d)).date()
        for hh in hours:
            s = datetime.datetime(day.year, day.month, day.day, hh, 0, tzinfo=TZ)
            if now + datetime.timedelta(minutes=20) < s <= now + datetime.timedelta(hours=a.hours):
                slots.append(s)
    slots = [s for s in slots if s.strftime("%Y-%m-%d %H:%M") not in st["scheduled"]]
    if dry:
        slots = [now + datetime.timedelta(hours=1)]
    if not slots:
        D.log("Les prochains Reels sont deja programmes.")
        return
    headers = acc = None
    if not dry:
        key = os.environ.get("ZERNIO_API_KEY") or sys.exit("Il manque le secret ZERNIO_API_KEY.")
        headers = {"Authorization": f"Bearer {key}"}
        acc = account(headers, cfg)
    ideas = all_ideas()
    done = []
    for slot in slots:
        room, style = ideas[st["next"] % len(ideas)]
        it = idea(room, style)
        local = slot.strftime("%Y-%m-%d %H:%M")
        D.log(f"{local} : {it['title']}")
        work = os.path.join(a.out, slot.strftime("%Y%m%d_%H%M"))
        os.makedirs(work, exist_ok=True)
        try:
            before, after, method = make_photos(it, work, token)
            vid = os.path.join(work, "reel.mp4")
            reel(it, before, after, vid, work)
        except Exception as e:
            D.log(f"::warning::Reel rate pour {local} : {e}")
            continue
        entry = {"title": it["title"], "idea": it["key"], "methode": method}
        if not dry:
            try:
                url = upload(headers, vid, f"cozyhome-avantapres-{slot.strftime('%Y%m%d%H%M')}.mp4")
                when = slot.astimezone(datetime.timezone.utc)
                tag = hashlib.md5(it["key"].encode()).hexdigest()[:8]
                base = f"cozyhome-avantapres-{slot.strftime('%Y%m%d%H%M')}-{tag}"
                entry["zernio_post_id"] = post(headers, acc, url, caption(it), it["title"], when, "reel", base)
                try:
                    entry["story_post_id"] = post(headers, acc, url, caption(it), it["title"], when, "story",
                                                  base + "-story")
                except Exception as e:
                    D.log(f"  ::warning::Story pas programmee : {e}")
                try:  # le meme Reel sur Pinterest, couverture prise vers la fin (la piece finie)
                    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                         "-of", "csv=p=0", vid]).decode().strip() or 0)
                    pid = PIN.epingler(headers, cfg, url, "video", it["title"], caption(it),
                                       when.strftime("%Y-%m-%dT%H:%M:%SZ"), base, cover_time=max(0.0, dur * 0.8))
                    if pid:
                        entry["pinterest_post_id"] = pid
                except Exception as e:
                    D.log(f"  ::warning::Pinterest pas programme : {e}")
            except Exception as e:
                D.log(f"::warning::Programmation ratee pour {local} : {e}")
                continue
            st["scheduled"][local] = entry
        st["next"] += 1
        save_state(st) if not dry else None
        done.append((slot, it, vid))
        D.log(f"  ok : {it['title']} ({method})")
    if done:  # un apercu dans le depot pour verifier sans telecharger
        os.makedirs(os.path.join(HERE, "apercu"), exist_ok=True)
        planche = done[0][2][:-4] + "_planche.jpg"
        if os.path.exists(planche):
            Image.open(planche).save(os.path.join(HERE, "apercu", "reel-avant-apres-planche.jpg"), quality=86)
    cid = C.chat_id()
    if done and cid and os.environ.get("TELEGRAM_BOT_TOKEN"):
        if dry:
            slot, it, vid = done[0]
            with open(vid, "rb") as fh:
                C.tg("sendVideo", data={"chat_id": cid, "supports_streaming": "true", "width": W, "height": H,
                                        "caption": f"🎬 Cozy : essai Reel Avant / Apres, pas publie.\n{it['title']}"},
                     files={"video": ("avant_apres.mp4", fh, "video/mp4")})
        else:
            lines = [f"🎬 Cozy Home & Garden : {len(done)} Reel(s) Avant / Apres programme(s)"]
            lines += [f"• {s.strftime('%d/%m %H h')} : {it['title']}" for s, it, _ in done]
            C.say("\n".join(lines))


if __name__ == "__main__":
    main()
