#!/usr/bin/env python3
"""
Choisit l'episode du jour.

Format par defaut ("format": "pays" dans robot/config.json) : la serie « TODAY, KIK PLAYS IN ... »,
un seul pays par video (5 tirs, 15 a 30 s), le pays le plus demande en commentaire passe en premier.
Ancien format ("format": "tour") : une combinaison pays + gags jamais publiee,
un titre a l'ecran, un titre de publication, une legende et des hashtags.

Les pays tournent : le robot prend en priorite ceux qu'il n'a pas montres
depuis le plus longtemps (120 pays au total), et evite ceux des 3 derniers episodes.
Avec "pays_rpm" dans robot/config.json, il prend surtout les pays ou les vues paient le plus
(part reglee par "pays_rpm_part", 1.0 = tous les pays de l'episode viennent de cette liste).

Usage : python robot/generate_episode.py --out build [--seed texte]
Sortie : build/episode.json (pour kikgrip.py) et build/meta.json (pour publish.py)
"""
import argparse
import datetime
import json
import os
import random
import re
import sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import kikgrip as kg  # noqa: E402
import pays_local  # noqa: E402

HISTORY = os.path.join(ROOT, os.environ.get("EPISODE_HISTORY") or os.path.join("state", "history.json"))
DEMANDES = os.path.join(ROOT, "state", "demandes.json")  # pays demandes en commentaire
CONFIG = os.path.join(ROOT, "robot", "config.json")

# Gags possibles partout
GENERIC = ["goal_corner", "goal_panenka", "goal_curve", "goal_nutmeg", "save_leap"]
# Gags lies a un pays precis
THEME_GAGS = {"france": ["save_baguette"], "japan": ["save_clones"]}
# Gags lies a la meteo du pays (pluie, neige, sable)
WEATHER_GAGS = {"rain": ["save_umbrella"], "snow": ["goal_slip"], "sand": ["goal_wind"]}
STRONG_OPENERS = {"save_clones", "save_baguette", "save_umbrella", "goal_slip", "goal_wind", "goal_curve",
                  "save_leap", "goal_nutmeg"}
FINALE = {"theme": "moon", "gag": "cliffhanger_float"}
RECENT_BLOCK = 3   # pas de pays vu dans les 3 derniers episodes (si possible)

SCREEN_TITLES = [
    ["CAN KIK SCORE IN", "EVERY COUNTRY?"],
    ["KIK VS GRIP", "AROUND THE WORLD"],
    ["EVERY COUNTRY =", "A NEW TRICK"],
    ["CAN GRIP STOP KIK", "EVERYWHERE?"],
    ["1 BALL, 1 GLOVE", "{n} COUNTRIES"],
    ["WORLD TOUR", "KIK VS GRIP"],
    ["WHERE WILL KIK", "SCORE NEXT?"],
]
POST_TITLES = [
    "Can Kik score in EVERY country? \U0001F30D",
    "Grip tried EVERYTHING to stop Kik \U0001F9E4",
    "Kik vs Grip: {n} countries, {n} tricks ⚽",
    "Every country = a NEW trick \U0001F631",
    "The grumpiest goalkeeper in the world \U0001F9E4",
    "Kik vs Grip around the WORLD \U0001F30D",
    "Who wins: the ball or the glove? ⚽\U0001F9E4",
    "Is YOUR country in this one? \U0001F30D",
    "Kik's world tour continues ⚽✈️",
]
CAPTION = ("Kik the soccer ball vs Grip the grumpy goalkeeper glove, in {places}. "
           "Watch till the end to see who wins! \U0001F440")
CTA = "Comment your country and Kik will play there next! \U0001F30D"
# Une seule question par video pour faire commenter (legende + textes dans la video)
ENGAGE = [
    {"cta": "Which country should Kik visit next? Comment it \U0001F447",
     "tease": "WATCH TILL THE END: WHO WINS?", "outro": "WHERE SHOULD KIK GO NEXT?"},
    {"cta": "Kik or Grip? Comment your pick before the end \U0001F447",
     "tease": "KIK OR GRIP? COMMENT NOW!", "outro": "DID YOU GUESS RIGHT?"},
    {"cta": "Guess the final score and comment it \U0001F447",
     "tease": "GUESS THE FINAL SCORE!", "outro": "DID YOU GUESS RIGHT?"},
    {"cta": "Is your country in it? If not, comment it and Kik goes there next \U0001F30D",
     "tease": "IS YOUR COUNTRY IN THIS ONE?", "outro": "COMMENT YOUR COUNTRY!"},
    {"cta": "Tag a friend who could beat Grip \U0001F624\U0001F447",
     "tease": "WATCH TILL THE END: WHO WINS?", "outro": "TAG A FRIEND!"},
]
# Accroche a l'ecran pendant le premier tir (2 lignes courtes : le texte est gros et se lit en 1 seconde)
HOOKS = [
    ["CAN GRIP", "STOP THIS?"],
    ["WAIT FOR", "THE LAST ONE"],
    ["BALL OR", "GLOVE?"],
    ["THIS GLOVE", "IS CHEATING"],
    ["DON'T", "BLINK!"],
    ["IS YOUR COUNTRY", "IN HERE?"],
    ["GRIP HAS", "A SECRET MOVE"],
]


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default


def signature(levels):
    return "|".join(f"{lv['theme']}:{lv['gag']}" for lv in levels)


def last_seen(hist):
    """Pour chaque pays : index du dernier episode publie ou il apparait."""
    seen = {}
    for i, p in enumerate(hist.get("published", [])):
        for part in (p.get("signature") or "").split("|"):
            th = part.split(":")[0]
            if th:
                seen[th] = i
    return seen, len(hist.get("published", []))


def special_gags(th):
    out = list(THEME_GAGS.get(th, []))
    out += WEATHER_GAGS.get(kg.THEMES[th].get("weather"), [])
    return out


def exclus(cfg=None):
    """Pays jamais faits (raisons politiques) : liste "pays_exclus" de robot/config.json."""
    cfg = cfg if cfg is not None else load_json(CONFIG, {})
    return set(cfg.get("pays_exclus", []))


def pick_countries(rng, n, seen, total, cfg=None):
    """Prend d'abord les pays a gros RPM (liste "pays_rpm"), puis complete avec les autres."""
    cfg = cfg or {}
    ex = exclus(cfg)
    every = [t for t in kg.THEMES if t != "moon" and t not in ex]
    rich = [t for t in cfg.get("pays_rpm", []) if t in kg.THEMES and t != "moon" and t not in ex]
    n_rich = min(len(rich), round(n * float(cfg.get("pays_rpm_part", 1.0)))) if rich else 0
    out = pick_from(rng, rich, n_rich, seen, total) if n_rich else []
    rest = [t for t in every if t not in rich] if rich else every
    if n - n_rich:
        out += pick_from(rng, rest, n - n_rich, seen, total)
    rng.shuffle(out)
    return out


def pick_from(rng, pool, n, seen, total):
    pool = list(pool)

    def age(t):
        return total - seen[t] if t in seen else 10 ** 6

    rng.shuffle(pool)
    pool.sort(key=lambda t: -(age(t) + rng.random() * 2))
    cand = pool[:n * 3]
    fresh = [t for t in cand if age(t) > RECENT_BLOCK]
    src = fresh if len(fresh) >= n else cand
    return rng.sample(src, n)


def pick_levels(rng, seen, total, cfg=None):
    with_finale = rng.random() < 0.35
    n_main = 4 if with_finale else 5  # episodes de 13 a 15 secondes
    chosen = pick_countries(rng, n_main, seen, total, cfg)
    levels, used = [], {}
    for th in chosen:
        special = special_gags(th)
        if special and rng.random() < 0.8:
            gag = rng.choice(special)
        else:
            options = [g for g in GENERIC if used.get(g, 0) < 2] or GENERIC
            gag = rng.choice(options)
        used[gag] = used.get(gag, 0) + 1
        levels.append({"theme": th, "gag": gag})
    # le premier niveau doit accrocher : on y met un gag fort s'il y en a un
    strong = [i for i, lv in enumerate(levels) if lv["gag"] in STRONG_OPENERS]
    if strong:
        i = rng.choice(strong)
        levels[0], levels[i] = levels[i], levels[0]
    # pas deux gags identiques de suite (meme deux pays de pluie de suite)
    for i in range(1, len(levels)):
        if levels[i]["gag"] == levels[i - 1]["gag"]:
            other = [g for g in GENERIC if g != levels[i]["gag"] and g != levels[i - 1]["gag"]]
            levels[i]["gag"] = rng.choice(other)
    if with_finale:
        levels.append(dict(FINALE))
    return levels


def next_request(allowed=None):
    """Pays le plus demande en commentaire (le plus ancien a egalite), ou None.
    allowed : si donne, seules les demandes pour ces pays comptent (les autres restent en attente)."""
    if os.environ.get("EPISODE_DEMANDES", "1") == "0":
        return None
    ex = exclus()
    pend = [x for x in load_json(DEMANDES, {}).get("en_attente", [])
            if x.get("pays") in kg.THEMES and x["pays"] != "moon" and x["pays"] not in ex
            and (allowed is None or x["pays"] in allowed)]
    if not pend:
        return None
    order = []
    for x in pend:
        if x["pays"] not in order:
            order.append(x["pays"])
    best = max(order, key=lambda p: (sum(1 for x in pend if x["pays"] == p), -order.index(p)))
    names = []
    for x in pend:
        if x["pays"] == best and x.get("par") and x["par"] not in names:
            names.append(x["par"])
    return best, names


def put_first(rng, levels, th):
    """Met le pays demande en premier niveau, avec un gag fort."""
    levels = [lv for lv in levels if lv["theme"] != th]
    special = special_gags(th)
    gag = rng.choice(special) if special else rng.choice(["goal_curve", "save_leap", "goal_nutmeg"])
    finale = [lv for lv in levels if lv["theme"] == "moon"]
    main = [lv for lv in levels if lv["theme"] != "moon"]
    if len(main) >= 5:
        main = main[:4]  # pays demande + 4 autres : l'episode reste court (13 a 15 s)
    return [{"theme": th, "gag": gag}] + main + finale


def label(th):
    t = kg.THEMES[th]
    return t.get("label") or t["name"].title()


# ------------------------------------------------ serie « TODAY, KIK PLAYS IN ... » (un pays par video)
GOALS = ["goal_curve", "goal_corner", "goal_nutmeg", "goal_panenka", "goal_top_corner"]
SAVES = ["save_leap", "save_high", "save_parry_left", "save_parry_right", "save_punch", "save_face", "save_catch"]
SERIE_POST_TITLES = [
    "Today, Kik plays in {name} {flag}",
    "Can Grip stop Kik in {name}? {flag}",
    "Kik vs Grip in {name} {flag} Who wins?",
    "{name} {flag} Kik's world tour continues",
    "Kik plays in {name} today {flag} \u26bd",
]
# Tournee des Etats americains (creneaux "creneaux_etats_usa" de config.json)
SERIE_POST_TITLES_USA = [
    "Today, Kik plays in {name} {flag}",
    "Can Grip stop Kik in {name}? {flag}",
    "Kik's USA tour: {name} {flag}",
    "{name} {flag} Who wins, Kik or Grip?",
    "Kik vs Grip in {name} {flag} \u26bd",
]


def etats_usa():
    return [t for t in kg.THEMES if kg.THEMES[t].get("etat_usa")]


def slot_local(cfg, out_dir):
    """Heure locale (HH:MM) du creneau de cet episode : variable SLOT, sinon la ligne du plan
    build/creneaux.txt qui correspond au dossier build/epN. None si on ne sait pas."""
    s = os.environ.get("SLOT", "").strip()
    if not s:
        d = os.path.normpath(out_dir)
        m = re.search(r"ep(\d+)$", os.path.basename(d))
        plan = os.path.join(os.path.dirname(d), "creneaux.txt")
        if m and os.path.exists(plan):
            with open(plan, encoding="utf-8") as fh:
                lines = [ln.strip() for ln in fh if ln.strip()]
            i = int(m.group(1)) - 1
            if 0 <= i < len(lines):
                s = lines[i]
    if not s:
        return None
    try:
        t = datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return None
    return t.astimezone(ZoneInfo(cfg.get("fuseau", "America/Toronto"))).strftime("%H:%M")


def choose_tour(rng, cfg, out_dir):
    """usa = un Etat americain, monde = un pays. Decide par le creneau, sinon au hasard dans les memes proportions."""
    forced = os.environ.get("EPISODE_TOURNEE", "").strip().lower()
    if forced in ("usa", "monde"):
        return forced if etats_usa() or forced == "monde" else "monde"
    if "tiktok" in os.environ.get("EPISODE_HISTORY", ""):
        # TikTok : les videos du jour suivent "tiktok_tournee" (usa par defaut, pour attirer des Americains)
        t = cfg.get("tiktok_tournee", "usa")
        return t if t in ("usa", "monde") and (t == "monde" or etats_usa()) else "monde"
    usa_slots = cfg.get("creneaux_etats_usa", [])
    if not usa_slots or not etats_usa():
        return "monde"
    loc = slot_local(cfg, out_dir)
    if loc is None:
        part = len(usa_slots) / max(1, len(cfg.get("creneaux_locaux", usa_slots)))
        return "usa" if rng.random() < part else "monde"
    return "usa" if loc in usa_slots else "monde"


def pick_country(rng, seen, total, cfg):
    """Pays a gros RPM (part reglee par pays_rpm_part), sinon pays aux fans passionnes, sinon le reste."""
    ex = exclus(cfg)
    every = [t for t in kg.THEMES if t != "moon" and not kg.THEMES[t].get("etat_usa") and t not in ex]
    rich = [t for t in cfg.get("pays_rpm", []) if t in kg.THEMES and t not in ex]
    fans = [t for t in cfg.get("pays_fans", []) if t in kg.THEMES and t not in rich and t not in ex]
    if rich and rng.random() < float(cfg.get("pays_rpm_part", 1.0)):
        pool = rich
    else:
        pool = fans or [t for t in every if t not in rich] or every
    return pick_from(rng, pool, 1, seen, total)[0]


def pick_shots(rng, th, n=5):
    """n tirs dans le meme pays (n impair). Egalite avant le dernier tir : le dernier decide du gagnant."""
    n = max(3, int(n) | 1)
    special = special_gags(th)
    sp_goal = [g for g in special if g.startswith("goal_")]
    sp_save = [g for g in special if g.startswith("save_")]
    grip_wins = bool(sp_save) and rng.random() < 0.45
    half = (n - 1) // 2
    first = ["goal"] * half + ["save"] * half
    rng.shuffle(first)
    pattern = first + ["save" if grip_wins else "goal"]
    n_goals = pattern.count("goal")
    goals = rng.sample(GOALS, len(GOALS))
    if sp_goal and not grip_wins:
        goals = [g for g in goals if g not in sp_goal]
        goals.insert(n_goals - 1, rng.choice(sp_goal))  # le gag du pays au dernier but
    saves = rng.sample(SAVES, len(SAVES))
    if sp_save:
        sp = rng.choice(sp_save)
        if grip_wins:
            saves = saves[: pattern.count("save") - 1] + [sp]  # le gag du pays au dernier arret, qui gagne
        else:
            saves = [sp] + saves
    out, gi, si = [], 0, 0
    for kind in pattern:
        if kind == "goal":
            out.append(goals[gi % len(goals)])
            gi += 1
        else:
            out.append(saves[si % len(saves)])
            si += 1
    return out


def serie_episode(rng, hist, cfg, seen, total, tour="monde"):
    used = {p["signature"] for p in hist["published"]}
    etats = etats_usa()
    zone = os.environ.get("EPISODE_ZONE", "").strip().lower()  # est ou ouest : Etats du fuseau du creneau
    if tour == "usa" and zone:
        etats = [t for t in etats if kg.THEMES[t].get("zone", "est") == zone] or etats
    if tour == "usa":
        allowed = set(etats)
    elif cfg.get("demandes_seulement_pays_rpm"):
        allowed = set(cfg.get("pays_rpm", []))
    else:
        allowed = {t for t in kg.THEMES if t not in etats}
    req = next_request(allowed)
    forced = os.environ.get("EPISODE_PAYS", "").strip().lower()  # un pays ou Etat precis, demande par Zak
    if forced not in kg.THEMES:
        forced = ""
    for _ in range(300):
        if forced:
            th = forced
        elif req:
            th = req[0]
        elif tour == "usa":
            th = pick_from(rng, etats, 1, seen, total)[0]
        else:
            th = pick_country(rng, seen, total, cfg)
        tirs = os.environ.get("EPISODE_TIRS", "").strip()
        gags = pick_shots(rng, th, int(tirs) if tirs.isdigit() else cfg.get("tirs_par_video", 5))
        sig = "|".join(f"{th}:{g}" for g in gags)
        if sig not in used:
            break
    else:
        sys.exit("Plus de combinaison nouvelle pour ce pays.")
    name = label(th)
    flag = pays_local.emoji(th)
    food = pays_local.local(th)
    recent_titles = [p.get("title") for p in hist["published"][-6:]]
    pool = SERIE_POST_TITLES_USA if tour == "usa" else SERIE_POST_TITLES
    titles = [t for t in pool if t.format(name=name, flag=flag) not in recent_titles] or pool
    title = rng.choice(titles).format(name=name, flag=flag)
    cap = f"Today, Kik the soccer ball plays in {name} {flag} against Grip, the grumpiest goalkeeper glove."
    if food:
        cap += f" Powered by {food if len(food) <= 3 else food.capitalize()} \U0001F60B"
    if req:
        cap = f"You asked for {name}! {flag} " + cap
    cta = "Where should Kik play next? Comment your country \U0001F447"
    tags = list(cfg.get("hashtags", ["#kikvsgrip", "#soccer", "#animation"]))
    if tour == "usa":
        cta = "Which state should Kik visit next? Comment your state \U0001F447"
        tags = [t for t in tags if t != "#kikworldtour"] + ["#kikusatour", "#usa"]
    ctag = "#" + "".join(ch for ch in name.lower() if ch.isalnum())
    if ctag not in tags:
        tags.append(ctag)
    meta = {
        "signature": sig,
        "title": title,
        "caption": cap + " " + cta + " " + " ".join(tags),
        "description": cap + " " + cta + "\n\n" + " ".join(tags + ["#shorts"]),
        "tags": [t.lstrip("#") for t in tags] + ["kik vs grip", "soccer cartoon", "football animation",
                                                  f"kik in {name.lower()}"],
        "cta": cta,
        "places": name,
        "tournee": tour,
        "hashtag_lieu": ctag,
    }
    if req:
        meta["demande"] = {"pays": req[0], "par": req[1][:5]}
    episode = {"mode": "pays", "country": th, "local": food, "requested": bool(req),
               "levels": [{"gag": g} for g in gags]}
    if tour == "usa":
        episode["cta_chip"] = "COMMENT YOUR STATE"
    return episode, meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build")
    ap.add_argument("--seed", default=None)
    a = ap.parse_args()
    seed = a.seed or datetime.datetime.utcnow().strftime("%Y-%m-%d-%H")
    rng = random.Random(seed)
    hist = load_json(HISTORY, {"published": []})
    cfg = load_json(CONFIG, {})
    used = {p["signature"] for p in hist["published"]}
    recent_titles = [p.get("title") for p in hist["published"][-6:]]
    seen, total = last_seen(hist)

    if cfg.get("format", "pays") == "pays":
        tour = choose_tour(rng, cfg, a.out)
        episode, meta = serie_episode(rng, hist, cfg, seen, total, tour)
        os.makedirs(a.out, exist_ok=True)
        with open(os.path.join(a.out, "episode.json"), "w", encoding="utf-8") as fh:
            json.dump(episode, fh, indent=2, ensure_ascii=False)
        with open(os.path.join(a.out, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump(meta, fh, indent=2, ensure_ascii=False)
        print(json.dumps({"title": meta["title"], "levels": meta["signature"]}, ensure_ascii=False))
        return

    req = next_request()
    for _ in range(500):
        levels = pick_levels(rng, seen, total, cfg)
        if req:
            levels = put_first(rng, levels, req[0])
        sig = signature(levels)
        if sig not in used:
            break
    else:
        sys.exit("Plus de combinaison nouvelle : il faut ajouter des pays ou des gags au moteur.")

    n = len([lv for lv in levels if lv["theme"] != "moon"])
    screen = [s.replace("{n}", str(n)) for s in rng.choice(SCREEN_TITLES)]
    titles = [t for t in POST_TITLES if t.replace("{n}", str(n)) not in recent_titles] or POST_TITLES
    title = rng.choice(titles).replace("{n}", str(n))
    names = [label(lv["theme"]) for lv in levels]
    places = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
    tags = cfg.get("hashtags", ["#kikvsgrip", "#soccer", "#animation"])
    engage = rng.choice(ENGAGE)
    caption = CAPTION.format(places=places)
    hook = rng.choice(HOOKS)
    if req:
        asked = label(req[0])
        caption = f"You asked for {asked}! \U0001F30D " + caption
        hook = ["YOU ASKED FOR", asked.upper() + "!"]
        engage = ENGAGE[0]
    if any(lv["gag"] == "cliffhanger_float" for lv in levels):
        caption += " PART 2 soon..."
    caption += " " + engage["cta"]
    meta = {
        "signature": sig,
        "title": title,
        "caption": caption + " " + " ".join(tags),
        "description": caption + "\n\n" + " ".join(tags + ["#shorts"]),
        "tags": [t.lstrip("#") for t in tags] + ["kik vs grip", "soccer cartoon", "football animation"],
        "cta": engage["cta"],
        "places": places,
    }
    if req:
        meta["demande"] = {"pays": req[0], "par": req[1][:5]}
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "episode.json"), "w", encoding="utf-8") as fh:
        json.dump({"title": screen, "hook": hook, "levels": levels, "tease": engage["tease"],
                   "outro": engage["outro"]}, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(a.out, "meta.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2, ensure_ascii=False)
    print(json.dumps({"title": title, "screen": screen, "levels": sig}, ensure_ascii=False))


if __name__ == "__main__":
    main()
