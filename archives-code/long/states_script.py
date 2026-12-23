# Kik et Grip : Find the Hidden Flags in 25 US State Flags (Part 1), environ 8 min.
# Grip = Harry, Kik = Jessica. Chaque segment : (cle, [fichiers svg], titre, repliques).
# Apres la 1re replique de chaque segment (Grip annonce l'etat), un decompte muet de 3,5 s : « PAUSE & FIND IT! ».

INTRO = [
    ("Grip", "[smug] Kik. Twenty-five state flags. Some hide another country's flag. Some hide nothing at all."),
    ("Kik", "[curious] And the last one?"),
    ("Grip", "[smug] The last one hides four."),
    ("Kik", "[excited] Four flags in one flag? I'm in!"),
    ("Grip", "[smug] And you at home: pause the video and try to find them before Kik."),
]

STATES = [
    ("texas", ["Texas"], "TEXAS", [
        ("Grip", "Number one. Texas. The Lone Star."),
        ("Kik", "[curious] Cut off the blue... [excited] Poland!"),
        ("Grip", "[annoyed] Lucky. That was easy."),
        ("Kik", "[mischievously] Now flip it upside down... [excited] Indonesia!"),
        ("Grip", "[surprised] Two in one. Okay, okay."),
        ("Kik", "[laughs] And it's also Monaco. Same flag as Indonesia!"),
        ("Grip", "[annoyed] Show-off."),
    ]),
    ("alaska", ["Alaska"], "ALASKA", [
        ("Grip", "Number two. Alaska."),
        ("Kik", "[excited] Gold stars on dark blue... the European Union!"),
        ("Grip", "[annoyed] The EU is not a country. And it has twelve stars, in a circle!"),
        ("Grip", "Those stars are the Big Dipper and the North Star."),
        ("Kik", "[sad] Fine. Zero."),
    ]),
    ("nc", ["North_Carolina"], "NORTH CAROLINA", [
        ("Grip", "[smug] Number three. North Carolina."),
        ("Kik", "[surprised] Wait... that's Texas, upside down!"),
        ("Grip", "[curious] So?"),
        ("Kik", "[excited] Cut off the blue... Indonesia! Flip it... Poland!"),
        ("Grip", "[sighs] Poland again."),
    ]),
    ("california", ["California"], "CALIFORNIA", [
        ("Grip", "Number four. California. [smug] No Poland this time."),
        ("Kik", "[mischievously] Remove the bear, the star, and the words..."),
        ("Grip", "[shouting] NOT THE BEAR!"),
        ("Kik", "[mischievously] Cut the top... [excited] Poland!"),
        ("Grip", "[sighs] Poland is everywhere."),
        ("Kik", "[laughs] Poland is my favorite country now."),
    ]),
    ("arkansas", ["Arkansas"], "ARKANSAS", [
        ("Grip", "Number five. Arkansas."),
        ("Kik", "[excited] A big diamond in the middle... Brazil!"),
        ("Grip", "[annoyed] Brazil is green, with a yellow diamond. This is red!"),
        ("Kik", "[sad] Close enough?"),
        ("Grip", "[annoyed] No."),
    ]),
    ("newmexico", ["New_Mexico"], "NEW MEXICO", [
        ("Grip", "Number six. New Mexico."),
        ("Kik", "[excited] A red circle in the middle... Japan!"),
        ("Grip", "[annoyed] Japan is not yellow! That red sun is called the Zia."),
        ("Kik", "[sad] Two misses."),
    ]),
    ("georgia", ["Georgia_(U.S._state)"], "GEORGIA", [
        ("Grip", "[smug] Number seven. Georgia. The state, not the country."),
        ("Kik", "[curious] Cut off the blue corner... [excited] red, white, red... Austria!"),
        ("Grip", "[surprised] Fine. That one is real."),
        ("Kik", "[mischievously] And the circle of stars..."),
        ("Grip", "[annoyed] Don't say Europe."),
        ("Kik", "[laughs] Europe!"),
    ]),
    ("seals", ["Kansas", "Montana", "Idaho", "Nebraska", "Oregon", "Kentucky"], "8 TO 13", [
        ("Grip", "Numbers eight to thirteen. Kansas, Montana, Idaho, Nebraska, Oregon and Kentucky."),
        ("Kik", "[surprised] Wait... they're all blue, with a circle in the middle!"),
        ("Grip", "[sighs] Exactly. Six flags. Nothing hidden."),
        ("Kik", "[laughs] Six states, one flag!"),
        ("Grip", "[smug] Score check. Kik: seven flags found. Three misses."),
        ("Kik", "[excited] And you at home? Keep counting!"),
    ]),
    ("missouri", ["Missouri"], "MISSOURI", [
        ("Grip", "Number fourteen. Missouri."),
        ("Kik", "[mischievously] Remove the seal... [excited] red, white, blue... the Netherlands!"),
        ("Grip", "[smug] And if you turn it?"),
        ("Kik", "[shouting] France!"),
        ("Grip", "[surprised] Two countries in Missouri?"),
    ]),
    ("tennessee", ["Tennessee"], "TENNESSEE", [
        ("Grip", "Number fifteen. Tennessee."),
        ("Kik", "[curious] Remove the circle... all red... [excited] Morocco!"),
        ("Grip", "[annoyed] Morocco has a green star in the middle!"),
        ("Kik", "[sad] Four misses..."),
    ]),
    ("iowa", ["Iowa"], "IOWA", [
        ("Grip", "Number sixteen. Iowa."),
        ("Kik", "[laughs] It's already France... with a bird!"),
        ("Grip", "[annoyed] The white part is too fat."),
        ("Kik", "[mischievously] Remove the eagle, squeeze the white... [excited] France!"),
        ("Grip", "[sighs] France again."),
    ]),
    ("colorado", ["Colorado_designed_by_Andrew_Carlisle_Carson"], "COLORADO", [
        ("Grip", "Number seventeen. Colorado."),
        ("Kik", "[curious] Remove the C... blue, white, blue... [excited] Nicaragua!"),
        ("Grip", "[annoyed] Nicaragua has a triangle in the middle!"),
        ("Kik", "[sad] I just removed it!"),
    ]),
    ("louisiana", ["Louisiana"], "LOUISIANA", [
        ("Grip", "Number eighteen. Louisiana."),
        ("Kik", "[excited] A bird! Dominica has a bird!"),
        ("Grip", "[annoyed] Dominica has a parrot. This is a pelican!"),
        ("Grip", "[smug] Still with us? The last one hides four flags. Stay to the end."),
    ]),
    ("alabama", ["Alabama"], "ALABAMA", [
        ("Grip", "Number nineteen. Alabama. Just a red X."),
        ("Kik", "[excited] That's the red X of Saint Patrick! It's in the UK flag!"),
        ("Grip", "[curious] And if you turn it?"),
        ("Kik", "[shouting] A red cross on white... England!"),
    ]),
    ("southcarolina", ["South_Carolina"], "SOUTH CAROLINA", [
        ("Grip", "Number twenty. South Carolina."),
        ("Kik", "[excited] A white crescent... Turkey!"),
        ("Grip", "[annoyed] Turkey is red. And it has a star!"),
    ]),
    ("florida", ["Florida"], "FLORIDA", [
        ("Grip", "[smug] Number twenty-one. Florida."),
        ("Kik", "[mischievously] Remove the seal... [excited] Alabama!"),
        ("Grip", "[surprised] A state hidden inside a state?!"),
        ("Kik", "[laughs] So Florida is also England!"),
    ]),
    ("arizona", ["Arizona"], "ARIZONA", [
        ("Grip", "Number twenty-two. Arizona."),
        ("Kik", "[excited] Red and yellow rays... North Macedonia!"),
        ("Grip", "[annoyed] That's half a sun. Nope."),
    ]),
    ("indiana", ["Indiana"], "INDIANA", [
        ("Grip", "Number twenty-three. Indiana."),
        ("Kik", "[excited] A torch and gold stars... the Olympics!"),
        ("Grip", "[annoyed] The Olympics are not a country!"),
    ]),
    ("ohio", ["Ohio"], "OHIO", [
        ("Grip", "[smug] Number twenty-four. Ohio. The only state flag that's not a rectangle."),
        ("Kik", "[curious] Red on top, white below... [excited] Indonesia!"),
        ("Grip", "[smug] And inside the O?"),
        ("Kik", "[shouting] A red circle on white... Japan!"),
        ("Grip", "[laughs] This time, it's real."),
        ("Kik", "[mischievously] And if I remove the O, the stars, and cut the tail..."),
        ("Grip", "[surprised] Puerto Rico?!"),
    ]),
    ("hawaii", ["Hawaii"], "HAWAII", [
        ("Grip", "[smug] Last one. Number twenty-five. Hawaii. The one that hides four flags."),
        ("Kik", "[surprised] There's a whole country in the corner... the UK!"),
        ("Grip", "[curious] That's one."),
        ("Kik", "[excited] The white X on blue... Scotland!"),
        ("Grip", "[surprised] Two."),
        ("Kik", "[excited] The red X... Ireland!"),
        ("Grip", "[surprised] Three..."),
        ("Kik", "[shouting] And the big red cross... England! Four!"),
        ("Grip", "[surprised] The only state with another country's flag inside it."),
    ]),
]

BONUS = ("usa", ["usa"], "BONUS: THE USA", [
    ("Grip", "[smug] Bonus round. The flag of the United States."),
    ("Kik", "[excited] Red, white, red... Austria!"),
    ("Grip", "[annoyed] Hmm."),
    ("Kik", "[excited] White and red... Poland! Red and white... Indonesia! And Monaco!"),
    ("Grip", "[shouting] STOP SAYING POLAND!"),
])
STATES.append(BONUS)

OUTRO = [
    ("Grip", "[smug] Final score. Twenty flags in the states. Nine misses."),
    ("Kik", "[excited] Twenty-five states! How many did you find before me?"),
    ("Grip", "[smug] Tell us your score in the comments. And which states for Part 2?"),
    ("Kik", "[laughs] Follow, so you don't miss it!"),
]


def all_lines():
    out = list(INTRO)
    for _, _, _, lines in STATES:
        out += lines
    return out + OUTRO


if __name__ == "__main__":
    import json
    import re
    L = all_lines()
    c = sum(len(t) for _, t in L)
    w = sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t in L)
    print("turns", len(L), "chars", c, "words", w, "credits", -(-c // 100), "est. s", round(c / 15 + 3.5 * len(STATES)))
    json.dump([{"speakerName": a, "text": t} for a, t in L], open("states_turns.json", "w"), ensure_ascii=False)
