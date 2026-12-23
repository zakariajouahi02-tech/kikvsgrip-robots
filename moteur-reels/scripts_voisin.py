# Red Kop, style JOUR. Idee source : Trumind « le pouvoir qui dure » (149K vues) : feter maintenant ou batir pour apres.
# (segments, titre, scene). + rapide, - choc, / pause
VOISIN = [
    (["He laughed at his neighbor all summer.", "/", "-But who laughed last?"],
     "HE LAUGHED|ALL SUMMER", "hook"),
    (["Meet Jay.", "+For him, summer means one thing: his lawn chair.", "/", "And this is Sam.", "+For Sam, summer means work."],
     "JAY RELAXES.|SAM WORKS.", "meet"),
    (["+Every morning, Jay shouts over the fence:", "-Bro, it's summer! Enjoy your life!"],
     "ENJOY|YOUR LIFE!", "mock"),
    (["Sam just smiles,", "+and keeps digging.", "/", "+Beans. Corn. Potatoes.", "Jar after jar, on the shelves in his basement."],
     "HE JUST|KEEPS DIGGING", "work"),
    (["+Jay buys a new speaker.", "+New shoes.", "+A party every Friday.", "/", "-His friends call Sam boring."],
     "SAM IS|BORING?", "party"),
    (["But Sam knew something", "/", "-that Jay never thought about."],
     "SAM KNEW|SOMETHING", "knew"),
    (["-Then the cold came early.", "+Jay's summer job closed for the winter.", "/", "+The party friends stopped calling."],
     "THEN WINTER|CAME", "winter"),
    (["+One night, Jay opens his fridge.", "/", "-Empty."],
     "EMPTY|FRIDGE", "fridge"),
    (["+Someone knocks on Sam's door.", "/", "It's Jay.", "-Cold. Hungry. Not laughing anymore."],
     "WHO'S|KNOCKING?", "knock"),
    (["Sam looks at the full shelves behind him.", "/", "-Would you open the door?"],
     "WOULD YOU|OPEN THE DOOR?", "end"),
]

FR = [
    "Il a ri de son voisin tout l'été.", "Mais qui a ri le dernier ?",
    "Voici Jay.", "Pour lui, l'été, c'est une chose : sa chaise longue.", "Et voici Sam.", "Pour Sam, l'été, c'est le travail.",
    "Chaque matin, Jay crie par-dessus la clôture :", "« Bro, c'est l'été ! Profite de la vie ! »",
    "Sam sourit,", "et continue de creuser.", "Des fèves. Du maïs. Des patates.",
    "Pot après pot, sur les tablettes de son sous-sol.",
    "Jay s'achète une nouvelle enceinte.", "Des souliers neufs.", "Un party chaque vendredi.",
    "Ses amis trouvent Sam ennuyant.",
    "Mais Sam savait quelque chose", "à quoi Jay avait jamais pensé.",
    "Puis le froid est arrivé tôt.", "La job d'été de Jay a fermé pour l'hiver.", "Les amis du party ont arrêté d'appeler.",
    "Un soir, Jay ouvre son frigo.", "Vide.",
    "Quelqu'un cogne à la porte de Sam.", "C'est Jay.", "Gelé. Affamé. Il rit plus du tout.",
    "Sam regarde les tablettes pleines derrière lui.", "Toi, tu lui ouvrirais la porte ?",
]
