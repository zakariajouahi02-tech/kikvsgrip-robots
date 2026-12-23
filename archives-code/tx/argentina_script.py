# Kik et Grip : Argentine (chasse aux drapeaux + soccer + dernier drapeau garde pour la fin).
# Grip = Harry, Kik = Jessica. Pays deja faits : Pologne (Texas), Angleterre, Canada, Mexique, France.
# Faits verifies (2 sources) : 3 Coupes du monde (1978, 1986, 2022) ; finale 2026 perdue 1-0 contre l'Espagne
# en prolongation ; finale 1930 : Uruguay 4-2 Argentine a Montevideo ; Soleil de Mai sur les 2 drapeaux.

LINES = [
    # Part 1 : la chasse (0 a 8)
    ("Grip", "[smug] Kik. Messi's flag hides three other flags. Nobody finds the last one."),
    ("Kik", "[curious] Easy. Turn it sideways... swap the sun for a bird... [excited] Guatemala!"),
    ("Grip", "[annoyed] You swapped the sun!"),
    ("Kik", "[mischievously] Turn it back. Hide the sun... add five little stars... [excited] Honduras!"),
    ("Grip", "[surprised] Five stars? You added them!"),
    ("Kik", "[laughs] Just five!"),
    ("Grip", "[smug] The last flag is hiding in the sun."),
    ("Kik", "[surprised] In the sun? That's impossible!"),
    ("Grip", "[laughs] I'll show you at the end."),
    # Part 2 : le soccer en Argentine (9 a 16)
    ("Kik", "[curious] Fine. Soccer in Argentina?"),
    ("Grip", "[proud] Three World Cups. 1978, 1986... and 2022, with Messi!"),
    ("Kik", "[excited] And this summer, Messi in another final!"),
    ("Grip", "Lost to Spain. One-nil, in extra time."),
    ("Kik", "[curious] And the very first World Cup final, in 1930?"),
    ("Grip", "[smug] Argentina lost that one too. Four to two."),
    ("Kik", "[surprised] Against who?"),
    ("Grip", "[laughs] Against the last flag."),
    # Fin : le dernier drapeau (17 a 21)
    ("Kik", "[curious] Then show me! The sun!"),
    ("Grip", "[smug] Take the sun. Put it in the corner. Add more stripes..."),
    ("Kik", "[shouting] Uruguay!"),
    ("Grip", "[laughs] Same sun. And Uruguay won the very first World Cup."),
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
