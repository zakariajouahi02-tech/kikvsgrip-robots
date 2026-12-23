#!/usr/bin/env python3
"""
Anna Recipes : choisit la recette du prochain Reel a partir du fichier Excel de mots-cles.

Regle (comme la video) : on prend la premiere ligne au statut "pending", on publie,
puis update_sheet.py la passe a "published" pour ne jamais la republier.

Si la colonne Recette est vide, le robot prend la recette de la bibliotheque qui colle
le mieux au mot-cle (et pas une recette publiee recemment).

Sorties dans --out :
  recipe.json  la recette a dessiner (recettes/anna.py --json)
  meta.json    titre, description, tags, ligne Excel, mots-cles restants

Usage : python recettes/generate_recipe.py --out build
"""
import argparse
import json
import os
import re
import sys

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHEET = os.path.join(HERE, "mots-cles.xlsx")
LIB = os.path.join(HERE, "recipes.json")
CONFIG = os.path.join(HERE, "config.json")
HISTORY = os.path.join(ROOT, "state", "recettes_history.json")
SHEET_NAME = "Mots-clés"
COOLDOWN = 12  # une recette ne revient pas avant 12 publications

EMOJI = {"christmas": "🎄", "winter": "☕", "any": "😍"}


def headers(ws):
    return {str(c.value).strip(): c.column for c in ws[1] if c.value}


def recent_recipes():
    if not os.path.exists(HISTORY):
        return []
    with open(HISTORY, encoding="utf-8") as fh:
        hist = json.load(fh)
    out = []
    for h in hist.get("published", []):
        sig = h.get("signature") or {}
        if isinstance(sig, dict) and sig.get("recipe"):
            out.append(sig["recipe"])
    return out[-COOLDOWN:]


STOP = {"easy", "recipe", "recipes", "ideas", "the", "a", "and", "for", "with", "best", "quick", "how", "to", "make"}


def words(s):
    out = set()
    for w in re.findall(r"[a-z0-9]+", (s or "").lower()):
        if w in STOP:
            continue
        out.add(w[:-1] if len(w) > 3 and w.endswith("s") else w)
    return out


def tidy_keyword(kw):
    """Pinterest ecrit souvent « christmas appetizers easy » : on remet « easy » devant."""
    parts = kw.strip().split()
    if len(parts) > 1 and parts[-1].lower() == "easy":
        parts = ["easy"] + parts[:-1]
    return " ".join(parts)


def best_match(keyword, lib, recent):
    kw = (keyword or "").lower().strip()
    kww = words(kw)
    scored = []
    for r in lib:
        score = 0.0
        for t in r.get("tags", []):
            if t.lower() == kw:
                score += 10
            elif t.lower() in kw or kw in t.lower():
                score += 4
            score += len(kww & words(t))
        score += len(kww & words(r["name"])) * 2
        if r["id"] in recent:
            score -= 100
        scored.append((score, r["id"]))
    scored.sort(reverse=True)
    return scored[0][1]


def title_case(s):
    small = {"and", "or", "with", "in", "of", "a", "the", "for", "to"}
    out = []
    for i, w in enumerate(s.lower().split()):
        if "-" in w:
            out.append("-".join(p.capitalize() for p in w.split("-")))
        elif i and w in small:
            out.append(w)
        else:
            out.append(w[:1].upper() + w[1:])
    return " ".join(out)


def nice_label(lab):
    s = lab.lower()
    s = s.replace(" tsp", " tsp").replace(" tbsp", " tbsp")
    return s[:1].upper() + s[1:]


def hashtags(keyword, rec, cfg):
    tags = []
    k = re.sub(r"[^a-z0-9]", "", keyword.lower())
    if k:
        tags.append("#" + k)
    n = re.sub(r"[^a-z0-9]", "", rec["name"].lower())
    if n and ("#" + n) not in tags:
        tags.append("#" + n)
    if rec.get("season") == "christmas":
        tags.append("#christmasrecipes")
    for t in cfg.get("hashtags", []):
        if t not in tags:
            tags.append(t)
    return tags[: cfg.get("max_hashtags", 6)]


def build_meta(keyword, rec, row, remaining, cfg):
    name = title_case(rec["name"])
    hook = title_case(rec["hook"])
    emoji = EMOJI.get(rec.get("season", "any"), "😍")
    kw_title = title_case(tidy_keyword(keyword))
    full = name if (words(hook) & words(name)) else f"{hook} {name}"
    kw_w, name_w, hook_w = words(keyword), words(rec["name"]), words(rec["hook"])
    if kw_w <= name_w | hook_w:
        title = f"{full} {emoji}"
    elif name_w <= kw_w:
        title = f"{kw_title} {emoji}"
    elif (hook_w & kw_w) or (hook_w & name_w):
        title = f"{kw_title}: {name} {emoji}"
    else:
        title = f"{kw_title}: {full} {emoji}"
    lines = [f"{full} {emoji} Ready in {rec['time'].lower()}!", ""]
    lines.append("INGREDIENTS")
    lines += [f"• {nice_label(i['label'])}" for i in rec["ingredients"]]
    lines += ["", "HOW TO MAKE IT"]
    lines += [f"{n}. {s.get('desc') or s['text'].capitalize()}" for n, s in enumerate(rec["steps"], 1)]
    lines += ["", "Save this recipe for later 🔖 and follow Anna Recipes for more easy recipes!", ""]
    tags = hashtags(keyword, rec, cfg)
    lines.append(" ".join(tags))
    caption = "\n".join(lines)
    return {
        "title": title[:100],
        "caption": caption,
        "description": caption,
        "tags": [t.lstrip("#") for t in tags],
        "signature": {"keyword": keyword, "recipe": rec["id"], "row": row},
        "keyword": keyword,
        "recipe": rec["id"],
        "row": row,
        "remaining": remaining,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build")
    a = ap.parse_args()
    with open(LIB, encoding="utf-8") as fh:
        lib = json.load(fh)["recipes"]
    by_id = {r["id"]: r for r in lib}
    cfg = {}
    if os.path.exists(CONFIG):
        with open(CONFIG, encoding="utf-8") as fh:
            cfg = json.load(fh)

    wb = load_workbook(SHEET)
    ws = wb[SHEET_NAME]
    hd = headers(ws)
    c_kw, c_rec, c_st = hd["Mot-clé"], hd["Recette"], hd["Statut"]
    pending = [r for r in range(2, ws.max_row + 1)
               if str(ws.cell(r, c_st).value or "").strip().lower() == "pending" and ws.cell(r, c_kw).value]
    if not pending:
        sys.exit("Plus aucun mot-cle au statut pending dans recettes/mots-cles.xlsx. Ajoute des lignes.")
    # Theme du moment (ex. Noel) : les mots-cles du theme passent en premier
    th = cfg.get("theme") or {}
    if th.get("name") and __import__("datetime").date.today().isoformat() < th.get("until", "9999"):
        def in_theme(r):
            kw = str(ws.cell(r, c_kw).value).lower()
            rid_ = str(ws.cell(r, c_rec).value or "").strip()
            return (by_id.get(rid_, {}).get("season") == th["name"]
                    or any(w in kw for w in th.get("words", [])))
        themed = [r for r in pending if in_theme(r)]
        if themed:
            pending = themed + [r for r in pending if r not in themed]
    row = pending[0]
    keyword = str(ws.cell(row, c_kw).value).strip()
    rid = str(ws.cell(row, c_rec).value or "").strip()
    if rid not in by_id:
        if rid:
            print(f"::warning::Recette « {rid} » introuvable, je choisis la plus proche du mot-cle.")
        rid = best_match(keyword, lib, recent_recipes())
    rec = by_id[rid]
    meta = build_meta(keyword, rec, row, len(pending) - 1, cfg)

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "recipe.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(a.out, "meta.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2, ensure_ascii=False)
    print(f"Ligne {row} : « {keyword} » -> {rid}")
    print(f"Titre : {meta['title']}")
    print(f"Mots-cles encore en attente apres celui-ci : {meta['remaining']}")


if __name__ == "__main__":
    main()
