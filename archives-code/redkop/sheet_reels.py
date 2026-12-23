from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment

OUT = "/home/claude/redkop/Red Kop - Idées de reels.xlsx"
F = "Arial"
HEAD_FILL = PatternFill("solid", fgColor="111A44")
HEAD_FONT = Font(name=F, bold=True, color="FFFFFF", size=10)
BODY = Font(name=F, size=10)
BOLD = Font(name=F, size=10, bold=True)
BLUE = Font(name=F, size=10, color="0000FF")
WHITE = PatternFill("solid", fgColor="FFFFFF")
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="top", wrap_text=True)
thin = Side(style="thin", color="C9CCD6")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

# une couleur par source
COUL = {
    "Mindset Therapy": "FFE7A8",   # doré pâle
    "Code Humain": "E4D7FB",       # lavande
    "DEMIC": "CDEFD8",             # vert pâle
    "Stride": "CFE3F7",            # bleu pâle
    "Salman": "FFD3B0",            # orange pâle
    "Trumind": "D3F1F4",           # turquoise pâle
    "5am Secrets": "E6F5C9",       # lime pâle
    "Idée Red Kop": "FBD3E9",      # rose néon pâle
    "Déjà fait": "D9DCE3",         # gris
}


def fill(k):
    return PatternFill("solid", fgColor=COUL[k])


wb = Workbook()

# ================================================================== Recette
rc = wb.active
rc.title = "Recette"
rc.column_dimensions["A"].width = 34
rc.column_dimensions["B"].width = 16
rc.column_dimensions["C"].width = 70
rc["A1"] = "Red Kop Daily : la recette des reels"
rc["A1"].font = Font(name=F, size=14, bold=True)
rc["A3"], rc["B3"], rc["C3"] = "Normale de la page (vues par reel)", 23, \
    "Source : Meta, aperçu du reel « The trap most people fall into », 14 déc. 2026. À mettre à jour au besoin."
rc["A4"], rc["B4"], rc["C4"] = "Seuil d'un hit (x la normale)", 3, \
    "Source : vidéo YouTube mq-lTGn-ykM (analyse de 3 098 Shorts). Un reel à 3 fois la normale ou plus = hit."
for r in (3, 4):
    rc.row_dimensions[r].height = 28
    rc[f"A{r}"].font = BOLD
    rc[f"B{r}"].font = BLUE
    rc[f"B{r}"].alignment = CENTER
    rc[f"B{r}"].border = BOX
    rc[f"C{r}"].font = BODY
    rc[f"C{r}"].alignment = WRAP

lines = [
    "NOTRE FORMAT (un seul)",
    "Histoire animée en néon, voix anglaise dynamique, 20 à 40 s. Code Humain et Mindset Therapy nous donnent des IDÉES, jamais leur format.",
    "1. Une situation qui a l'air d'une victoire, avec un coût caché qu'on devine tout de suite.",
    "2. Perso + situation dès la 1re image, un mot en gros à l'écran dès la 1re seconde. Ça doit se comprendre sans le son.",
    "3. 20 à 40 s (les hits de 1 M+ de Code Humain durent 19 et 25 s).",
    "4. Ça parle de TOI : une expérience que tout le monde a vécue (confort, solitude, argent, amour, changement).",
    "5. Toujours le style néon. On change d'histoire, jamais de look.",
    "6. Description : 1 phrase ou 1 question + 1 emoji + 4 ou 5 hashtags.",
    "7. Jamais une traduction : on garde la leçon psy, on change le perso, la situation, le script et le twist.",
    "8. Jamais d'extraits de films ni de vraies personnes.",
    "9. Quand un reel est un hit, les 5 suivants gardent la même recette avec un nouveau twist.",
    "10. On garde seulement les vidéos sources à 100 000 vues et plus. En dessous, on les met pas dans le fichier.",
    "",
    "L'ORDRE DE PRODUCTION",
    "Onglet Reels : les idées sont classées par vues chez la source, la plus vue en premier. On produit dans cet ordre, sauf quand Zak choisit la prochaine (ex. vie de couple en premier).",
    "",
    "QUAND ON SPOT UNE VIDÉO",
    "1. On regarde SEULEMENT la vidéo, pas toute la page. On l'ajoute dans l'onglet Repérage : page, lien, durée, j'aime, commentaires, partages, description.",
    "2. Lire le script (transcription) et noter la leçon psy.",
    "3. Inventer notre perso, notre situation et notre twist.",
    "4. L'ajouter dans l'onglet Reels à sa place selon les vues de la source, avec le statut « Idée ».",
    "",
    "LÉGENDE",
    "Chaque source a sa couleur (voir ci-dessous). Les cases blanches à texte bleu se remplissent à la main (statut, date, vues, taux 3 s). « x la normale » et « Hit ? » se calculent tout seuls.",
]
r = 6
for t in lines:
    rc.cell(row=r, column=1, value=t)
    rc.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
    rc.cell(row=r, column=1).font = BOLD if t.isupper() else BODY
    rc.cell(row=r, column=1).alignment = WRAP
    if len(t) > 105:
        rc.row_dimensions[r].height = 28
    r += 1
r += 1
rc.cell(row=r, column=1, value="Couleur").font = BOLD
rc.cell(row=r, column=2, value="Source").font = BOLD
r += 1
for k in COUL:
    rc.cell(row=r, column=1).fill = fill(k)
    rc.cell(row=r, column=1).border = BOX
    rc.cell(row=r, column=2, value=k if k != "Déjà fait" else "Déjà publié ou programmé").font = BODY
    r += 1
r += 1
MED_START = r + 1
rc.cell(row=r, column=1, value="Page").font = BOLD
rc.cell(row=r, column=2, value="Médiane des vues").font = BOLD
rc.cell(row=MED_START, column=1, value="Code Humain").font = BODY
rc.cell(row=MED_START, column=2, value=325000).font = BLUE
rc.cell(row=MED_START, column=3, value="Médiane de ses 9 reels, relevés sur Facebook le 14 déc. 2026.").font = BODY
rc.cell(row=MED_START + 1, column=1, value="Mindset Therapy").font = BODY
rc.cell(row=MED_START + 1, column=2, value=125500).font = BLUE
rc.cell(row=MED_START + 1, column=3, value="Médiane de ses 50 derniers reels, relevés sur Facebook le 14 déc. 2026 (chiffres arrondis).").font = BODY
rc.cell(row=MED_START + 2, column=1, value="Salman").font = BODY
rc.cell(row=MED_START + 2, column=2, value=100000).font = BLUE
rc.cell(row=MED_START + 2, column=3, value="Médiane de 34 de ses reels récents, relevés sur Facebook le 14 déc. 2026 (chiffres arrondis).").font = BODY
for rr in (MED_START, MED_START + 1, MED_START + 2):
    rc.cell(row=rr, column=1).fill = fill(rc.cell(row=rr, column=1).value)
    rc.cell(row=rr, column=2).number_format = "#,##0"
    rc.cell(row=rr, column=3).alignment = WRAP

# ================================================================== Reels
MT, CH, RK, DF = "Mindset Therapy", "Code Humain", "Idée Red Kop", "Déjà fait"
# (couleur, statut, source, vues source, concept, titre, perso, twist, hook, durée)
ideas = [
    (MT, "Idée", "Mindset Therapy : Hard things hurt briefly…", 30000000, "Douleur maintenant ou plus tard",
     "Two Doors",
     "Devant lui, deux portes néon : EASY NOW, grande et dorée, et HARD NOW, petite et lourde. Il prend la facile, tout glisse.",
     "Le couloir rétrécit, le plafond descend, la facture arrive. Derrière la porte difficile, il y avait un grand champ ouvert.",
     "Les deux portes côte à côte + « WHICH ONE? ».", 25),
    (MT, "Idée", "Mindset Therapy : Some weights are only heavy… solo", 16000000, "Porter tout seul",
     "The Man Who Rowed Alone",
     "Il refuse toute aide : « I got this. » Il rame seul dans sa chaloupe, une rame à la main.",
     "Il tourne en rond jusqu'à l'épuisement. Quelqu'un lui tend une 2e rame : la chaloupe avance enfin.",
     "La chaloupe qui tourne en rond, vue d'en haut.", 25),
    (MT, "Idée", "Mindset Therapy : Every new chapter starts with a gap…", 9500000, "Peur du changement",
     "The Bridge That Only Appears When You Step",
     "Il vit sur une petite île sûre et regarde une grande île en face, sans pont.",
     "Il attend des années. Le jour où il met le pied dans le vide, une planche apparaît, puis une autre.",
     "Le bonhomme au bord du vide, la grande île qui brille en face.", 25),
    (MT, "Idée", "Mindset Therapy : Love that burns fast…", 4300000, "Constance en amour",
     "Fireworks vs Campfire",
     "Deux couples tombent en amour le même soir. Le premier : feux d'artifice, grands gestes. Le deuxième : un petit feu.",
     "Les feux d'artifice s'éteignent vite. Au lever du soleil, le petit feu chauffe encore, parce qu'ils ont ajouté du bois chaque jour.",
     "Feux d'artifice néon d'un côté, petit feu de l'autre.", 30),
    (CH, "Idée", "Code Humain : La solitude… entouré de monde", 1700000, "Solitude ≠ être seul",
     "500 Friends, Nobody to Call",
     "Son téléphone affiche 500 amis, des photos de partys partout.",
     "À 2 h du matin, il fait défiler ses contacts : personne à appeler.",
     "Compteur néon « 500 FRIENDS » qui brille au-dessus du bonhomme.", 20),
    (MT, "Idée", "Mindset Therapy : …we stopped making time to be amazed", 1400000, "Perdre l'émerveillement",
     "The Man Who Forgot to Look Up",
     "Il marche vite, liste de tâches à la main. Au-dessus de lui, une pluie d'étoiles filantes.",
     "Un enfant s'arrête, bouche bée. Lui passe à côté sans lever les yeux, comme tous les soirs.",
     "Ciel plein d'étoiles filantes, bonhomme les yeux sur sa liste.", 25),
    (MT, "Idée", "Mindset Therapy : The first push never looks like progress", 1300000, "L'effort invisible au début",
     "The Snowball",
     "Il pousse une petite boule de neige en haut d'une côte. Jour 1, jour 10 : rien ne bouge, tout le monde rit.",
     "Le jour où elle part, elle devient géante et personne ne peut plus l'arrêter.",
     "Minuscule boule de neige + « DAY 1 ».", 25),
    (MT, "Idée", "Mindset Therapy : If the best part of your week…", 1200000, "Vivre pour la fin de semaine",
     "The Man Who Lived for Saturdays",
     "Sa semaine : 5 jours gris à attendre, 2 jours néon qu'il adore.",
     "Les 2 jours néon passent en un clin d'œil. Il calcule : il passe 70 % de sa vie à attendre.",
     "Barre de semaine : MON à FRI en gris, SAT SUN qui brillent.", 25),
    (MT, "Idée", "Mindset Therapy : …a child's smallest confidence", 1100000, "Confiance parent-enfant",
     "The Small Secret",
     "Un petit bonhomme raconte une niaiserie à son parent, qui rit de lui sans lever les yeux.",
     "Des années plus tard, sa grande nouvelle, il l'annonce à quelqu'un d'autre.",
     "Petit bonhomme qui chuchote, grand bonhomme sur son cell.", 25),
    (CH, "Idée", "Code Humain : Se comprendre, c'est déjà s'aimer", 1000000, "Conscience de soi",
     "He Could Read Everyone But Himself",
     "Il devine l'humeur de tout le monde, c'est le pro des émotions.",
     "Quelqu'un lui demande « And how are YOU? » : écran blanc dans sa tête.",
     "Bonhomme entouré de bulles d'émotions des autres, la sienne est vide.", 25),
    (CH, "Idée", "Code Humain : Jusqu'où ira la cupidité ?", 544000, "Cupidité / jamais assez",
     "The Crow Who Wanted Every Shiny Thing",
     "Un corbeau ramasse tout ce qui brille, son nid devient un trésor.",
     "Le nid devient trop lourd et la branche casse.",
     "Le corbeau avec une bague qui brille dans le bec + « MORE ».", 30),
    (CH, "Idée", "Code Humain : Ton environnement… tes performances", 325000, "L'environnement façonne",
     "Same Seed, Two Pots",
     "Deux graines identiques : une au soleil, une dans le coin sombre.",
     "Celle qu'on traitait de « paresseuse » avait juste jamais eu de lumière.",
     "Deux pots côte à côte, une plante géante, une minuscule.", 25),
    (CH, "Idée", "Code Humain : Celui qui a plus rien à perdre", 200000, "Pousser quelqu'un à bout",
     "The Quiet Cat in the Corner",
     "Tout le monde pousse le chat tranquille, il recule toujours.",
     "Quand il a plus de coin pour reculer, il arrête de reculer.",
     "Chat dos au mur, ombres géantes autour de lui.", 30),
]
own = [
    (RK, "Idée", "Idée Red Kop", None, "Impuissance apprise / confort", "The Bird That Loved Its Cage",
     "La porte de la cage est grande ouverte. Liberté!",
     "L'oiseau reste : dehors, ça lui fait plus peur que la cage.",
     "Cage néon avec la porte ouverte + « FREE? ».", 25),
    (RK, "Idée", "Idée Red Kop", None, "Inflation du train de vie", "The Fish That Won a Bigger Bowl",
     "Le poisson gagne un plus gros bocal. Promotion!",
     "Plus gros bocal, mais toujours un bocal : ton salaire monte, tes dépenses aussi.",
     "Poisson dans un bocal géant + « UPGRADE! ».", 25),
    (RK, "Idée", "Idée Red Kop", None, "Récompenses variables / dopamine", "The Slot Machine in Your Pocket",
     "Chaque swipe donne une petite récompense : like, vidéo drôle, notif.",
     "Il lève les yeux : il est 3 h du matin, la soirée a disparu.",
     "Téléphone qui fait « 777 » comme une machine à sous.", 25),
    (RK, "Idée", "Idée Red Kop", None, "Plaire à tout le monde", "The Man Who Never Said No",
     "Tout le monde l'adore, il dit oui à tout.",
     "Son agenda est plein pour tout le monde, sauf pour lui.",
     "Bonhomme qui dit « YES » à une file de monde sans fin.", 30),
    (RK, "Idée", "Idée Red Kop", None, "Le but atteint, et après ?", "The Dog That Caught the Car",
     "Il a passé sa vie à courir après les autos. Il en attrape enfin une!",
     "Il sait pas quoi faire avec : le but, c'était juste de courir.",
     "Chien qui mord le pare-choc d'une auto néon.", 25),
]
# règle de Zak : nos idées sans source prouvée (moins de 100 000 vues) sortent de la liste
own = []
# (couleur, statut, source, vues source, concept, titre, perso, twist, hook, durée, date, vues, taux, notes)
done = [
    (DF, "Programmé", "Idée Red Kop", None, "Argent", "Reel 7 s : argent (spend now vs save now)",
     "Deux bocaux : un qui se vide, un qui se remplit.", "Spend now, broke later. Save now, free later.",
     "SPEND NOW / SAVE NOW en gros.", 7, date(2026, 12, 15), None, None, "Programmé le 15 déc. à 11 h."),
    (DF, "Programmé", "Idée Red Kop", None, "Motivation", "Reel 7 s : motivation",
     "Deux bonhommes côte à côte, style encre.", "Deux idées opposées, sans voix, musique lo-fi maison.",
     "Les deux étiquettes opposées en gros.", 7, date(2026, 12, 15), None, None, "Programmé le 15 déc. à 14 h."),
    (DF, "Programmé", "Idée Red Kop", None, "Confort", "Reel 7 s : comfort vs growth",
     "Un sur le divan, un qui grimpe la montagne.", "Comfort keeps you the same. Growth makes you stronger.",
     "COMFORT / GROWTH en gros.", 7, date(2026, 12, 15), None, None, "Programmé le 15 déc. à 18 h."),
    (DF, "Publié", "Code Humain : Le piège… (rat)", 3900000, "Confort qui piège", "The Rat in the Rice Jar",
     "Un rat tombe dans un bocal plein de riz : plus besoin de chercher à manger.",
     "Le riz baisse, les parois montent. Quand il est vide, il peut plus sortir.",
     "Le rat sur le bocal plein + « THE RAT IN THE RICE JAR » en gros.", 77, date(2026, 12, 14), 204, 0.309,
     "Version néon. 100 % des vues viennent de non-abonnés. Relevé à environ 5 h de vie. Temps moyen 15 s : début à raccourcir."),
]
ideas.sort(key=lambda x: -x[3])
# choix de Zak : on reste dans les relations (couple, famille) en premier
salman = [
    ("Salman", "Idée", "Salman : l'autruche, gentille avec les autres (7,9 M)", 7900000, "Le meilleur pour les étrangers, les restes pour la famille",
     "The Battery He Gave Away",
     "Au travail et avec ses chums, il est à 100 % : patient, drôle, toujours là. Sa batterie néon descend à chaque service rendu.",
     "Il arrive chez lui à 2 % : sa blonde et son enfant ont droit à la version fatiguée, impatiente. Question : qui reçoit ton meilleur à toi?",
     "Batterie néon 100 % au-dessus de sa tête + « 100% FOR STRANGERS ».", 30),
    ("Salman", "Idée", "Salman : le renard qui conseille le lapin (1,7 M)", 1700000, "Les conseils de ceux qui l'ont jamais fait",
     "Too Many Maps",
     "Un voyageur demande son chemin à tout le monde. Chacun lui donne une carte différente, toutes avec beaucoup d'assurance.",
     "Il tourne en rond. Aucun d'eux était jamais allé où il s'en allait. Question : le conseil de qui tu suis vraiment?",
     "Bonhomme entouré de 6 cartes qui pointent dans 6 directions.", 25),
    ("Salman", "Idée", "Salman : l'âne qui flattait l'arbre (744K)", 744000, "Les compliments intéressés",
     "The Man With the Full Fridge",
     "Ses « amis » viennent chaque soir et lui disent qu'il est le meilleur. Son frigo est toujours plein.",
     "Le jour où le frigo est vide, plus personne vient. Question : qui viendrait encore si ton frigo était vide?",
     "Frigo néon grand ouvert, une file d'amis souriants devant.", 25),
    ("Salman", "Idée", "Salman : le chameau dans la tente (558K)", 558000, "Les limites qu'on cède petit à petit",
     "One Inch at a Time",
     "Son chat demande juste un coin du lit. Puis la moitié. Puis l'oreiller.",
     "Un matin, il se réveille par terre dans sa propre chambre. Question : qu'est-ce que t'as laissé aller « juste un peu »?",
     "Lit néon, un chat minuscule dans le coin + « JUST A LITTLE ».", 25),
]
couple_mt = [x for x in ideas if x[5] == "Fireworks vs Campfire"]
battery = [x for x in salman if x[5] == "The Battery He Gave Away"]
rest = [x for x in ideas + salman if x[5] not in ("Fireworks vs Campfire", "The Battery He Gave Away")]
rest.sort(key=lambda x: -x[3])
stride = [("Stride", "Idée", "Stride : Same bricks (25,8K j'aime)", None, "Même problème, autre réaction",
           "Same Rain",
           "Deux bonhommes reçoivent la même pluie néon.",
           "Un reste sous son parapluie à se plaindre. L'autre ramasse l'eau et fait pousser un jardin.",
           "Deux bonhommes sous le même nuage + « SAME RAIN ».", 20),
          ("5am Secrets", "Idée", "5am Secrets : Be patient (19,1K j'aime, 1,1K partages)", None, "La patience : sauter trop tôt",
           "The Bridge That Turns",
           "Format 7-9 s sans voix. Un bonhomme au bord d'une falaise, de l'autre côté « SUCCESS ». Une planche tourne au milieu comme une aiguille d'horloge.",
           "Il saute trop tôt et tombe (« TOO EARLY »). Il revient, attend que la planche soit droite, et traverse. Texte : « BE PATIENT. » Question dans la description : t'attends quoi en ce moment?",
           "La falaise, la planche qui tourne et « SUCCESS » de l'autre bord + « BE PATIENT. ».", 9)]
trumind = [("Trumind", "Idée", "Trumind : le pouvoir qui dure (149K en 13 h)", 149000, "Bâtir pour après au lieu de fêter maintenant",
            "The King Who Partied for a Year",
            "Deux rois reçoivent chacun une couronne et un an. Le premier fait la fête tous les soirs. Le deuxième plante des arbres et bâtit des murs.",
            "Un an plus tard, la fête est finie et le château du premier s'écroule. Le deuxième roi est encore là. Question : t'es en train de fêter ou de bâtir?",
            "Deux couronnes néon : une sur une table de party, une sur un mur en construction + « PARTY OR BUILD? ».", 30)]
couple = []
done = [
    (DF, "Publié", "DEMIC : Half a Bridge (19,2K j'aime)", None, "Effort à sens unique dans le couple", "The Plant Called Us",
     "Un couple achète une plante et l'appelle « Us ». Elle arrête de l'arroser, lui continue seul en silence.",
     "Un matin il lâche, la plante meurt. Fin : « Who really killed the plant? Her or him? » avec HER? HIM? BOTH?",
     "v2 : ouvre sur la plante morte + « WHO KILLED THIS PLANT? » dès la 1re image (hook pour le % des 3 s).", 43, date(2026, 12, 15), None, None, "v2 publiée le 15 déc. à 8 h 33 (la v1 de 20 h supprimée). Épingler le commentaire."),
    (DF, "Programmé", "Idée Red Kop (photo)", None, "Ensemble mais pas vraiment", "Photo : Together, but not really",
     "Le couple sur le divan, chacun dans son cell.", "La plante « US » fane entre eux.",
     "TOGETHER, BUT NOT REALLY. en gros.", None, date(2026, 12, 15), None, None, "Photo déplacée au 15 déc. à 20 h (au lieu de 9 h)."),
    (DF, "Programmé", "Idée Red Kop (photo)", None, "Fatigue du corps vs de la tête", "Photo : 2 kinds of tired",
     "En haut il dort (BODY TIRED), en bas il fixe le plafond (MIND TIRED).", "Sleep fixes it / Sleep doesn't.",
     "BODY TIRED / MIND TIRED.", None, date(2026, 12, 15), None, None, "Photo programmée le 15 déc. à 16 h."),
] + done
rest = sorted(rest + trumind, key=lambda x: -x[3])
reels = [x + (None, None, None, "") for x in couple_mt + battery + rest + stride + own] + done
# la boucle : 2 reels par jour, les 4 idées de Salman glissées une par jour
PLAN = [
    ("Fireworks vs Campfire", date(2026, 12, 16), "Reel 1 du mercredi. Série couple, finir sur une vraie question."),
    ("The Battery He Gave Away", date(2026, 12, 16), "Reel 2 du mercredi. Famille et couple, vient de la vidéo la plus vue de Salman (7,9 M)."),
    ("Two Doors", date(2026, 12, 17), "Reel 1 du jeudi."),
    ("Too Many Maps", date(2026, 12, 17), "Reel 2 du jeudi (Salman)."),
    ("The Man Who Rowed Alone", date(2026, 12, 18), "Reel 1 du vendredi."),
    ("The Man With the Full Fridge", date(2026, 12, 18), "Reel 2 du vendredi (Salman)."),
    ("The Bridge That Only Appears When You Step", date(2026, 12, 19), "Reel 1 du samedi."),
    ("One Inch at a Time", date(2026, 12, 19), "Reel 2 du samedi (Salman)."),
    ("500 Friends, Nobody to Call", date(2026, 12, 20), "Reel 1 du dimanche."),
    ("The Man Who Forgot to Look Up", date(2026, 12, 20), "Reel 2 du dimanche."),
]
todo = [r for r in reels if r[0] != DF]
fait = [r for r in reels if r[0] == DF]
planned = []
for titre, jour, note in PLAN:
    r = next(x for x in todo if x[5] == titre)
    todo.remove(r)
    planned.append((r[0], "Planifié") + r[2:10] + (jour, None, None, note))
reels = planned + todo + fait

rl = wb.create_sheet("Reels")
cols = [("Ordre", 6), ("Statut", 11), ("Source", 26), ("Vues de la source", 12), ("Concept psy", 22),
        ("Notre reel (titre EN)", 28), ("Perso + situation (la « victoire »)", 40), ("Coût caché / twist", 40),
        ("Hook 0-2 s", 30), ("Durée visée (s)", 9), ("Date de publication", 12), ("Vues (dernier relevé)", 11),
        ("Taux 3 s", 9), ("x la normale", 9), ("Hit ?", 7), ("Notes", 38)]
for i, (h, w) in enumerate(cols, 1):
    c = rl.cell(row=1, column=i, value=h)
    c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, CENTER, BOX
    rl.column_dimensions[c.column_letter].width = w
rl.freeze_panes = "D2"
rl["D1"].comment = Comment("Vues du reel source chez Code Humain ou Mindset Therapy, relevées le 14 déc. 2026 (voir l'onglet Repérage).", "Claude")

st = DataValidation(type="list", formula1='"Idée,Planifié,Script,Rendu,Programmé,Publié"', allow_blank=True)
rl.add_data_validation(st)
INPUT_COLS = (2, 11, 12, 13)


def style_row(i, coul):
    for j in range(1, 17):
        c = rl.cell(row=i, column=j)
        c.border = BOX
        c.alignment = CENTER if j in (1, 2, 4, 10, 11, 12, 13, 14, 15) else WRAP
        if j in INPUT_COLS:
            c.fill, c.font = WHITE, BLUE
        else:
            c.font = BODY
            if coul:
                c.fill = fill(coul)
    rl.cell(row=i, column=4).number_format = "#,##0"
    rl.cell(row=i, column=11).number_format = "yyyy-mm-dd"
    rl.cell(row=i, column=12).number_format = "#,##0"
    rl.cell(row=i, column=13).number_format = "0.0%"
    rl.cell(row=i, column=14).number_format = "0.0\"x\""
    rl.cell(row=i, column=14).value = f'=IF(L{i}="","",L{i}/Recette!$B$3)'
    rl.cell(row=i, column=15).value = f'=IF(N{i}="","",IF(N{i}>=Recette!$B$4,"HIT",""))'
    rl.cell(row=i, column=15).font = Font(name=F, size=10, bold=True, color="C2185B")
    st.add(rl.cell(row=i, column=2))


n_todo = len(ideas) + len(salman) + len(stride) + len(own)
for i, row in enumerate(reels, 2):
    coul = row[0]
    rl.cell(row=i, column=1, value=(i - 1) if i - 1 <= n_todo else None)
    vals = row[1:]
    for j, v in enumerate(vals[:12], 2):
        rl.cell(row=i, column=j, value=v)
    rl.cell(row=i, column=16, value=vals[12])
    style_row(i, coul)
first_empty = len(reels) + 2
for i in range(first_empty, first_empty + 20):
    style_row(i, None)
rat_row = len(reels) + 1
rl[f"L{rat_row}"].comment = Comment("Source : Meta, aperçu du reel, 14 déc. 2026 vers 18 h.", "Claude")
rl[f"M{rat_row}"].comment = Comment("Source : Meta, taux de visionnement 3 s, 14 déc. 2026.", "Claude")

# ================================================================== Repérage
rp = wb.create_sheet("Repérage")
hcols = [("Page", 15), ("Description du reel", 44), ("Lien", 44), ("Durée (s)", 9), ("Vues", 12),
         ("J'aime", 10), ("Commentaires", 12), ("Partages", 10), ("x la médiane de la page", 12),
         ("Hit ?", 7), ("Relevé le", 12), ("Statut chez nous", 30)]
for i, (h, w) in enumerate(hcols, 1):
    c = rp.cell(row=1, column=i, value=h)
    c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, CENTER, BOX
    rp.column_dimensions[c.column_letter].width = w
rp.freeze_panes = "C2"
spot = [
    (CH, "Le piège dans lequel nous tombons tous sans nous en rendre compte", "1152204401048482", 74, 3900000, 103000, 889, 10000, "Fait : The Rat in the Rice Jar"),
    (CH, "La solitude peut exister même entouré de monde", "1500110666520809", 19, 1700000, 41500, 679, 5700, "Idée : 500 Friends, Nobody to Call"),
    (CH, "Se comprendre, c'est déjà s'aimer", "1505177541557558", 25, 1000000, 24900, 1100, 2000, "Idée : He Could Read Everyone But Himself"),
    (CH, "Jusqu'où ira la cupidité ?", "1519720399974061", 71, 544000, 19200, 466, 5900, "Idée : The Crow Who Wanted Every Shiny Thing"),
    (CH, "Et si ton environnement contrôlait tes performances ?", "1692259622408201", 68, 325000, 6700, 46, 883, "Idée : Same Seed, Two Pots"),
    (CH, "Ne sous-estime jamais celui qui n'a plus rien à perdre", "2033833607593226", 96, 200000, 4300, 55, 925, "Idée : The Quiet Cat in the Corner"),
    (CH, "Tu crois être vraiment propre ?", "1485836843666130", 27, 7900, 276, 4, 23, "À surveiller (publié le 14 déc.)"),
    (CH, "Protège ta lumière intérieure", "1684807723276184", 70, 3700, 172, 1, 19, "À surveiller (récent)"),
    (CH, "La confiance peut parfois nous coûter très cher", "1827893021759077", 65, 5200, 176, None, None, "À surveiller (récent)"),
    (MT, "Hard things hurt briefly, but avoiding them hurts for a lot longer", "3049068035444439", 10, 30000000, None, None, None, "Idée : Two Doors"),
    (MT, "Some weights are only heavy because you carry them solo", "1716019923414307", 15, 16000000, None, None, None, "Idée : The Man Who Rowed Alone"),
    (MT, "Every new chapter starts with a gap that feels too wide to cross", "2635482630289070", 16, 9500000, None, None, None, "Idée : The Bridge That Only Appears When You Step"),
    (MT, "Love that burns fast often has nothing left to burn", "1109497385454017", 14, 4300000, None, None, None, "Idée : Fireworks vs Campfire"),
    (MT, "Somewhere between homework and a full calendar, most of us stopped making time to be amazed", "2123411988291192", 68, 1400000, 10900, 75, 1200, "Idée : The Man Who Forgot to Look Up"),
    (MT, "The first push never looks like progress", "1556866129625831", 25, 1300000, 4000, 29, 211, "Idée : The Snowball"),
    (MT, "If the best part of your week is over in a blink, the week might need rethinking", "1816395906083579", 12, 1200000, 14700, 34, 429, "Idée : The Man Who Lived for Saturdays"),
    (MT, "The way you handle a child's smallest confidence decides who they call with their biggest news", "1131485669791031", 35, 1100000, 15200, 105, 692, "Idée : The Small Secret"),
    (MT, "Twilight : making of de la scène de baseball", "1547801307106770", 29, 1600000, 14100, 148, None, "Pas pour nous (extrait de film)"),
    (MT, "Warren Buffett et Charlie Munger", "1167548932448067", 24, 1000000, 14100, 88, 639, "Pas pour nous (vraies personnes)"),
]
spot += [
    ("DEMIC", "Half a Bridge : elle bâtit sa moitié du pont, lui est sur son cell. Quand il se lève enfin, elle a lâché. « A bridge needs two builders. » Sans voix, texte à l'écran.", "2642262959531089", 22, None, 19200, 168, 2300, "Idée : The Plant Called Us (la prochaine)"),
    ("Stride", "Same bricks : la vie leur donne les mêmes briques, un bâtit un mur, l'autre des marches. « Build steps, not walls. » Étiquetée « AI content ».", "1631946114794838", 15, None, 25800, 129, 1400, "Idée : Same Rain"),
]
spot += [
    ("Salman", "L'autruche qui couve les œufs des autres : gentille avec les étrangers, les restes pour sa famille (« plus bête qu'une autruche »)", "1668926054074894", 50, 7900000, 196000, 1300, 19000, "Idée : The Battery He Gave Away"),
    ("Salman", "Le renard conseille le lapin : celui qui suit les conseils de tout le monde perd. Est-ce que ton conseiller est digne de conseil?", "2366235684140632", 40, 1700000, 43100, 265, 3200, "Idée : Too Many Maps"),
    ("Salman", "L'âne flattait l'arbre chaque jour, et disparaît quand les pommes sont finies. Certains compliments, c'est de l'intérêt.", "1477688344431020", 41, 744000, 15100, 127, 795, "Idée : The Man With the Full Fridge"),
    ("Salman", "Le chameau dans la tente : personne te demande tout d'un coup, ça commence petit et chaque recul rend le prochain plus facile.", "2111346909580347", 55, 558000, 16200, 143, 743, "Idée : One Inch at a Time"),
]
spot += [
    ("5am Secrets", "Be patient : une boule lumineuse veut traverser vers « SUCCESS » pendant qu'un pont tourne dans le vide; elle saute trop tôt et tombe, revient, attend le bon moment. 9 s, sans voix, texte à l'écran. Relevé le 15 déc. : 19,1K j'aime, 62 commentaires, 1,1K partages (vues pas affichées).", "1544084074448646", 9, None, 19100, 62, 1100, "Idée : The Bridge That Turns (7-9 s)"),
    ("Trumind", "Le pouvoir qui dure : pas une année de fête, mais ce que tu bâtis pour l'après (ton énergie, ton temps). Salle du trône au trait blanc sur fond noir, couronnes. Relevé le 15 déc. : 149K vues en 13 h, 44,1 % regardent 20 s ou plus, 6,43 % de j'aime, 0,37 % de partages.", None, None, 149000, None, None, None, "Idée : The King Who Partied for a Year"),
]
# règle de Zak : on garde seulement les sources à 100 000 vues et plus
# (DEMIC et Stride : vues pas affichées, mais 19-26K j'aime, donc bien au-dessus)
spot = [x for x in spot if x[4] is None or x[4] >= 100000]
spot.sort(key=lambda x: -(x[4] or 0))
for i, (page, desc, rid, dur, vues, lk, cm, sh, stat) in enumerate(spot, 2):
    vals = [page, desc, f"https://www.facebook.com/reel/{rid}" if rid else "Lien pas noté (vu dans le fil)", dur, vues, lk, cm, sh,
            f'=IFERROR(IF(E{i}="","",E{i}/INDEX(Recette!$B${MED_START}:$B${MED_START + 2},MATCH(A{i},Recette!$A${MED_START}:$A${MED_START + 2},0))),"")',
            f'=IF(I{i}="","",IF(I{i}>=Recette!$B$4,"HIT",""))', date(2026, 12, 15) if page in ("Trumind", "5am Secrets") else date(2026, 12, 14), stat]
    for j, v in enumerate(vals, 1):
        c = rp.cell(row=i, column=j, value=v)
        c.font, c.border, c.fill = BODY, BOX, fill(page)
        c.alignment = WRAP if j in (2, 3, 12) else CENTER
    rp.cell(row=i, column=3).hyperlink = f"https://www.facebook.com/reel/{rid}"
    rp.cell(row=i, column=3).font = Font(name=F, size=10, color="1155CC", underline="single")
    for j in (5, 6, 7, 8):
        rp.cell(row=i, column=j).number_format = "#,##0"
    rp.cell(row=i, column=9).number_format = "0.0\"x\""
    rp.cell(row=i, column=10).font = Font(name=F, size=10, bold=True, color="C2185B")
    rp.cell(row=i, column=11).number_format = "yyyy-mm-dd"
r = len(spot) + 3
rp.cell(row=r, column=1, value="Note : classés par vues. Vues, j'aime et partages arrondis tels qu'affichés par Facebook (ex. 3,9 M), relevés le 14 déc. 2026. Durées lues sur la vidéo. Les 3 derniers reels de Code Humain sont trop récents pour juger. Mindset Therapy : seulement les reels pertinents, choisis parmi ses 50 derniers. DEMIC et Stride : spottés par Zak, on regarde juste la vidéo, donc pas de vues (Facebook les affiche pas sur la vidéo). Cases vides = chiffre pas relevé.")
rp.merge_cells(start_row=r, start_column=1, end_row=r, end_column=12)
rp.cell(row=r, column=1).font = Font(name=F, size=9, italic=True)
rp.cell(row=r, column=1).alignment = WRAP
rp.row_dimensions[r].height = 30

wb.active = 1
wb.save(OUT)
print("ok", MED_START)
