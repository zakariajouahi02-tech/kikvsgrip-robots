# Kik et Grip : Find the Hidden Flags in 25 MORE US State Flags (Part 2), environ 7 min.
# Grip = Harry, Kik = Jessica. Chaque segment : (cle, [fichiers png dans hi/], titre, repliques).
# Apres la 1re replique de chaque segment (Grip annonce l'etat), un decompte muet : « PAUSE & FIND IT! ».
# Regle : on peut couper, enlever un signe ou tourner le drapeau. Jamais repeindre.

INTRO = [
    ("Grip", "[smug] Kik. Part two. Twenty-five more state flags. And these are the hard ones."),
    ("Kik", "[excited] Harder than Texas?"),
    ("Grip", "[smug] Way harder. Most of them hide nothing. But one of them hides a country from the other side of the world."),
    ("Kik", "[curious] The other side of the world? In America?"),
    ("Grip", "[smug] And you at home: pause the video and try to find them before Kik."),
]

STATES = [
    ("utah", ["Utah"], "UTAH", [
        ("Grip", "Number one. Utah. Brand new flag, from twenty twenty-four."),
        ("Kik", "[curious] Mountains and a beehive... [mischievously] Cut off the left side, under the mountains."),
        ("Kik", "[excited] White on top, red on the bottom... Poland!"),
        ("Grip", "[sighs] Poland. Again. That's five times now."),
        ("Kik", "[mischievously] Wait. Take the right side and flip it upside down."),
        ("Kik", "[excited] Red, white, blue... the Netherlands!"),
        ("Grip", "[annoyed] With upside-down mountains. Fine. Two."),
    ]),
    ("washington", ["Washington"], "WASHINGTON", [
        ("Grip", "Number two. Washington. The only green state flag."),
        ("Kik", "[excited] Green flag, circle in the middle... Bangladesh!"),
        ("Grip", "[shouting] That circle is George Washington's face!"),
        ("Kik", "[laughs] Bangladesh, with a president."),
    ]),
    ("mississippi", ["Mississippi"], "MISSISSIPPI", [
        ("Grip", "Number three. Mississippi. Also a brand new flag."),
        ("Kik", "[curious] Turn it sideways... red, blue, red, and something white in the middle..."),
        ("Kik", "[excited] Laos!"),
        ("Grip", "[smug] Laos has a white circle. That's a magnolia. And Laos has no gold lines."),
        ("Kik", "[sad] So close."),
    ]),
    ("nevada", ["Nevada"], "NEVADA", [
        ("Grip", "Number four. Nevada. Battle born."),
        ("Kik", "[excited] A white star on blue... Somalia!"),
        ("Grip", "[annoyed] Somalia's star is alone, right in the middle, on light blue."),
        ("Kik", "[mischievously] So I just move the star to the middle..."),
        ("Grip", "[shouting] No moving! No painting! Those are the rules!"),
    ]),
    ("maryland", ["Maryland"], "MARYLAND", [
        ("Grip", "Number five. Maryland. The coolest flag in America."),
        ("Kik", "[excited] A white cross on red... Switzerland!"),
        ("Grip", "[smug] Look closer. It's half a cross, and it ends in little clovers."),
        ("Kik", "[sad] Switzerland has no clovers?"),
        ("Grip", "[smug] Switzerland has chocolate. Not clovers."),
    ]),
    ("bluseals", ["Michigan", "New_York", "North_Dakota", "Pennsylvania", "Vermont",
                  "Connecticut", "Maine", "New_Hampshire", "Virginia", "Wisconsin"], "BLUE SEALS", [
        ("Grip", "[smug] Numbers six to fifteen. Ten states at once."),
        ("Kik", "[surprised] Wait... they're all the same! Blue, with a big seal in the middle!"),
        ("Grip", "[smug] Ten blue flags. Nothing hidden. Not one."),
        ("Kik", "[laughs] Ten states, one flag!"),
        ("Grip", "[annoyed] Hey, Wisconsin writes its name on it. So you don't get lost."),
    ]),
    ("delaware", ["Delaware"], "DELAWARE", [
        ("Grip", "Number sixteen. Delaware. The first state."),
        ("Kik", "[excited] A yellow diamond! Brazil!"),
        ("Grip", "[annoyed] You said Brazil in part one too. The background is gray-blue, not green."),
        ("Kik", "[laughs] I see Brazil everywhere."),
    ]),
    ("southdakota", ["South_Dakota"], "SOUTH DAKOTA", [
        ("Grip", "Number seventeen. South Dakota."),
        ("Kik", "[excited] A golden sun! Argentina!"),
        ("Grip", "[smug] Argentina's sun sits on a white stripe. No stripes here."),
        ("Kik", "[curious] Uruguay?"),
        ("Grip", "[shouting] Also stripes!"),
    ]),
    ("minnesota", ["Minnesota"], "MINNESOTA", [
        ("Grip", "Number eighteen. Minnesota. Another new one, from twenty twenty-four."),
        ("Kik", "[curious] A white star with eight points... like a compass."),
        ("Grip", "[smug] The North Star. Minnesota is the Star of the North."),
        ("Kik", "[sad] And zero flags. Next!"),
    ]),
    ("illinois", ["Illinois"], "ILLINOIS", [
        ("Grip", "Number nineteen. Illinois. [smug] It writes its own name, in case you forget."),
        ("Kik", "[excited] The shield! Red and white stripes... Peru!"),
        ("Grip", "[annoyed] Peru has three stripes, straight up. That shield has thirteen, and they're tilted!"),
        ("Kik", "[mischievously] Tilt your head."),
        ("Grip", "[shouting] No tilting your head!"),
    ]),
    ("moreseals", ["Massachusetts", "New_Jersey", "West_Virginia"], "MORE SEALS", [
        ("Grip", "Numbers twenty to twenty-two. Three more."),
        ("Kik", "[curious] White, yellow, and white with a blue frame..."),
        ("Grip", "[smug] Seals again. Nothing hidden."),
        ("Kik", "[laughs] New Jersey is the color of a croissant."),
    ]),
    ("rhodeisland", ["Rhode_Island"], "RHODE ISLAND", [
        ("Grip", "Number twenty-three. Rhode Island. The smallest state."),
        ("Kik", "[curious] An anchor, thirteen stars, and the word Hope."),
        ("Grip", "[smug] Any flag?"),
        ("Kik", "[sad] No. But I still have hope."),
    ]),
    ("oklahoma", ["Oklahoma"], "OKLAHOMA", [
        ("Grip", "Number twenty-four. Oklahoma."),
        ("Kik", "[curious] A shield, a peace pipe, an olive branch... and the name, in case you forget."),
        ("Grip", "[smug] Zero?"),
        ("Kik", "[sad] Zero."),
        ("Grip", "[smug] Now the last one. This is where the faraway country hides."),
    ]),
    ("wyoming", ["Wyoming"], "WYOMING", [
        ("Grip", "Number twenty-five. Wyoming. The bison."),
        ("Kik", "[curious] Red, white, blue, white, red... [excited] Take a slice, top to bottom!"),
        ("Grip", "[annoyed] That's a skinny stick."),
        ("Kik", "[mischievously] Remove the bison... and make it wide..."),
        ("Kik", "[excited] Now squeeze the blue... Thailand!"),
        ("Grip", "[surprised] Thailand. From the other side of the world. In Wyoming."),
        ("Kik", "[laughs] Told you! Asia, in America!"),
    ]),
]

BONUS = ("dc", ["DC"], "BONUS: WASHINGTON, D.C.", [
    ("Grip", "[smug] Bonus. Washington, D.C. Not even a state."),
    ("Kik", "[excited] Cut under the stars. White, then red... Poland!"),
    ("Grip", "[shouting] POLAND! SIX TIMES!"),
    ("Kik", "[mischievously] And one bar lower. Red, then white... Indonesia! And Monaco!"),
    ("Grip", "[shouting] I'm done with this country!"),
])
STATES.append(BONUS)

OUTRO = [
    ("Grip", "[smug] Final score. Three flags hidden in twenty-five states."),
    ("Kik", "[excited] And Thailand! How many did you find before me?"),
    ("Grip", "[smug] Tell us your score in the comments. Did you see Thailand coming?"),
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
    n = sum(len(f) for k, f, _, _ in STATES if k != "dc")
    print("etats", n, "turns", len(L), "chars", c, "words", w, "credits", -(-c // 100), "est. s", round(c / 15 + 5.7 * len(STATES)))
    json.dump([{"speakerName": a, "text": t} for a, t in L], open("states2_turns.json", "w"), ensure_ascii=False)
