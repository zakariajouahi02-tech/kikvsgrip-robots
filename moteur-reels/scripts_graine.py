# Identite adulte, palette p3 (brume claire + bleu). Idee source : Grindhallway HQ, le reel du diamant (48M vues) :
# quelqu'un croit en lui quand personne d'autre y croit. Racontee a notre facon : une graine et des racines invisibles.
GRAINE = [
    (["He planted one seed in dry ground.", "/", "-Everyone said nothing grows here."],
     "NOTHING GROWS HERE.|WHO WAS RIGHT?", "hook"),
    (["+Every evening, he watered it.", "+And every evening, she came with him."],
     "EVERY|EVENING", "water"),
    (["+Year one: nothing.", "-'Still watering dirt?'"],
     "YEAR 1:|NOTHING", "year1"),
    (["+Year two: still dirt.", "+His friends stopped asking about it."],
     "YEAR 2:|STILL DIRT", "year2"),
    (["+Year three: still nothing.", "+He almost quit.", "-She said: 'Keep going. I believe in it.'"],
     "YEAR 3:|STILL NOTHING", "year3"),
    (["+Year five.", "-In six weeks, it grew taller than every house."],
     "YEAR 5.|THEN THIS.", "year5"),
    (["+It was never doing nothing.", "+For five years, it was growing roots."],
     "IT WASN'T|DOING NOTHING", "truth"),
    (["+The neighbors who laughed?", "+They came to sit in its shade."],
     "AND THE|NEIGHBORS?", "shade"),
    (["Behind every tree, someone watered dirt.", "/", "-Who watered you before you grew?"],
     "WHO WATERED YOU|BEFORE YOU GREW?", "end"),
]

FR = [
    "Il a planté une seule graine dans une terre sèche.", "Tout le monde disait que rien pousse ici.",
    "Chaque soir, il l'arrosait.", "Et chaque soir, elle venait avec lui.",
    "Première année : rien.", "« Tu arroses encore de la terre ? »",
    "Deuxième année : encore de la terre.", "Ses amis ont arrêté d'en parler.",
    "Troisième année : toujours rien.", "Il a failli abandonner.", "Elle a dit : « Continue. J'y crois. »",
    "Cinquième année.", "En six semaines, il est devenu plus grand que toutes les maisons.",
    "Elle faisait jamais « rien ».", "Pendant cinq ans, elle faisait pousser ses racines.",
    "Les voisins qui riaient ?", "Ils venaient s'asseoir à son ombre.",
    "Derrière chaque arbre, quelqu'un a arrosé de la terre.", "Qui t'a arrosé avant que tu pousses ?",
]
