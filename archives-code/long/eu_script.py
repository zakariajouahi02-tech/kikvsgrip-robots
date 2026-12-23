# Kik et Grip : Find the Hidden Flags in 25 European Flags. Grip = Harry, Kik = Jessica.
# Chaque segment : (cle, [fichiers png dans hi/], titre, repliques).
# Regle : on peut couper, tourner ou enlever un signe. Jamais repeindre.

INTRO = [
    ("Grip", "[smug] Kik. New challenge. Twenty-five flags from Europe. And Europe loves stripes."),
    ("Kik", "[excited] Stripes are my favorite! More stripes, more hidden flags!"),
    ("Grip", "[smug] Same rules. You can cut, turn, or remove a sign. No painting."),
    ("Kik", "[curious] And if I find a country from the other side of the world?"),
    ("Grip", "[smug] Then I'll eat my glove. You at home: pause the video and find them before Kik."),
]

STATES = [
    ("france", ["EU_France"], "FRANCE", [
        ("Grip", "Number one. France. Blue, white, red."),
        ("Kik", "[mischievously] Easy. Turn it to the left..."),
        ("Kik", "[excited] Red, white, blue, lying down... the Netherlands!"),
        ("Grip", "[annoyed] Okay. One."),
        ("Kik", "[mischievously] Now cut off the blue, and turn it the other way..."),
        ("Kik", "[excited] White on top, red on the bottom... Poland!"),
        ("Grip", "[sighs] Poland. Of course it's Poland. Two."),
    ]),
    ("italy", ["EU_Italy"], "ITALY", [
        ("Grip", "Number two. Italy. Green, white, red."),
        ("Kik", "[curious] Same trick. Turn it to the left..."),
        ("Kik", "[excited] Red, white, green... Hungary!"),
        ("Grip", "[surprised] Hungary is hiding inside Italy? Three."),
        ("Kik", "[mischievously] And cut off the green, and turn it right..."),
        ("Kik", "[excited] Poland! Again!"),
        ("Grip", "[annoyed] Poland is everywhere. Four."),
    ]),
    ("hungary", ["EU_Hungary"], "HUNGARY", [
        ("Grip", "Number three. Hungary. Red, white, green."),
        ("Kik", "[mischievously] Now turn this one to the right..."),
        ("Kik", "[excited] Green, white, red... Italy!"),
        ("Grip", "[laughs] Italy hides Hungary, and Hungary hides Italy. Five."),
        ("Kik", "[curious] Cut off the green... red on top, white below..."),
        ("Kik", "[excited] Monaco!"),
        ("Grip", "[smug] Monaco. Six."),
    ]),
    ("netherlands", ["EU_Netherlands"], "NETHERLANDS", [
        ("Grip", "Number four. The Netherlands. Red, white, blue."),
        ("Kik", "[mischievously] Cut off the blue..."),
        ("Kik", "[excited] Red over white... Monaco again!"),
        ("Grip", "[annoyed] Seven."),
        ("Kik", "[mischievously] Now keep a thin slice, and turn it to the right..."),
        ("Kik", "[excited] Blue, white, red... France!"),
        ("Grip", "[surprised] France is in the Netherlands, and the Netherlands is in France. Eight."),
    ]),
    ("austria", ["EU_Austria"], "AUSTRIA", [
        ("Grip", "Number five. Austria. Red, white, red."),
        ("Kik", "[excited] Cut off the top... white over red... Poland!"),
        ("Grip", "[sighs] Nine."),
        ("Kik", "[mischievously] Now cut off the bottom... red over white..."),
        ("Kik", "[excited] Indonesia!"),
        ("Grip", "[smug] Indonesia is Monaco, just wider. Same colors, different shape. Ten."),
    ]),
    ("lookalikes", ["EU_Germany", "EU_Belgium", "EU_Bulgaria", "EU_Lithuania", "EU_Estonia"], "STRIPES", [
        ("Grip", "Numbers six to ten. Germany, Belgium, Bulgaria, Lithuania and Estonia."),
        ("Kik", "[curious] So many stripes... Germany, turned sideways, is Belgium?"),
        ("Grip", "[smug] Same colors, wrong order. And no painting."),
        ("Kik", "[sad] Bulgaria? Lithuania? Estonia?"),
        ("Grip", "[smug] Nothing hidden. Five flags, zero countries."),
    ]),
    ("poland", ["EU_Poland"], "POLAND", [
        ("Grip", "Number eleven. Poland. Finally, the real one."),
        ("Kik", "[mischievously] Flip it upside down..."),
        ("Kik", "[excited] Red over white! Indonesia!"),
        ("Grip", "[annoyed] We found Poland everywhere, and Poland hides Indonesia. Eleven."),
    ]),
    ("czechia", ["EU_Czechia"], "CZECHIA", [
        ("Grip", "Number twelve. Czechia. White, red, and a blue triangle."),
        ("Kik", "[mischievously] Cut off the triangle..."),
        ("Kik", "[excited] Poland!"),
        ("Grip", "[shouting] POLAND AGAIN! Twelve!"),
        ("Kik", "[laughs] Czechia is Poland with a triangle."),
    ]),
    ("ireland", ["EU_Ireland"], "IRELAND", [
        ("Grip", "Number thirteen. Ireland. Green, white, orange."),
        ("Kik", "[curious] Spin it all the way around..."),
        ("Kik", "[excited] Orange, white, green... Ivory Coast!"),
        ("Grip", "[surprised] Ireland hides a country from Africa. Thirteen."),
    ]),
    ("romania", ["EU_Romania"], "ROMANIA", [
        ("Grip", "Number fourteen. Romania. Blue, yellow, red."),
        ("Kik", "[excited] I don't even need to cut! This is Chad!"),
        ("Grip", "[smug] Romania and Chad are almost the same flag. Chad's blue is just a little darker. Fourteen."),
    ]),
    ("latvia", ["EU_Latvia"], "LATVIA", [
        ("Grip", "Number fifteen. Latvia. Dark red, thin white."),
        ("Kik", "[excited] Red, white, red... Austria!"),
        ("Grip", "[smug] Austria is bright red. This is dark red. No painting!"),
        ("Kik", "[sad] So close."),
    ]),
    ("luxembourg", ["EU_Luxembourg"], "LUXEMBOURG", [
        ("Grip", "Number sixteen. Luxembourg."),
        ("Kik", "[excited] Red, white, blue... the Netherlands!"),
        ("Grip", "[smug] Look again. That's light blue. Not the Netherlands."),
        ("Kik", "[mischievously] Fine. Cut off the blue..."),
        ("Kik", "[excited] Monaco!"),
        ("Grip", "[annoyed] Monaco. Fifteen."),
    ]),
    ("crosses", ["EU_Spain", "EU_Finland", "EU_Greece"], "CROSSES", [
        ("Grip", "Numbers seventeen to nineteen. Spain, Finland and Greece."),
        ("Kik", "[curious] A castle, a cross, and more crosses..."),
        ("Grip", "[smug] Nothing hidden. Not even Poland."),
        ("Kik", "[laughs] Europe is running out of Polands."),
    ]),
    ("croatia", ["EU_Croatia"], "CROATIA", [
        ("Grip", "Number twenty. Croatia. With the checkerboard."),
        ("Kik", "[mischievously] Remove the checkerboard..."),
        ("Kik", "[excited] Red, white, blue... the Netherlands!"),
        ("Grip", "[annoyed] For real this time. Sixteen."),
        ("Kik", "[mischievously] Keep the middle, and turn it right..."),
        ("Kik", "[excited] France!"),
        ("Grip", "[sighs] Seventeen."),
    ]),
    ("malta", ["EU_Malta"], "MALTA", [
        ("Grip", "Number twenty-one. Malta. White, red, and a little cross."),
        ("Kik", "[mischievously] Remove the cross, and turn it right..."),
        ("Kik", "[excited] Poland!"),
        ("Grip", "[shouting] Eighteen! Poland is everywhere!"),
    ]),
    ("monaco", ["EU_Monaco"], "MONACO", [
        ("Grip", "Number twenty-two. Monaco. Almost a square."),
        ("Kik", "[mischievously] Flip it..."),
        ("Kik", "[excited] Poland! Again!"),
        ("Grip", "[sighs] Nineteen. I'm not even surprised anymore."),
    ]),
    ("denmark", ["EU_Denmark"], "DENMARK", [
        ("Grip", "Number twenty-three. Denmark. A white cross on red."),
        ("Kik", "[curious] Cut a piece on the right, across the white line..."),
        ("Kik", "[excited] Red, white, red... Austria!"),
        ("Grip", "[surprised] The real Austria this time. Twenty."),
        ("Kik", "[mischievously] Now a small piece at the top, across the other line..."),
        ("Kik", "[excited] Red, white, red, standing up... Peru!"),
        ("Grip", "[surprised] Peru! South America, in Denmark. Twenty-one."),
    ]),
    ("iceland", ["EU_Iceland"], "ICELAND", [
        ("Grip", "Number twenty-four. Iceland."),
        ("Kik", "[curious] Cut a piece on the right, across the cross..."),
        ("Kik", "[excited] Blue, white, red, white, blue... Costa Rica!"),
        ("Grip", "[surprised] Costa Rica. Twenty-two."),
        ("Kik", "[mischievously] Now a tiny piece, red, white, blue, and spin it..."),
        ("Kik", "[excited] France! And if I turn it... the Netherlands!"),
        ("Grip", "[annoyed] Twenty-three, twenty-four. Okay, stop."),
    ]),
    ("norway", ["EU_Norway"], "NORWAY", [
        ("Grip", "Number twenty-five. The last one. Norway."),
        ("Kik", "[curious] Cut a slice on the right, across the cross..."),
        ("Kik", "[excited] Red, white, blue, white, red..."),
        ("Kik", "[excited] Thailand!"),
        ("Grip", "[surprised] Thailand?! A country from Asia, hiding in Norway. Twenty-five."),
        ("Kik", "[laughs] You said you'd eat your glove!"),
        ("Grip", "[annoyed] I said a lot of things."),
    ]),
]

BONUS = ("liechtenstein", ["EU_Liechtenstein"], "BONUS: LIECHTENSTEIN", [
    ("Grip", "[smug] Bonus. Liechtenstein. Blue, red, and a golden crown."),
    ("Kik", "[mischievously] Remove the crown..."),
    ("Kik", "[excited] Blue over red... Haiti!"),
    ("Grip", "[smug] True story. At the nineteen thirty-six Olympics, Liechtenstein noticed its flag was the same as Haiti's."),
    ("Grip", "[laughs] So the next year, they added the crown."),
    ("Kik", "[laughs] They needed a hat to tell them apart!"),
])
STATES.append(BONUS)

OUTRO = [
    ("Grip", "[smug] Final score. Twenty-five hidden flags in twenty-five European flags."),
    ("Kik", "[excited] Plus Haiti! Did you see Thailand coming?"),
    ("Grip", "[smug] Tell us your score in the comments. And which continent should we do next?"),
    ("Kik", "[laughs] Follow, so you don't miss the next one!"),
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
    n = sum(len(f) for k, f, _, _ in STATES if k != "liechtenstein")
    print("drapeaux", n, "turns", len(L), "chars", c, "words", w, "credits", -(-c // 100), "est. s", round(c / 15 + 5.7 * len(STATES)))
    json.dump([{"speakerName": a, "text": t} for a, t in L], open("eu_turns.json", "w"), ensure_ascii=False)
