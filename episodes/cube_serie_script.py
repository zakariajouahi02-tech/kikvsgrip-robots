#!/usr/bin/env python3
"""Serie de Shorts « This Cube Becomes a Flag », episodes 2 a 4 (Kik vs Grip).

Drapeaux verifies le 25 dec. 2026 dans 2 sources : dessins flag-icons (case par case sur une grille 3 x 3)
et descriptions du CIA World Factbook. Aucun pays de la liste exclue. Pas de Bolivie ni de Perou
(leurs dessins officiels portent des armoiries au centre).

Grille : 3 lignes de 3 lettres. k noir, r rouge, y jaune, w blanc, b bleu fonce, m bleu moyen, l bleu clair, g vert, o orange.
Une manche = suite de drapeaux ; Kik crie les premiers (faux), Grip attend le dernier (vrai).
Repliques deja enregistrees dans voix_cube_01, reprises telles quelles : g1 (accroche), g3 (subscribe),
g7 (« Comment before it stops! »), k4 (« I'm not guessing this one! »).
"""

def rows(a, b, c):
    return [a * 3, b * 3, c * 3]

def cols(a, b, c):
    return [a + b + c] * 3

F = {
    "HU": rows("r", "w", "g"), "BG": rows("w", "g", "r"), "AT": rows("r", "w", "r"), "ENG": ["wrw", "rrr", "wrw"],
    "JP": ["www", "wrw", "www"], "BD": ["ggg", "grg", "ggg"], "PW": ["lll", "lyl", "lll"],
    "ML": cols("g", "y", "r"), "GN": cols("r", "y", "g"),
    "AM": rows("r", "b", "o"), "RO": cols("b", "y", "r"), "SL": rows("g", "w", "m"), "GA": rows("g", "y", "m"),
    "EE": rows("m", "k", "w"), "YE": rows("r", "w", "k"), "DE": rows("k", "r", "y"),
    "NL": rows("r", "w", "b"), "LU": rows("r", "w", "l"),
    "NG": cols("g", "w", "g"), "IE": cols("g", "w", "o"), "FR": cols("b", "w", "r"), "IT": cols("g", "w", "r"),
    "LT": rows("y", "g", "r"), "BE": cols("k", "y", "r"),
}

# (suite de drapeaux, replique de Kik, replique de Grip, mot crie a l'ecran pour la reponse)
EPISODES = {
    2: dict(manches=[
        (["HU", "BG"], "Hungary!", "Too early, Kik... Bulgaria!"),
        (["AT", "ENG"], "Austria, easy!", "It's turning into a cross... England!"),
        (["JP", "BD", "PW"], "Japan! No, wait, Bangladesh!", "Wrong twice. It's Palau!"),
    ], ouvert=("ML", "Last cube. Mali, or Guinea?", "MALI OR GUINEA?")),
    3: dict(manches=[
        (["AM", "RO"], "Armenia!", "Not yet, Kik... Romania!"),
        (["SL", "GA"], "Sierra Leone!", "One more turn... Gabon!"),
        (["EE", "YE", "DE"], "Estonia! No, wait, Yemen!", "Wrong twice. It's Germany!"),
    ], ouvert=("NL", "Last cube. The Netherlands, or Luxembourg?", "NETHERLANDS OR LUXEMBOURG?")),
    4: dict(manches=[
        (["NG", "IE"], "Nigeria!", "Green turned orange... Ireland!"),
        (["FR", "IT"], "France!", "Blue turned green... Italy!"),
        (["LT", "BG", "HU"], "Lithuania! No, wait, Bulgaria!", "Wrong twice. It's Hungary!"),
    ], ouvert=("DE", "Last cube. Germany, or Belgium?", "GERMANY OR BELGIUM?")),
}

# Fin ouverte : le cube hesite entre le drapeau montre et son jumeau.
JUMEAU = {"ML": "GN", "NL": "LU", "DE": "BE"}
# Couverture : la question ecrite et un cube encore melange.
COUVERTURES = {2: ("MALI OR GUINEA?", ["gyr", "ryg", "gyy"]), 3: ("NETHERLANDS OR LUXEMBOURG?", ["rwr", "wlb", "blw"]),
               4: ("NIGERIA OR IRELAND?", ["gwo", "gog", "wgw"])}

GRIP = [g for n in sorted(EPISODES) for g in [m[2] for m in EPISODES[n]["manches"]] + [EPISODES[n]["ouvert"][1]]]
KIK = [m[1] for n in sorted(EPISODES) for m in EPISODES[n]["manches"]]

if __name__ == "__main__":
    for nom, L in (("GRIP", GRIP), ("KIK", KIK)):
        print(nom, len(L), "repliques,", sum(len(x) for x in L), "caracteres")
        for x in L:
            print("  ", x)
