# Kik et Grip : Missouri (chasse aux drapeaux + soccer au Missouri + fin ouverte, sans reponse).
# Grip = Harry, Kik = Jessica. Faits verifies (2 sources chacun) :
#   drapeau : 3 bandes egales rouge, blanc, bleu + armoiries dans un anneau bleu de 24 etoiles (sos.mo.gov, Wikipedia)
#   1803 : la France vend la Louisiane (dont le Missouri) aux Etats-Unis
#   1950 : USA 1-0 Angleterre, 5 des 11 joueurs venaient de St. Louis (mosportshalloffame.com, soccermadeinstlouis.com, Goal)
#   2023 : St. Louis City, 1re equipe d'expansion de MLS a finir 1re de sa conference (mlssoccer.com, stlcitysc.com)

LINES = [
    # Part 1 : la chasse (0 a 8)
    ("Grip", "[smug] Kik. Four flags are hidden in the flag of Missouri. Nobody finds them all."),
    ("Kik", "[curious] Easy. Take off the circle... [excited] the Netherlands!"),
    ("Grip", "[annoyed] Too easy."),
    ("Kik", "[mischievously] Now turn it on its side. Blue, white, red... [excited] France!"),
    ("Grip", "[surprised] France? In Missouri?"),
    ("Kik", "[laughs] France sold this land to America in 1803!"),
    ("Grip", "[smug] Fine. Now cut off the blue."),
    ("Kik", "[excited] Red on white... Monaco!"),
    ("Grip", "[laughs] Three. Story time first."),
    # Part 2 : le soccer au Missouri (9 a 16)
    ("Kik", "[curious] Soccer in Missouri?"),
    ("Grip", "[proud] 1950 World Cup. The USA beat England, one-nil."),
    ("Kik", "[surprised] England? The best team in the world?"),
    ("Grip", "[proud] And five of the eleven players came from St. Louis."),
    ("Kik", "[excited] And St. Louis City?"),
    ("Grip", "[proud] In 2023, their very first season, they finished first in the West."),
    ("Kik", "[shouting] First try, first place!"),
    ("Grip", "[laughs] No new team had ever done that in MLS."),
    # Fin ouverte (17 a 21) : on ne donne pas la reponse
    ("Kik", "[curious] So, the Netherlands, France, Monaco... that's all of them!"),
    ("Grip", "[smug] Wait. One more is hiding."),
    ("Kik", "[surprised] What? Where?"),
    ("Grip", "[laughs] I won't tell you."),
    ("Kik", "[excited] Which one is it? Tell us in the comments!"),
]
P2_FIRST, END_FIRST = 9, 17
CACHES = ["netherlands", "france", "monaco", "indonesia", "poland"]

if __name__ == "__main__":
    import json
    import re
    c = sum(len(t) for _, t in LINES)
    w = sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t in LINES)
    print("chars", c, "words", w, "credits", -(-c // 100))
    print(json.dumps([{"speakerName": a, "text": t} for a, t in LINES], ensure_ascii=False))
