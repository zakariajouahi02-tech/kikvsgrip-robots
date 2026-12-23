# Kik et Grip : Texas (chasse aux drapeaux + histoire du soccer au Texas + dernier drapeau garde pour la fin).
# Grip = Harry, Kik = Jessica.

LINES = [
    # Part 1 : la chasse (0 a 6)
    ("Grip", "[smug] Kik. Three flags are hidden in the flag of Texas. Nobody finds the last one."),
    ("Kik", "[curious] Easy. Cut off the blue... [excited] Poland!"),
    ("Grip", "[annoyed] Lucky."),
    ("Kik", "[mischievously] Now turn it upside down... [excited] Monaco!"),
    ("Grip", "[smug] Good. The last flag is hiding inside Monaco."),
    ("Kik", "[surprised] Inside Monaco? That's impossible!"),
    ("Grip", "[laughs] I'll show you at the end."),
    # Part 2 : le soccer au Texas (7 a 17)
    ("Kik", "[curious] Fine. Soccer in Texas?"),
    ("Grip", "[proud] 1967. Dallas gets the Tornado, one of the first pro teams in America."),
    ("Kik", "[excited] And they won the league in 1971!"),
    ("Grip", "Their owner, Lamar Hunt, gave his name to America's oldest soccer cup."),
    ("Kik", "[excited] Then Houston won the MLS Cup two years in a row!"),
    ("Grip", "[surprised] In 2006 and 2007. Their first two seasons!"),
    ("Kik", "[excited] And Clint Dempsey, a kid from Nacogdoches, Texas..."),
    ("Grip", "[proud] Fifty-seven goals for the USA. Tied for the record with Landon Donovan."),
    ("Kik", "[excited] And this summer, the World Cup came to Dallas!"),
    ("Grip", "Nine games. More than any other stadium in the World Cup."),
    ("Kik", "[excited] Even a semi-final: Spain beat France, 2-0!"),
    # Fin : le dernier drapeau (18 a 22)
    ("Kik", "[curious] Now the last flag! Inside Monaco?"),
    ("Grip", "[smug] Just make Monaco a little longer..."),
    ("Kik", "[shouting] Indonesia!"),
    ("Grip", "[laughs] Red on top, white below. In 1952, Monaco asked Indonesia to change it."),
    ("Kik", "[excited] And Indonesia kept it! Which state next? Tell us in the comments!"),
]
P2_FIRST, END_FIRST = 7, 18

if __name__ == "__main__":
    import json
    import re
    c = sum(len(t) for _, t in LINES)
    w = sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t in LINES)
    print("chars", c, "words", w, "credits", -(-c // 100))
    print(json.dumps([{"speakerName": a, "text": t} for a, t in LINES], ensure_ascii=False))
