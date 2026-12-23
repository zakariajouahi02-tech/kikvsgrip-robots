# Kik et Grip : Find the Odd One Out! PART 2 (quiz de drapeaux, 30 manches, environ 8 min)
# Grip = Harry (pose la question), Kik = Jessica (repond). Apres la question : 4 drapeaux + decompte muet.
# Chaque manche : (question a l'ecran, [4 codes flag-icons], code de l'intrus, repliques).
# Les noms affiches sous les drapeaux viennent de NAMES.

NAMES = {
    "fr": "FRANCE", "it": "ITALY", "es": "SPAIN", "br": "BRAZIL", "jp": "JAPAN", "ca": "CANADA", "se": "SWEDEN",
    "tr": "TURKEY", "us": "USA", "cn": "CHINA", "vn": "VIETNAM", "co": "COLOMBIA", "pe": "PERU", "cl": "CHILE",
    "pa": "PANAMA", "de": "GERMANY", "gb": "UK", "is": "ICELAND", "mg": "MADAGASCAR", "cu": "CUBA", "texas": "TEXAS",
    "mx": "MEXICO", "al": "ALBANIA", "ug": "UGANDA", "ar": "ARGENTINA", "pt": "PORTUGAL", "no": "NORWAY",
    "fi": "FINLAND", "ch": "SWITZERLAND", "qa": "QATAR", "nl": "NETHERLANDS", "bo": "BOLIVIA", "pl": "POLAND",
    "id": "INDONESIA", "th": "THAILAND", "ke": "KENYA", "np": "NEPAL", "pk": "PAKISTAN", "dz": "ALGERIA",
    "eg": "EGYPT", "ma": "MOROCCO", "sn": "SENEGAL", "gh": "GHANA", "jm": "JAMAICA", "uy": "URUGUAY",
    "kg": "KYRGYZSTAN", "ng": "NIGERIA", "ne": "NIGER", "td": "CHAD", "ht": "HAITI", "be": "BELGIUM",
    "fj": "FIJI", "dk": "DENMARK", "gr": "GREECE", "au": "AUSTRALIA", "za": "SOUTH AFRICA", "so": "SOMALIA",
    "lb": "LEBANON", "cy": "CYPRUS", "nz": "NEW ZEALAND", "ro": "ROMANIA",
    "ie": "IRELAND", "gr": "GREECE", "at": "AUSTRIA", "bd": "BANGLADESH", "kr": "SOUTH KOREA",
    "gb-eng": "ENGLAND", "gb-sct": "SCOTLAND", "gb-wls": "WALES", "zm": "ZAMBIA", "pg": "PAPUA NEW GUINEA",
    "ec": "ECUADOR", "hu": "HUNGARY", "cz": "CZECHIA", "ph": "PHILIPPINES", "cr": "COSTA RICA",
    "hn": "HONDURAS", "si": "SLOVENIA", "tn": "TUNISIA", "my": "MALAYSIA", "et": "ETHIOPIA", "lu": "LUXEMBOURG",
}


INTRO = [
    ("Grip", "[smug] Kik. Last time you got twenty-nine. Thirty new rounds. Four flags. One doesn't belong."),
    ("Kik", "[excited] Part two! I'm ready!"),
    ("Grip", "[smug] Five seconds per round. And you at home, count your points!"),
    ("Grip", "Level one. Easy."),
]

ROUNDS = [
    # niveau 1 : facile
    ("NO STRIPES?", ["fr", "it", "ie", "ch"], "ch", [
        ("Grip", "Round one. Which flag has no stripes?"),
        ("Kik", "[excited] Switzerland! Just a white cross!"),
        ("Grip", "[annoyed] Too easy."),
    ]),
    ("NOT RED, WHITE AND BLUE?", ["us", "gb", "nl", "mx"], "mx", [
        ("Grip", "Round two. Which flag is not red, white and blue?"),
        ("Kik", "[excited] Mexico! It has green!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN EUROPE?", ["de", "gr", "be", "au"], "au", [
        ("Grip", "Round three. Which country is not in Europe?"),
        ("Kik", "[laughs] Australia! It's on the other side of the world!"),
        ("Grip", "[sighs] Correct again."),
    ]),
    ("STRIPES GO SIDEWAYS?", ["fr", "it", "ie", "de"], "de", [
        ("Grip", "Round four. Which flag has stripes that go sideways?"),
        ("Kik", "[excited] Germany! The others go up and down!"),
        ("Grip", "Correct."),
    ]),
    ("NO YELLOW?", ["es", "co", "se", "at"], "at", [
        ("Grip", "Round five. Which flag has no yellow?"),
        ("Kik", "[excited] Austria! Just red and white!"),
        ("Grip", "Correct."),
    ]),
    ("DRIVES ON THE RIGHT?", ["gb", "jp", "au", "ca"], "ca", [
        ("Grip", "[smug] Round six. Which country drives on the right?"),
        ("Kik", "[curious] The UK, Japan and Australia drive on the left... [excited] Canada!"),
        ("Grip", "[annoyed] Show-off."),
    ]),
    ("NO CIRCLE?", ["jp", "bd", "kr", "gr"], "gr", [
        ("Grip", "Round seven. Which flag has no circle?"),
        ("Kik", "[excited] Greece! Stripes and a cross!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN THE UK?", ["gb-eng", "gb-sct", "gb-wls", "ie"], "ie", [
        ("Grip", "Round eight. Which one is not part of the UK?"),
        ("Kik", "[excited] Ireland! It's its own country!"),
        ("Grip", "[surprised] Eight out of eight. Level two. Medium."),
    ]),
    # niveau 2 : moyen
    ("NO FRENCH?", ["fr", "be", "sn", "br"], "br", [
        ("Grip", "Round nine. Which country doesn't speak French?"),
        ("Kik", "[excited] Brazil! They speak Portuguese!"),
        ("Grip", "Correct."),
    ]),
    ("NO KING OR QUEEN?", ["gb", "es", "se", "fr"], "fr", [
        ("Grip", "[smug] Round ten. Which country has no king or queen?"),
        ("Kik", "[excited] France! It's a republic!"),
        ("Grip", "[sighs] Correct."),
    ]),
    ("NO BIRD?", ["zm", "pg", "ec", "ng"], "ng", [
        ("Grip", "Round eleven. Which flag has no bird?"),
        ("Kik", "[curious] An eagle, a bird of paradise, a condor... [excited] Nigeria!"),
        ("Grip", "[surprised] Correct!"),
    ]),
    ("HAS A COAST?", ["ch", "at", "hu", "it"], "it", [
        ("Grip", "Round twelve. Which country has a coast?"),
        ("Kik", "[excited] Italy! The other three have no sea at all!"),
        ("Grip", "Correct."),
    ]),
    ("NOT ON THE EQUATOR?", ["ec", "br", "ke", "eg"], "eg", [
        ("Grip", "Round thirteen. Which country is not on the equator?"),
        ("Kik", "[excited] Egypt! It's way up north!"),
        ("Grip", "Correct."),
    ]),
    ("HAS A DRAGON?", ["gb-wls", "jp", "ch", "dk"], "gb-wls", [
        ("Grip", "[smug] Round fourteen. Which flag has a dragon?"),
        ("Kik", "[laughs] Wales! A big red dragon!"),
        ("Grip", "[annoyed] Of course you saw it."),
    ]),
    ("NO TRIANGLE?", ["cz", "cu", "ph", "nl"], "nl", [
        ("Grip", "Round fifteen. Which flag has no triangle?"),
        ("Kik", "[excited] the Netherlands! Just three stripes!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN CENTRAL AMERICA?", ["cr", "pa", "hn", "pe"], "pe", [
        ("Grip", "Round sixteen. Which country is not in Central America?"),
        ("Kik", "[excited] Peru! It's in South America!"),
        ("Grip", "[smug] Sixteen. Level three. Hard."),
    ]),
    # niveau 3 : difficile
    ("DOESN'T TOUCH BRAZIL?", ["ar", "pe", "co", "cl"], "cl", [
        ("Grip", "Round seventeen. Which country doesn't touch Brazil?"),
        ("Kik", "[excited] Peru!"),
        ("Grip", "[laughs] Wrong! Chile. The Andes and Bolivia are in the way."),
        ("Kik", "[sad] South America is too big."),
    ]),
    ("NO ARABIC?", ["ma", "dz", "eg", "sn"], "sn", [
        ("Grip", "Round eighteen. Which country doesn't speak Arabic?"),
        ("Kik", "[excited] Senegal! They speak French and Wolof!"),
        ("Grip", "Correct."),
    ]),
    ("NEVER WON A WORLD CUP?", ["uy", "ar", "es", "be"], "be", [
        ("Grip", "[smug] Round nineteen. Which country never won a World Cup?"),
        ("Kik", "[curious] Uruguay did, Argentina did, Spain did... [excited] Belgium!"),
        ("Grip", "[surprised] Correct."),
    ]),
    ("NO ALPS?", ["ch", "at", "si", "dk"], "dk", [
        ("Grip", "Round twenty. Which country has no Alps?"),
        ("Kik", "[excited] Denmark! It's super flat!"),
        ("Grip", "Correct."),
    ]),
    ("MORE THAN THREE COLORS?", ["za", "fr", "it", "de"], "za", [
        ("Grip", "Round twenty-one. Which flag has more than three colors?"),
        ("Kik", "[excited] South Africa! It has six!"),
        ("Grip", "Correct."),
    ]),
    ("NO MOON?", ["dz", "tn", "my", "ca"], "ca", [
        ("Grip", "Round twenty-two. Which flag has no moon?"),
        ("Kik", "[excited] Canada! Just a maple leaf!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN THE ANDES?", ["pe", "cl", "bo", "uy"], "uy", [
        ("Grip", "Round twenty-three. Which country has no Andes mountains?"),
        ("Kik", "[excited] Uruguay! It's pretty flat!"),
        ("Grip", "[annoyed] Hmm. Correct."),
    ]),
    ("NOT ON THE MEDITERRANEAN?", ["it", "gr", "es", "pt"], "pt", [
        ("Grip", "[smug] Round twenty-four. Which country doesn't touch the Mediterranean Sea?"),
        ("Kik", "[excited] Portugal! Only the Atlantic!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN THE AMAZON?", ["br", "pe", "co", "ar"], "ar", [
        ("Grip", "Round twenty-five. Which country has no Amazon rainforest?"),
        ("Kik", "[excited] Argentina! It's too far south!"),
        ("Grip", "Correct."),
    ]),
    ("NOT ON THE NILE?", ["eg", "ug", "et", "ma"], "ma", [
        ("Grip", "Round twenty-six. Which country is not on the Nile?"),
        ("Kik", "[excited] Morocco! No Nile there!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN THE EU?", ["fr", "de", "it", "no"], "no", [
        ("Grip", "Round twenty-seven. Which country is not in the European Union?"),
        ("Kik", "[excited] Norway! It said no!"),
        ("Grip", "[surprised] Correct."),
    ]),
    ("NOT IN THE SOUTH?", ["au", "nz", "za", "jp"], "jp", [
        ("Grip", "Round twenty-eight. Which country is not in the Southern Hemisphere?"),
        ("Kik", "[excited] Japan! It's up north!"),
        ("Grip", "Correct."),
    ]),
    ("DOESN'T TOUCH GERMANY?", ["fr", "pl", "at", "it"], "it", [
        ("Grip", "Round twenty-nine. Which country doesn't touch Germany?"),
        ("Kik", "[excited] Italy! Austria and Switzerland are in the way!"),
        ("Grip", "[smug] Correct. And now... the final round. Impossible."),
    ]),
    ("WHICH ONE IS LUXEMBOURG?", ["nl", "lu", "nl", "nl"], "lu", [
        ("Grip", "[smug] Round thirty. Three of these are the Netherlands. One is Luxembourg. Which one?"),
        ("Kik", "[surprised] They're the same flag!"),
        ("Grip", "[smug] Look at the blue."),
        ("Kik", "[shouting] Number two! The blue is lighter!"),
        ("Grip", "[surprised] Impossible... Correct!"),
    ]),
]

OUTRO = [
    ("Kik", "[excited] Twenty-nine out of thirty again! How many did you get?"),
    ("Grip", "[smug] Tell us your score in the comments. And follow for part three!"),
]

# manche 17 : Kik se trompe
WRONG = ("pe", "Peru", "Chile")
# manche 30 : la bonne reponse dite par Kik
FINAL_WORD = "Number two"


def all_lines():
    out = list(INTRO)
    for r in ROUNDS:
        out += r[3]
    return out + OUTRO


if __name__ == "__main__":
    L = all_lines()
    c = sum(len(t) for _, t in L)
    print("rounds", len(ROUNDS), "turns", len(L), "chars", c, "credits", -(-c // 100), "est. s", round(c / 15 + 5.5 * len(ROUNDS) + 1.2 * len(ROUNDS)))
