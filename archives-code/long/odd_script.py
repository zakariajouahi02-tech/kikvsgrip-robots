# Kik et Grip : Find the Odd One Out! (quiz de drapeaux, 30 manches, environ 8 min)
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
}

INTRO = [
    ("Grip", "[smug] Kik. Thirty rounds. Four flags each time. One of them doesn't belong."),
    ("Kik", "[excited] Find the odd one out? I love this game!"),
    ("Grip", "[smug] Five seconds per round. And you at home, play with us. Count your points!"),
    ("Grip", "Level one. Easy."),
]

ROUNDS = [
    # niveau 1 : facile
    ("NOT IN EUROPE?", ["fr", "it", "es", "br"], "br", [
        ("Grip", "Round one. Which country is not in Europe?"),
        ("Kik", "[excited] Brazil! It's in South America!"),
        ("Grip", "[annoyed] Too easy."),
    ]),
    ("NO RED?", ["jp", "ca", "se", "tr"], "se", [
        ("Grip", "Round two. Which flag has no red?"),
        ("Kik", "[excited] Sweden! Just blue and yellow!"),
        ("Grip", "Correct."),
    ]),
    ("NO STAR?", ["us", "cn", "vn", "jp"], "jp", [
        ("Grip", "Round three. Which flag has no star?"),
        ("Kik", "[excited] Japan! Just a red circle!"),
        ("Grip", "[sighs] Correct again."),
    ]),
    ("NOT IN SOUTH AMERICA?", ["co", "pe", "cl", "pa"], "pa", [
        ("Grip", "Round four. Which one is not in South America?"),
        ("Kik", "[curious] Hmm... [excited] Panama! It's in Central America!"),
        ("Grip", "[surprised] Nice."),
    ]),
    ("NO BLUE?", ["de", "fr", "gb", "us"], "de", [
        ("Grip", "Round five. Which flag has no blue?"),
        ("Kik", "[excited] Germany! Black, red and gold!"),
        ("Grip", "Correct."),
    ]),
    ("NOT AN ISLAND?", ["jp", "is", "mg", "pe"], "pe", [
        ("Grip", "Round six. Which country is not an island?"),
        ("Kik", "[excited] Peru! Japan, Iceland and Madagascar are islands!"),
        ("Grip", "[annoyed] Show-off."),
    ]),
    ("NOT A COUNTRY?", ["cl", "cu", "texas", "pa"], "texas", [
        ("Grip", "[smug] Round seven. Which one is not a country?"),
        ("Kik", "[laughs] Texas! That's a state!"),
        ("Grip", "[smug] Don't tell Texas."),
    ]),
    ("NO ANIMAL?", ["mx", "al", "ug", "it"], "it", [
        ("Grip", "Round eight. Which flag has no animal?"),
        ("Kik", "[curious] Mexico has an eagle, Albania too, Uganda has a bird... [excited] Italy!"),
        ("Grip", "[surprised] Eight out of eight. Level two. Medium."),
    ]),
    # niveau 2 : moyen
    ("NOT SPANISH-SPEAKING?", ["mx", "es", "ar", "pt"], "pt", [
        ("Grip", "Round nine. Which country doesn't speak Spanish?"),
        ("Kik", "[excited] Portugal! They speak Portuguese!"),
        ("Grip", "Correct."),
    ]),
    ("NOT A NORDIC CROSS?", ["se", "no", "fi", "ch"], "ch", [
        ("Grip", "Round ten. Which cross is not a Nordic cross?"),
        ("Kik", "[excited] Switzerland! The cross is right in the middle!"),
        ("Grip", "[sighs] Correct."),
    ]),
    ("NEVER HOSTED A WORLD CUP?", ["br", "mx", "qa", "nl"], "nl", [
        ("Grip", "[smug] Round eleven. Which country never hosted a World Cup?"),
        ("Kik", "[curious] Qatar did, Mexico did, Brazil did... [excited] the Netherlands!"),
        ("Grip", "[surprised] Correct!"),
    ]),
    ("NO SEA?", ["bo", "pe", "cl", "br"], "bo", [
        ("Grip", "Round twelve. Which country has no sea?"),
        ("Kik", "[excited] Bolivia! No coast at all!"),
        ("Grip", "Correct."),
    ]),
    ("NO EURO?", ["fr", "de", "it", "pl"], "pl", [
        ("Grip", "Round thirteen. Which country doesn't use the euro?"),
        ("Kik", "[laughs] Poland! My favorite country!"),
        ("Grip", "[annoyed] Of course you knew that one."),
    ]),
    ("NOT IN ASIA?", ["id", "jp", "th", "ke"], "ke", [
        ("Grip", "Round fourteen. Which country is not in Asia?"),
        ("Kik", "[excited] Kenya! It's in Africa!"),
        ("Grip", "Correct."),
    ]),
    ("NOT A RECTANGLE?", ["jp", "br", "np", "ca"], "np", [
        ("Grip", "[smug] Round fifteen. Which flag is not a rectangle?"),
        ("Kik", "[excited] Nepal! Two triangles!"),
        ("Grip", "[surprised] The only one in the world."),
    ]),
    ("NO CRESCENT MOON?", ["tr", "pk", "dz", "eg"], "eg", [
        ("Grip", "Round sixteen. Which flag has no crescent moon?"),
        ("Kik", "[curious] Turkey, Pakistan, Algeria have a moon... [excited] Egypt! It has an eagle!"),
        ("Grip", "[smug] Sixteen. Level three. Hard."),
    ]),
    # niveau 3 : difficile
    ("NOT IN AFRICA?", ["ma", "sn", "gh", "jm"], "jm", [
        ("Grip", "Round seventeen. Which country is not in Africa?"),
        ("Kik", "[excited] Ghana!"),
        ("Grip", "[laughs] Wrong! Jamaica. It's in the Caribbean."),
        ("Kik", "[sad] The colors tricked me."),
    ]),
    ("NO SUN?", ["ar", "uy", "kg", "cl"], "cl", [
        ("Grip", "Round eighteen. Which flag has no sun?"),
        ("Kik", "[excited] Chile! It's a star, not a sun!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN AFRICA?", ["ng", "ne", "td", "ht"], "ht", [
        ("Grip", "Round nineteen. Which one is not in Africa? Again."),
        ("Kik", "[mischievously] Not falling for it twice... [excited] Haiti!"),
        ("Grip", "[surprised] Correct."),
    ]),
    ("DOESN'T BORDER FRANCE?", ["es", "be", "it", "pt"], "pt", [
        ("Grip", "Round twenty. Which country doesn't touch France?"),
        ("Kik", "[excited] Portugal! Spain is in the way!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN THE CARIBBEAN?", ["jm", "cu", "ht", "fj"], "fj", [
        ("Grip", "Round twenty-one. Which one is not in the Caribbean?"),
        ("Kik", "[excited] Fiji! It's in the Pacific!"),
        ("Grip", "Correct."),
    ]),
    ("NO CROSS?", ["gb", "dk", "gr", "ca"], "ca", [
        ("Grip", "Round twenty-two. Which flag has no cross?"),
        ("Kik", "[curious] Greece has one in the corner... [excited] Canada!"),
        ("Grip", "[annoyed] Hmm. Correct."),
    ]),
    ("NOT IN THE SOUTH?", ["au", "ar", "za", "mx"], "mx", [
        ("Grip", "Round twenty-three. Which country is not in the Southern Hemisphere?"),
        ("Kik", "[excited] Mexico! It's up north!"),
        ("Grip", "Correct."),
    ]),
    ("MORE THAN ONE STAR?", ["so", "vn", "ma", "br"], "br", [
        ("Grip", "Round twenty-four. Which flag has more than one star?"),
        ("Kik", "[excited] Brazil! It has a whole sky of stars!"),
        ("Grip", "Twenty-seven stars. Correct."),
    ]),
    ("NO GREEN?", ["br", "mx", "it", "fr"], "fr", [
        ("Grip", "Round twenty-five. Which flag has no green?"),
        ("Kik", "[excited] France! Blue, white, red!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN NORTH AMERICA?", ["ca", "mx", "us", "co"], "co", [
        ("Grip", "Round twenty-six. Which country is not in North America?"),
        ("Kik", "[excited] Colombia! South America!"),
        ("Grip", "Correct."),
    ]),
    ("NO PLANT?", ["lb", "ca", "cy", "no"], "no", [
        ("Grip", "Round twenty-seven. Which flag has no plant?"),
        ("Kik", "[curious] A tree, a leaf, some branches... [excited] Norway!"),
        ("Grip", "Correct."),
    ]),
    ("NOT ONLY RED AND WHITE?", ["pl", "ca", "ch", "es"], "es", [
        ("Grip", "Round twenty-eight. Which flag is not just red and white?"),
        ("Kik", "[excited] Spain! It has yellow!"),
        ("Grip", "Correct."),
    ]),
    ("NOT IN OCEANIA?", ["au", "nz", "fj", "ar"], "ar", [
        ("Grip", "Round twenty-nine. Which country is not in Oceania?"),
        ("Kik", "[excited] Argentina!"),
        ("Grip", "[smug] Correct. And now... the final round. Impossible."),
    ]),
    ("WHICH ONE IS CHAD?", ["ro", "ro", "td", "ro"], "td", [
        ("Grip", "[smug] Round thirty. Three of these are Romania. One is Chad. Which one?"),
        ("Kik", "[surprised] They're the same flag!"),
        ("Grip", "[smug] Look at the blue."),
        ("Kik", "[shouting] Number three! The blue is a tiny bit darker!"),
        ("Grip", "[surprised] Impossible... Correct!"),
    ]),
]

OUTRO = [
    ("Kik", "[excited] Twenty-nine out of thirty! How many did you get?"),
    ("Grip", "[smug] Tell us your score in the comments. And follow for the next quiz!"),
]


def all_lines():
    out = list(INTRO)
    for r in ROUNDS:
        out += r[3]
    return out + OUTRO


if __name__ == "__main__":
    import re
    L = all_lines()
    c = sum(len(t) for _, t in L)
    print("turns", len(L), "chars", c, "credits", -(-c // 100), "est. s", round(c / 15 + 5.5 * len(ROUNDS) + 1.2 * len(ROUNDS)))
