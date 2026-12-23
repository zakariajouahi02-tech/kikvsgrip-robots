# Kik et Grip : Find the Hidden Flags in 25 African Flags, environ 8 min 30. BROUILLON du 18 dec. 2026, pas encore approuve par Zak.
# Grip = Harry, Kik = Jessica. Chaque segment : (cle, [drapeaux], titre, repliques).
# Apres la 1re replique de chaque segment (Grip annonce le pays), un decompte muet : « PAUSE & FIND IT! ».
# Regle : on peut couper, enlever un signe ou tourner le drapeau. Jamais repeindre.
# Chaque drapeau cache est verifie dans 2 jeux d'images independants : voir afrique_verif.md.
# Pays laisses de cote expres : Gabon, Rwanda, Maurice (cachent l'Ukraine, pays exclu), Tunisie (ressemble a la Turquie).
# On ne nomme pas le Yemen, l'Irak ni la Syrie dans le segment Egypte / Soudan.

INTRO = [
    ("Grip", "[smug] Kik. Twenty-five African flags. And this time, some of them hide countries from Europe, Asia and South America."),
    ("Kik", "[excited] From three continents? In Africa?"),
    ("Grip", "[smug] One flag even hides two European countries at once. You won't find that one."),
    ("Kik", "[mischievously] Watch me. And you at home: pause the video and find them before I do!"),
]

FLAGS = [
    ("madagascar", ["Madagascar"], "MADAGASCAR", [
        ("Grip", "Number one. Madagascar. The big island."),
        ("Kik", "[curious] White on the left, red and green on the right... [mischievously] Cut the top corner. White and red."),
        ("Kik", "[excited] Turn it one way... white on top, red below. Poland!"),
        ("Grip", "[annoyed] Poland. In the first ten seconds."),
        ("Kik", "[excited] Turn it the other way... red on top, white below. Indonesia! And Monaco!"),
        ("Grip", "[sighs] Three countries. In one corner."),
    ]),
    ("mali_guinea", ["Mali", "Guinea"], "MALI & GUINEA", [
        ("Grip", "Numbers two and three. Mali and Guinea. Neighbours."),
        ("Kik", "[surprised] Wait. Green, yellow, red... and red, yellow, green. [excited] Spin Mali around: it's Guinea!"),
        ("Grip", "[smug] And spin Guinea around?"),
        ("Kik", "[laughs] It's Mali! They're hiding inside each other!"),
    ]),
    ("senegal", ["Senegal"], "SENEGAL", [
        ("Grip", "Number four. Senegal. One green star."),
        ("Kik", "[mischievously] Take the star off... Mali again! Spin it... Guinea again!"),
        ("Grip", "[annoyed] One star. That's all that keeps three countries apart."),
    ]),
    ("ivory_niger", ["Ivory_Coast", "Niger"], "IVORY COAST & NIGER", [
        ("Grip", "Numbers five and six. Ivory Coast and Niger."),
        ("Kik", "[excited] Orange, white, green... Spin Ivory Coast around: green, white, orange. Ireland!"),
        ("Grip", "[smug] Easy one. Now Niger."),
        ("Kik", "[curious] Same colours, lying down, with an orange dot. Cut next to the dot, stand it up..."),
        ("Kik", "[excited] Ivory Coast! And the other way up... Ireland again!"),
        ("Grip", "[sighs] Ireland is on another continent, and it's here twice."),
    ]),
    ("ghana_ethiopia", ["Ghana", "Ethiopia"], "GHANA & ETHIOPIA", [
        ("Grip", "Numbers seven and eight. Ghana and Ethiopia."),
        ("Kik", "[curious] Ghana: red, yellow, green, with a black star. Take the star off..."),
        ("Kik", "[excited] Bolivia! That's South America!"),
        ("Grip", "[surprised] Bolivia. On the other side of the ocean. Fine."),
        ("Kik", "[mischievously] And Ethiopia: cut beside the blue circle, flip it upside down... Bolivia again!"),
        ("Grip", "[annoyed] Two African flags, one South American country."),
    ]),
    ("cameroon", ["Cameroon"], "CAMEROON", [
        ("Grip", "Number nine. Cameroon. Same three colours."),
        ("Kik", "[excited] Green, red, yellow... Mali! No... Guinea! No..."),
        ("Grip", "[smug] Red is in the middle. No country has that order. Nothing hidden."),
        ("Kik", "[sad] So close. Three times."),
    ]),
    ("egypt_sudan", ["Egypt", "Sudan"], "EGYPT & SUDAN", [
        ("Grip", "Numbers ten and eleven. Egypt and Sudan. Red, white, black."),
        ("Kik", "[mischievously] Cut beside the eagle and leave the black stripe. Red on top, white below..."),
        ("Kik", "[excited] Indonesia and Monaco again! Flip it: Poland again!"),
        ("Grip", "[shouting] How many times is Poland in Africa?"),
        ("Kik", "[laughs] Three so far. I'm counting."),
    ]),
    ("chad_eswatini", ["Chad", "Eswatini"], "CHAD & ESWATINI", [
        ("Grip", "Numbers twelve and thirteen. Chad and Eswatini."),
        ("Kik", "[excited] Chad I know! Blue, yellow, red. It's Romania's twin!"),
        ("Grip", "[smug] Good memory. But where is Chad hiding in Eswatini?"),
        ("Kik", "[curious] Blue, a thin yellow line, red, and a big shield... [mischievously] Cut beside the shield. Stand it up."),
        ("Kik", "[excited] Blue, yellow, red. Chad! And Romania!"),
        ("Grip", "[sighs] Two for the price of one."),
    ]),
    ("nothing", ["Morocco", "Nigeria", "Somalia", "Tanzania"], "NOTHING HIDDEN?", [
        ("Grip", "[smug] Numbers fourteen to seventeen. Morocco, Nigeria, Somalia, Tanzania."),
        ("Kik", "[curious] Morocco without the star is just... red. Nigeria: green, white, green. Somalia: one star. Tanzania goes sideways."),
        ("Grip", "[smug] Four flags. Zero hidden countries."),
        ("Kik", "[sad] Not even a little Poland?"),
        ("Grip", "[smug] Not even a little Poland."),
    ]),
    ("sierra_leone", ["Sierra_Leone", "Central_African_Republic"], "SIERRA LEONE & C.A.R.", [
        ("Grip", "Numbers eighteen and nineteen. Sierra Leone and the Central African Republic."),
        ("Kik", "[curious] Sierra Leone: green, white, blue. Nothing in there. [surprised] But look at the other one!"),
        ("Kik", "[mischievously] Cut the corner with blue, white and green. Flip it upside down..."),
        ("Kik", "[excited] Green, white, blue. Sierra Leone!"),
        ("Grip", "[surprised] An African flag hiding in an African flag. I'll allow it."),
    ]),
    ("south_africa", ["South_Africa"], "SOUTH AFRICA", [
        ("Grip", "Number twenty. South Africa. Six colours. Good luck."),
        ("Kik", "[curious] On the right side: red, white, green, white, blue... [excited] Green, white, blue. Sierra Leone again!"),
        ("Grip", "[annoyed] Again?"),
        ("Kik", "[mischievously] And red, white, green... Hungary! Stand it up... Italy!"),
        ("Grip", "[shouting] Three countries on one side of one flag!"),
    ]),
    ("eq_guinea", ["Equatorial_Guinea"], "EQUATORIAL GUINEA", [
        ("Grip", "Number twenty-one. Equatorial Guinea."),
        ("Kik", "[excited] Green, white, red! Cut the right side, flip it: Hungary again! Stand it up: Italy again!"),
        ("Grip", "[sighs] Hungary has never been this far south."),
    ]),
    ("cabo_verde", ["Cape_Verde"], "CABO VERDE", [
        ("Grip", "Number twenty-two. Cabo Verde. Ten stars for ten islands."),
        ("Kik", "[curious] Blue, with a white, red, white stripe... [mischievously] Cut from the red stripe down. Red, white, blue."),
        ("Kik", "[excited] The Netherlands! Now take blue, white, red and stand it up... France!"),
        ("Grip", "[annoyed] France and the Netherlands. In the middle of the Atlantic."),
    ]),
    ("liberia", ["Liberia"], "LIBERIA", [
        ("Grip", "Number twenty-three. Liberia. One star, eleven stripes."),
        ("Kik", "[excited] Stripes! I love stripes. Cut three of them: red, white, red. Austria!"),
        ("Kik", "[mischievously] Cut two: white and red. Poland. Number four!"),
        ("Grip", "[smug] And there are more countries hiding in that flag. I'm not telling you which."),
    ]),
    ("zimbabwe", ["Zimbabwe"], "ZIMBABWE", [
        ("Grip", "Number twenty-four. Zimbabwe. Seven stripes and a stone bird."),
        ("Kik", "[curious] Green, yellow, red, black, red, yellow, green... [excited] The bottom three: red, yellow, green. Bolivia, number three!"),
        ("Kik", "[surprised] Wait. Black, red, yellow, right in the middle..."),
        ("Kik", "[excited] Germany!"),
        ("Grip", "[shouting] Germany? In Zimbabwe?"),
    ]),
    ("uganda", ["Uganda"], "UGANDA", [
        ("Grip", "[smug] Number twenty-five. Uganda. This is the one with two European countries. Nobody finds both."),
        ("Kik", "[curious] Black, yellow, red, black, yellow, red, and a bird in the middle..."),
        ("Kik", "[mischievously] Cut three stripes beside the bird: black, yellow, red. Stand it up..."),
        ("Kik", "[excited] Belgium!"),
        ("Grip", "[annoyed] That's one. The second one is impossible."),
        ("Kik", "[mischievously] Slide down one stripe: yellow, red, black. Flip it upside down. Black, red, yellow..."),
        ("Kik", "[excited] Germany again!"),
        ("Grip", "[shouting] I'm done with this continent!"),
    ]),
]

OUTRO = [
    ("Grip", "[smug] Final score. Eighteen countries hiding in twenty-five African flags."),
    ("Kik", "[excited] How many did you find before me?"),
    ("Grip", "[smug] And more are still hiding in Liberia's flag. Which countries? Tell us in the comments."),
    ("Kik", "[laughs] Follow, so you don't miss the next continent!"),
]


def all_lines():
    out = list(INTRO)
    for _, _, _, lines in FLAGS:
        out += lines
    return out + OUTRO


if __name__ == "__main__":
    import re
    L = all_lines()
    c = sum(len(t) for _, t in L)
    w = sum(len(re.sub(r"\[[^\]]*\]", "", t).split()) for _, t in L)
    n = sum(len(f) for _, f, _, _ in FLAGS)
    print("drapeaux", n, "segments", len(FLAGS), "repliques", len(L), "caracteres", c, "mots", w,
          "credits vidIQ", -(-c // 100), "duree est. s", round(c / 15 + 5.7 * len(FLAGS)))
