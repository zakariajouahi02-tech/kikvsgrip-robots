"""Texte des epingles Pinterest d'Anna Recipes.

Pinterest efface les retours a la ligne : la legende Facebook (titre, INGREDIENTS, HOW TO MAKE IT...)
y devient un gros pave illisible. Ici on la transforme en une description courte et propre,
d'un seul paragraphe, de 500 caracteres au plus, avec les mots-cles au debut.

    pin_texte(legende_facebook) -> description Pinterest
"""
import re

MAX = 500
MARQUE = "Anna Recipes"

_MESURES = {
    "cup", "cups", "c", "tbsp", "tbsps", "tablespoon", "tablespoons", "tsp", "tsps", "teaspoon", "teaspoons",
    "oz", "ounce", "ounces", "lb", "lbs", "pound", "pounds", "g", "kg", "ml", "l", "liter", "liters",
    "can", "cans", "package", "packages", "pkg", "box", "boxes", "bag", "bags", "jar", "jars", "bottle",
    "stick", "sticks", "clove", "cloves", "slice", "slices", "pinch", "dash", "handful", "sheet", "sheets",
    "large", "small", "medium", "sleeve", "sleeves", "bunch", "head", "loaf", "container", "whole", "of", "about", "heaping", "level", "quart", "quarts", "pint", "pints",
}


def _nom(ingredient):
    """'2 (10.5 oz) cans cream of mushroom soup, divided' -> 'cream of mushroom soup'."""
    s = re.sub(r"\([^)]*\)", " ", ingredient)
    s = s.split(",")[0]
    mots = s.replace("½", " ").replace("¼", " ").replace("¾", " ").replace("⅓", " ").split()
    while mots and (re.fullmatch(r"[\d/.\-–+]+", mots[0]) or mots[0].lower().strip(".") in _MESURES):
        mots.pop(0)
    nom = " ".join(mots).strip(" .-").lower()
    nom = re.sub(r"\s+(to taste|for garnish|for serving|\(?optional\)?)$", "", nom)
    return nom


def _liste(noms):
    noms = [n for n in noms if n]
    if len(noms) <= 1:
        return "".join(noms)
    return ", ".join(noms[:-1]) + " and " + noms[-1]


def _phrase(s):
    s = s.strip()
    return s if not s or s[-1] in ".!?…" or not s[-1].isalnum() else s + "."


def _coupe(texte, fin):
    """Garde texte + fin sous MAX caracteres, en coupant le texte a la fin d'une phrase."""
    place = MAX - len(fin) - 1
    if len(texte) > place:
        texte = texte[:place]
        cut = max(texte.rfind(". "), texte.rfind("! "), texte.rfind("? "))
        texte = texte[:cut + 1] if cut > 40 else texte.rsplit(" ", 1)[0] + "…"
    return (texte + " " + fin).strip()


def pin_texte(legende, marque=MARQUE):
    lignes = [l.strip() for l in (legende or "").splitlines() if l.strip()]
    tags = []
    for l in lignes:
        if l.startswith("#"):
            tags += [w for w in l.split() if w.startswith("#")]
    tags = tags[:3]
    lignes = [l for l in lignes if not l.startswith("#")]
    if not lignes:
        return ""
    titre = lignes[0]
    noel = "christmas" in (legende or "").lower() or "🎄" in titre
    if not tags:  # legende coupee avant les hashtags
        tags = ["#annarecipes", "#christmasrecipes" if noel else "#easyrecipes"]
    fin = (f"Save this pin for later and follow {marque} for more easy recipes! " + " ".join(tags)).strip()
    haut = [l.upper() for l in lignes]

    # une recette : titre, temps, liste des ingredients (sans les etapes)
    if "INGREDIENTS" in haut:
        i = haut.index("INGREDIENTS")
        j = haut.index("HOW TO MAKE IT") if "HOW TO MAKE IT" in haut else len(lignes)
        ingr = [l.lstrip("•-* ").strip() for l in lignes[i + 1:j]]
        noms = []
        for n in map(_nom, ingr):
            if n and n not in noms:
                noms.append(n)
        temps = ""
        for l in lignes[1:i]:
            m = re.match(r"ready in (.+?)[.!]*$", l, re.I)
            if m:
                temps = m.group(1).strip().lower()
        ambiance = ("A cozy, easy recipe for your holiday table." if noel
                    else "An easy, cozy recipe the whole family will love.")
        debut = _phrase(titre)
        nb = f"{len(noms)} simple ingredients" if len(noms) > 1 else "simple ingredients"
        quand = f" Ready in {temps} with {nb}" if temps else f" Made with {nb}"
        for k in range(len(noms), 0, -1):
            liste = _liste(noms[:k]) if k == len(noms) else ", ".join(noms[:k]) + " and more"
            texte = f"{debut}{quand}: {liste}. {ambiance}"
            if len(texte) + len(fin) + 1 <= MAX:
                return texte + " " + fin
        return _coupe(f"{debut}{quand}. {ambiance}", fin)

    # un diaporama : titre + les plats numerotes
    plats = [re.sub(r"^\d+[.)]\s*", "", l) for l in lignes if re.match(r"^\d+[.)]\s", l)]
    if len(plats) >= 2:
        texte = f"{_phrase(titre)} Inside: {_liste(plats)}. Which one would you make first?"
        return _coupe(texte, fin)

    # autre chose : on recolle les lignes en phrases
    corps = " ".join(_phrase(l.lstrip("•-* ")) for l in lignes)
    corps = re.sub(r"\s*(Save this (recipe|post|pin) for later.*)$", "", corps, flags=re.I)
    return _coupe(corps, fin)
