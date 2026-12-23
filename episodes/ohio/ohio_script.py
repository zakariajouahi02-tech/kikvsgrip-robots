# Kik et Grip : Ohio (chasse aux drapeaux + soccer en Ohio + dernier drapeau garde pour la fin).
# Grip = Harry, Kik = Jessica. Le Texas a deja servi dans l'episode 1 (Pologne, Indonesie, Monaco).

LINES = [
    # Part 1 : la chasse (0 a 8)
    ("Grip", "[smug] Kik. Three flags are hidden in the flag of Ohio. Nobody finds the last one."),
    ("Kik", "[curious] Easy. Red on top, white below... [excited] Indonesia!"),
    ("Grip", "[annoyed] Too easy."),
    ("Kik", "[mischievously] Now remove the O and the stars... cut the tail... [excited] Puerto Rico!"),
    ("Grip", "[surprised] You moved a star!"),
    ("Kik", "[laughs] Just a little!"),
    ("Grip", "[smug] The last flag is hiding inside the O."),
    ("Kik", "[surprised] Inside the O? That's impossible!"),
    ("Grip", "[laughs] I'll show you at the end."),
    # Part 2 : le soccer en Ohio (9 a 16)
    ("Kik", "[curious] Fine. Soccer in Ohio?"),
    ("Grip", "[proud] The Columbus Crew. One of the first ten teams in MLS, in 1996."),
    ("Kik", "[excited] And in 1999, the first stadium in MLS built just for soccer!"),
    ("Grip", "Then three MLS Cups. 2008, 2020 and 2023."),
    ("Kik", "[curious] And the USA against Mexico?"),
    ("Grip", "[proud] Four World Cup qualifiers in Columbus. Four times, two-nil."),
    ("Kik", "[shouting] Dos a cero!"),
    ("Grip", "[laughs] The fans turned it into a chant."),
    # Fin : le dernier drapeau (17 a 21)
    ("Kik", "[curious] Now the last flag! Inside the O?"),
    ("Grip", "[smug] Zoom into the O. A red circle on white..."),
    ("Kik", "[shouting] Japan!"),
    ("Grip", "[laughs] People even made fun of the O for looking like Japan's flag."),
    ("Kik", "[excited] Which state next? Tell us in the comments!"),
]
P2_FIRST, END_FIRST = 9, 17

if __name__ == "__main__":
    import json
    import re
    c = sum(len(t) for _, t in LINES)
    w = sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t in LINES)
    print("chars", c, "words", w, "credits", -(-c // 100))
    print(json.dumps([{"speakerName": a, "text": t} for a, t in LINES], ensure_ascii=False))
