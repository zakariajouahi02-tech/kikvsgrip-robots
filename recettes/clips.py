#!/usr/bin/env python3
"""
Anna Recipes, facon Nid Academy : tu fais les clips dans Google Flow, le robot fait le reste.

1. Le robot t'envoie sur Telegram la prochaine recette (mot-cle de l'Excel) avec les prompts Google Flow.
2. Tu envoies tes clips (videos) au bot Telegram, dans l'ordre : le plat, la preparation, la bouchee.
3. Au prochain passage, le robot monte la video : titre, petit logo Anna Recipes sur le filigrane,
   carte de fin et musique douce, puis la publie sur Facebook, coche l'Excel et t'envoie la suivante.

Commandes :
  python recettes/clips.py intake --meta build/meta.json   lit les clips recus sur Telegram
  python recettes/clips.py build  --out build              monte la video si les clips sont prets
  python recettes/clips.py done   --out build              apres publication : range les clips utilises
  python recettes/clips.py brief  --out build              envoie la prochaine recette a faire

Variables : TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (optionnel), DRY_RUN, GITHUB_OUTPUT (fourni par GitHub).
"""
import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time

import requests
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import anna_ai as A  # noqa: E402  (textes, polices, musique)

STATE = os.path.join(ROOT, "state", "clips.json")
CHAT_FILE = os.path.join(ROOT, "state", "telegram.json")
WAIT_MINUTES = 15          # attend 15 min apres le dernier clip, au cas ou d'autres arrivent
MAX_BYTES = 20 * 1024 * 1024  # limite de Telegram pour qu'un bot telecharge un fichier
W, H = A.W, A.H


def log(msg):
    print(msg, flush=True)


def load_state():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    return {"offset": 0, "clips": [], "briefed": []}


def save_state(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)


def tg(method, **kw):
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        return None
    r = None
    for attempt in range(4):  # la connexion a Telegram coupe parfois : on reessaie avant d'abandonner
        try:
            r = requests.post(f"https://api.telegram.org/bot{token}/{method}", timeout=120, **kw)
            break
        except requests.RequestException as e:
            log(f"Telegram {method}, essai {attempt + 1} : {str(e)[:200]}")
            time.sleep(10 * (attempt + 1))
    if r is None:
        log(f"::warning::Telegram {method} injoignable apres 4 essais, on continue sans.")
        return None
    if not r.ok:
        log(f"::warning::Telegram {method} : {r.status_code} {r.text[:300]}")
        return None
    return r.json().get("result")


def chat_id():
    if os.environ.get("TELEGRAM_CHAT_ID"):
        return str(os.environ["TELEGRAM_CHAT_ID"]).strip()
    if os.path.exists(CHAT_FILE):
        with open(CHAT_FILE, encoding="utf-8") as fh:
            return str(json.load(fh).get("chat_id") or "") or None
    return None


def say(text):
    cid = chat_id()
    if cid:
        tg("sendMessage", json={"chat_id": cid, "text": text, "disable_web_page_preview": True})


def output(name, value):
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(f"{name}={value}\n")


# ---------------------------------------------------------------- 1. lire les clips recus

def intake(meta_path):
    st = load_state()
    with open(meta_path, encoding="utf-8") as fh:
        meta = json.load(fh)
    me = chat_id()
    updates = []
    if os.environ.get("TELEGRAM_BOT_TOKEN"):
        updates = tg("getUpdates", json={"offset": st.get("offset", 0), "timeout": 0,
                                         "allowed_updates": ["message"]}) or []
    else:
        log("Pas de TELEGRAM_BOT_TOKEN : je ne lis pas Telegram.")
    new, too_big = 0, 0
    for u in updates:
        st["offset"] = max(st.get("offset", 0), u["update_id"] + 1)
        msg = u.get("message") or {}
        if me and str(msg.get("chat", {}).get("id")) != me:
            continue  # seulement tes messages
        vid = msg.get("video")
        doc = msg.get("document") or {}
        if not vid and str(doc.get("mime_type", "")).startswith("video/"):
            vid = doc
        if not vid:
            continue
        if vid.get("file_size", 0) > MAX_BYTES:
            too_big += 1
            continue
        if any(c["file_unique_id"] == vid["file_unique_id"] for c in st["clips"]):
            continue
        st["clips"].append({"file_id": vid["file_id"], "file_unique_id": vid["file_unique_id"],
                            "row": meta["row"], "recipe": meta["recipe"], "date": msg.get("date", int(time.time())),
                            "size": vid.get("file_size", 0), "used": False})
        new += 1
    # Clips donnes par adresse web (lancement a la main, champ « clips ») : prets tout de suite
    for url in (os.environ.get("CLIP_URLS") or "").split():
        uid = "url:" + hashlib.md5(url.encode()).hexdigest()[:16]
        if any(c["file_unique_id"] == uid for c in st["clips"]):
            continue
        st["clips"].append({"url": url, "file_id": "", "file_unique_id": uid, "row": meta["row"],
                            "recipe": meta["recipe"], "date": int(time.time()) - (WAIT_MINUTES + 1) * 60,
                            "size": 0, "used": False})
        new += 1
    save_state(st)
    mine = [c for c in st["clips"] if c["row"] == meta["row"] and not c["used"]]
    log(f"Clips recus : {new} nouveaux, {len(mine)} en attente pour « {meta['keyword']} »")
    if new:
        say(f"🎬 Reçu ! {len(mine)} clip(s) pour « {A.title(meta['recipe'].replace('-', ' '))} ». "
            f"La vidéo part au prochain passage du robot.")
    if too_big:
        say("⚠️ Un clip fait plus de 20 Mo, Telegram le bloque pour le robot. "
            "Exporte-le en 720p ou coupe-le, puis renvoie-le.")


# ---------------------------------------------------------------- 2. monter la video

def badge_png(path):
    """Petit logo Anna Recipes en bas a droite, par-dessus le filigrane Veo."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = A.font(A.SERIF, 38)
    text = "Anna Recipes"
    tw = f.getlength(text)
    x1, y1 = W - 26, H - 30
    box = (x1 - tw - 56, y1 - 74, x1, y1)
    ImageDraw.Draw(L).rounded_rectangle(box, 37, fill=A.CREAM + (250,))
    ImageDraw.Draw(L).text((box[0] + 28, y1 - 24), text, font=f, fill=A.INK, anchor="ls")
    L.save(path)


def has_audio(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", path], capture_output=True, text=True)
    return bool(out.stdout.strip())


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True)
    return float(out.stdout.strip())


def run(cmd):
    r = subprocess.run(cmd)
    if r.returncode:
        sys.exit(f"FFmpeg a echoue : {' '.join(cmd[:6])}...")


def normalize(src, dst):
    """Met chaque clip au meme format : 1080x1920 vertical, 30 images/s, son stereo."""
    fill = ("[0:v]split[a][b];"
            "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2[bg];"
            "[b]scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos[fg];"
            "[bg][fg]overlay=(W-w)/2:(H-h)/2,fps=30,format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", src]
    if has_audio(src):
        cmd += ["-filter_complex", fill, "-map", "[v]", "-map", "0:a:0"]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-filter_complex", fill,
                "-map", "[v]", "-map", "1:a", "-shortest"]
    tmp = dst[:-4] + ".part.mp4"
    run(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-ar", "44100",
               "-ac", "2", "-b:a", "160k", tmp])
    os.replace(tmp, dst)


def download(clip, dst):
    url = clip.get("url") or ""
    if url and not url.startswith("http"):  # fichier deja dans le depot (test)
        src = os.path.join(ROOT, url)
        if not os.path.exists(src):
            log(f"::warning::Fichier introuvable dans le depot : {url}")
            return False
        with open(src, "rb") as a, open(dst, "wb") as b:
            b.write(a.read())
        return True
    if url:
        r = requests.get(clip["url"], timeout=300)
        if not r.ok or len(r.content) < 10000:
            log(f"::warning::Adresse du clip refusee : {r.status_code}")
            return False
        with open(dst, "wb") as fh:
            fh.write(r.content)
        return True
    info = tg("getFile", json={"file_id": clip["file_id"]})
    if not info:
        return False
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    r = requests.get(f"https://api.telegram.org/file/bot{token}/{info['file_path']}", timeout=300)
    if not r.ok:
        return False
    with open(dst, "wb") as fh:
        fh.write(r.content)
    return True


def build(out):
    with open(os.path.join(out, "meta.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    with open(os.path.join(out, "recipe.json"), encoding="utf-8") as fh:
        rec = json.load(fh)
    st = load_state()
    mine = sorted([c for c in st["clips"] if c["row"] == meta["row"] and not c["used"]], key=lambda c: c["date"])
    if not mine:
        log(f"Pas encore de clip pour « {meta['keyword']} » : rien a publier cette fois.")
        output("ready", "false")
        return
    age = (time.time() - max(c["date"] for c in mine)) / 60
    if age < WAIT_MINUTES:
        log(f"Dernier clip recu il y a {age:.0f} min : j'attends le prochain passage au cas ou d'autres arrivent.")
        output("ready", "false")
        return

    work = os.path.join(out, "clips")
    os.makedirs(work, exist_ok=True)
    parts = []
    for k, c in enumerate(mine):
        raw = os.path.join(work, f"brut_{k:02d}.mp4")
        if not download(c, raw):
            log(f"::warning::Impossible de telecharger le clip {k + 1}, je le saute.")
            continue
        norm = os.path.join(work, f"clip_{k:02d}.mp4")
        normalize(raw, norm)
        parts.append(norm)
        log(f"Clip {k + 1}/{len(mine)} pret ({duration(norm):.1f} s)")
    if not parts:
        sys.exit("Aucun clip n'a pu etre telecharge depuis Telegram.")

    lst = os.path.join(work, "liste.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    joined = os.path.join(work, "ensemble.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    total = duration(joined)

    acc = A.ACCENT.get(rec.get("season", "any"), A.ACCENT["any"])
    hero, final, badge = (os.path.join(work, n) for n in ("titre.png", "fin.png", "logo.png"))
    A.ov_hero(rec, acc).save(hero)
    A.ov_final(rec, acc).save(final)
    badge_png(badge)
    wav = os.path.join(work, "musique.wav")
    A.music(wav, total, int(meta["row"]) * 7919)

    t_end = max(0.0, total - 3.0)
    graph = (f"[1:v]format=rgba,fade=in:st=0.3:d=0.4:alpha=1,fade=out:st=3.0:d=0.4:alpha=1[t];"
             f"[2:v]format=rgba,fade=in:st=0:d=0.4:alpha=1,setpts=PTS+{t_end:.3f}/TB[f];"
             f"[0:v][t]overlay=0:0:eof_action=pass[v1];"
             f"[v1][f]overlay=0:0:eof_action=pass[v2];"
             f"[v2][3:v]overlay=0:0,format=yuv420p[v];"
             f"[0:a]volume=1.0[a0];[4:a]volume=0.22[m];[a0][m]amix=inputs=2:duration=first:normalize=0[a]")
    tmp = os.path.join(out, "episode.part.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", joined,
         "-loop", "1", "-t", "3.4", "-i", hero,
         "-loop", "1", "-t", "3.0", "-i", final,
         "-loop", "1", "-t", f"{total:.3f}", "-i", badge,
         "-i", wav, "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "160k",
         "-t", f"{total:.3f}", "-movflags", "+faststart", tmp])
    os.replace(tmp, os.path.join(out, "episode.mp4"))

    # apercu pour verifier (debut, milieu, fin)
    sheet = Image.new("RGB", (270 * 3, 480), (20, 20, 20))
    for k, t in enumerate((1.5, total / 2, max(0.0, total - 1.2))):
        img = os.path.join(work, f"apercu_{k}.jpg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", os.path.join(out, "episode.mp4"),
                        "-frames:v", "1", "-vf", "scale=270:480", img])
        if os.path.exists(img):
            sheet.paste(Image.open(img), (k * 270, 0))
    sheet.save(os.path.join(out, "preview.jpg"), quality=85)
    log(f"Video prete : {len(parts)} clip(s), {total:.1f} s")
    output("ready", "true")


# ---------------------------------------------------------------- 3. apres publication

def done(out):
    if os.environ.get("DRY_RUN", "false").lower() == "true":
        st = load_state()
        st["clips"] = [c for c in st["clips"] if not c.get("url")]  # les clips de test ne restent pas
        save_state(st)
        log("Test : les clips Telegram restent en attente, les clips de test sont oublies.")
        return
    res_p = os.path.join(out, "result.json")
    if not os.path.exists(res_p):
        return
    with open(res_p, encoding="utf-8") as fh:
        res = json.load(fh)
    if res.get("error") or res.get("dry_run") or not (res.get("urls") or res.get("status")):
        return
    with open(os.path.join(out, "meta.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    st = load_state()
    for c in st["clips"]:
        if c["row"] == meta["row"]:
            c["used"] = True
    # Telegram garde les file_id : on oublie les vieux clips deja publies
    st["clips"] = [c for c in st["clips"] if not c["used"]
                   or time.time() - c["date"] < 14 * 86400]
    save_state(st)
    log("Clips de cette recette marques comme publies.")


# ---------------------------------------------------------------- 4. prochaine recette a faire

def flow_prompts(rec):
    name = rec["name"].lower()
    mood = A.MOOD.get(rec.get("season", "any"), A.MOOD["any"])
    visual = [s for s in rec["steps"] if s.get("action") in
              ("mix", "pour", "fry", "top", "spread", "layer", "shape", "arrange", "blend", "bake", "boil")]
    step = (visual or rec["steps"])[0]
    what = A.ACTION.get(step.get("action"), "a home cook preparing the dish")
    desc = (step.get("desc") or A.sentence(step["text"])).rstrip(".")
    return [
        ("Le plat (accroche)",
         f"Vertical 9:16 close-up of {name}, beautifully presented, {mood}. Slow cinematic push-in, "
         f"gentle steam, soft natural window light, shallow depth of field, appetizing food commercial look. "
         f"No text, no people."),
        ("La préparation",
         f"Vertical 9:16 overhead shot of a home cook's hands {what.replace('hands ', '')} for {name}: {desc}. "
         f"Smooth slow camera move, natural light, cozy kitchen, realistic, food commercial look. "
         f"No text, no faces."),
        ("La bouchée (si t'as les crédits)",
         f"Vertical 9:16 slow-motion shot of a fork taking the first bite of {name}, {mood}, "
         f"rich textures, shallow depth of field, mouth-watering food commercial look. No text, no faces."),
    ]


def brief(out):
    """Envoie la prochaine recette a faire (une seule fois par recette)."""
    nxt = os.path.join(out, "prochaine")
    os.makedirs(nxt, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(HERE, "generate_recipe.py"), "--out", nxt],
                       capture_output=True, text=True)
    if r.returncode:
        say("📋 Anna Recipes : il n'y a plus de mot-clé en attente dans le fichier Excel. Ajoute des lignes.")
        return
    with open(os.path.join(nxt, "meta.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    with open(os.path.join(nxt, "recipe.json"), encoding="utf-8") as fh:
        rec = json.load(fh)
    st = load_state()
    waiting = [c for c in st["clips"] if c["row"] == meta["row"] and not c["used"]]
    if meta["row"] in st.get("briefed", []) or waiting:
        log("Recette deja envoyee, pas de nouveau message.")
        return
    lines = [f"🍳 Prochaine recette Anna Recipes : {A.title(rec['name'])}",
             f"🔑 Mot-clé : {meta['keyword']}", "",
             "Dans Google Flow : format vertical 9:16, puis copie ces prompts (2 clips minimum) :"]
    for k, (label_, prompt) in enumerate(flow_prompts(rec), 1):
        lines += ["", f"🎬 Clip {k} : {label_}", prompt]
    lines += ["", "Envoie-moi les clips ici, dans l'ordre. Je mets le titre, le logo, la musique et je publie "
              "au prochain passage."]
    say("\n".join(lines))
    st.setdefault("briefed", []).append(meta["row"])
    save_state(st)
    log(f"Recette envoyee sur Telegram : {rec['name']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["intake", "build", "done", "brief"])
    ap.add_argument("--out", default="build")
    ap.add_argument("--meta", default="build/meta.json")
    a = ap.parse_args()
    if a.cmd == "intake":
        intake(a.meta)
    elif a.cmd == "build":
        build(a.out)
    elif a.cmd == "done":
        done(a.out)
    else:
        brief(a.out)


if __name__ == "__main__":
    main()
