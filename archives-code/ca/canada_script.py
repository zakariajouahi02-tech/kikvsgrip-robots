# Kik et Grip : Canada. Grip = Harry, Kik = Jessica.

FLAGS = [  # video drapeaux, environ 25 s
    ("Grip", "[smug] Kik. Find the flags hidden in the flag of Canada."),
    ("Kik", "[curious] Easy. Remove the leaf... [excited] squeeze the middle... Peru!"),
    ("Grip", "[annoyed] That's cheating."),
    ("Kik", "[mischievously] Now turn it... Austria!"),
    ("Grip", "[surprised] And with a tree in the middle?"),
    ("Kik", "[excited] Lebanon!"),
    ("Grip", "[shouting] STOP TURNING FLAGS!"),
]

INFO = [  # video infos, environ 60 s
    ("Kik", "[excited] You asked for Canada!"),
    ("Grip", "[curious] Canada? Isn't that a hockey country?"),
    ("Kik", "[laughs] I'm a ball, not a puck!"),
    ("Grip", "Fair. Hockey is their national winter sport."),
    ("Kik", "[curious] And soccer?"),
    ("Grip", "First World Cup in 1986. Three games. Zero goals."),
    ("Kik", "[surprised] Zero?!"),
    ("Grip", "[sighs] They waited 36 years for the first one."),
    ("Kik", "[excited] Alphonso Davies, in 2022! After only 68 seconds!"),
    ("Grip", "In 2000, Canada won the Gold Cup. The only winner except the USA and Mexico."),
    ("Kik", "[excited] And in 2026, Canada co-hosts the World Cup!"),
    ("Grip", "[proud] 6-0 against Qatar, with a Jonathan David hat-trick."),
    ("Kik", "[excited] Then their first knockout win: South Africa, in the 92nd minute!"),
    ("Grip", "[sad] Until Morocco stopped them, 3-0."),
    ("Kik", "[proud] Still, their best World Cup ever!"),
    ("Grip", "[smug] Which country next? Tell us in the comments."),
    ("Kik", "[laughs] Not Canada!"),
]

if __name__ == "__main__":
    import json
    import re
    for name, part in (("FLAGS", FLAGS), ("INFO", INFO)):
        c = sum(len(t) for _, t in part)
        w = sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t in part)
        print(name, "chars", c, "words", w)
        print(json.dumps([{"speakerName": a, "text": t} for a, t in part], ensure_ascii=False))
