# Script Kik et Grip, Flags in Flag partie 2 : England (cible : moins de 2 min 55)
# Grip = Harry, Kik = Jessica. Les [tags] donnent le ton de la voix et l'emotion du visage.

PART1 = [  # chasse aux drapeaux
    ("Grip", "[smug] Kik. Find the flags hidden in the flag of Hawaii."),
    ("Kik", "[curious] Hawaii... Wait. In the corner. [excited] That's the UK flag!"),
    ("Grip", "[surprised] The UK? In Hawaii?"),
    ("Kik", "[excited] Yep! It's the only US state with another country's flag inside!"),
    ("Grip", "[sarcastic] Fine. One flag. Easy."),
    ("Kik", "[mischievously] Nope. It's three flags stacked! The white X on blue... Scotland!"),
    ("Grip", "[annoyed] Lucky guess."),
    ("Kik", "[excited] The red X... that's for Ireland!"),
    ("Grip", "[curious] And the big red cross in the middle?"),
    ("Kik", "[shouting] England!"),
    ("Grip", "[curious] And Wales?"),
    ("Kik", "[sad] Wales is not in it."),
    ("Grip", "[sighs] Poor Wales. Okay, last one. Georgia."),
    ("Kik", "[curious] The state?"),
    ("Grip", "[annoyed] The country!"),
    ("Kik", "[excited] Big red cross on white... England! And four tiny Englands!"),
    ("Grip", "[annoyed] Those are Georgian crosses."),
    ("Kik", "[laughs] Five Englands!"),
    ("Grip", "[shouting] STOP SAYING ENGLAND!"),
]

PART2 = [  # l'histoire du soccer en Angleterre
    ("Kik", "[laughs] Okay, okay. Which country do we talk about today?"),
    ("Grip", "[sighs] England. Obviously."),
    ("Kik", "[excited] England wrote the rules! The Football Association was born in London, in 1863!"),
    ("Grip", "The oldest football association in the world."),
    ("Kik", "[curious] And the first international match ever?"),
    ("Grip", "England against Scotland. 1872, in Glasgow."),
    ("Kik", "[excited] Who won?"),
    ("Grip", "[deadpan] Nobody. Zero, zero."),
    ("Kik", "[disappointed] Boring!"),
    ("Grip", "Same year, the first FA Cup final. The oldest cup in football."),
    ("Kik", "[excited] Then 1888! The first football league in the world!"),
    ("Grip", "And Preston won it without losing a single game."),
    ("Kik", "[amazed] The Invincibles! They won the FA Cup too!"),
    ("Grip", "[proud] Then 1966. England hosts the World Cup..."),
    ("Kik", "[shouting] And wins it! 4-2 against West Germany, at Wembley!"),
    ("Grip", "With the first hat-trick ever scored in a World Cup final."),
    ("Kik", "[curious] And after that?"),
    ("Grip", "[sad] Sixty years waiting for another one."),
    ("Kik", "[excited] And this summer, at the World Cup in America..."),
    ("Grip", "[sad] Semi-final in Atlanta. Argentina came back and won 2-1."),
    ("Kik", "[excited] But then in Miami, they beat France 6-4! Ten goals!"),
    ("Grip", "Third place. Their best World Cup since 1966."),
    ("Kik", "[curious] Okay. Biggest clubs?"),
    ("Grip", "[proud] Liverpool. Twenty league titles, and six European Cups. The most in England."),
    ("Kik", "[excited] And thirteen European trophies in total!"),
    ("Grip", "Manchester United also has twenty league titles. And three European Cups."),
    ("Kik", "[excited] Then Arsenal, with fourteen titles! They won it last season!"),
    ("Grip", "Chelsea and Nottingham Forest won the European Cup twice."),
    ("Kik", "[amazed] Six different English clubs have won it!"),
    ("Grip", "[smug] Which country next? Tell us in the comments."),
    ("Kik", "[laughs] Not England!"),
]

if __name__ == "__main__":
    import re
    tot_c = tot_w = 0
    for name, part in (("PART1", PART1), ("PART2", PART2)):
        c = sum(len(t) for _, t in part)
        w = sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t in part)
        tot_c += c; tot_w += w
        print(name, "turns", len(part), "chars", c, "words", w)
    print("TOTAL chars", tot_c, "words", tot_w, "-> credits ~", -(-tot_c // 100))
