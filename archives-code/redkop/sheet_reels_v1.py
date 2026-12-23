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
INPUT = PatternFill("solid", fgColor="FFF59D")
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="top", wrap_text=True)
thin = Side(style="thin", color="C9CCD6")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()

# ------------------------------------------------------------------ Recette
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
    rc[f"B{r}"].fill = INPUT
    rc[f"B{r}"].alignment = CENTER
    rc[f"C{r}"].font = BODY
    rc[f"C{r}"].alignment = WRAP

rc["A5"] = "Médiane des vues par page repérée"
rc["A5"].font = BOLD
MED_START = 30
rows = [
    ("LE FORMAT", None),
    ("Deux formats : HISTOIRE (style Code Humain, 20 à 40 s, avec voix) et CONTRASTE (style Mindset Therapy, 10 à 16 s, sans voix, musique, deux étiquettes à l'écran).", None),
    ("1. Une situation qui a l'air d'une victoire, avec un coût caché qu'on devine tout de suite.", None),
    ("2. Perso + situation dès la 1re image, un mot en gros à l'écran dès la 1re seconde. Ça doit se comprendre sans le son.", None),
    ("3. HISTOIRE : 20 à 40 s (leurs hits de 1 M+ durent 19 et 25 s). CONTRASTE : 10 à 16 s (les 4 plus gros de Mindset Therapy, de 4 à 30 M, durent 10 à 16 s).", None),
    ("4. Ça parle de TOI : une expérience que tout le monde a vécue (confort, solitude, argent, se comprendre).", None),
    ("5. Toujours le style néon. Voix anglaise dynamique. On change d'histoire, jamais de look.", None),
    ("6. Description HISTOIRE : 1 phrase ou 1 question + 1 emoji + 4 ou 5 hashtags. CONTRASTE : une phrase choc + emoji, 2 ou 3 phrases d'explication, la leçon en une ligne, puis 5 hashtags.", None),
    ("6b. Jamais d'extraits de films ni de vraies personnes (Mindset Therapy en fait, nous non).", None),
    ("7. Jamais une traduction : on garde la leçon psy, on change le perso, la situation, le script et le twist.", None),
    ("8. Quand un reel est un hit, les 5 suivants gardent la même recette avec un nouveau twist.", None),
    ("", None),
    ("QUAND ON SPOT UNE VIDÉO", None),
    ("1. L'ajouter dans l'onglet Repérage (lien, vues, durée, description).", None),
    ("2. Lire le script (transcription) et noter la leçon psy.", None),
    ("3. Inventer notre perso, notre situation et notre twist.", None),
    ("4. Ajouter une ligne dans l'onglet Reels avec le statut « Idée », puis la faire avancer.", None),
    ("", None),
    ("LÉGENDE", None),
    ("Cellules jaunes = à remplir à la main (statut, date, vues, taux 3 s). Les colonnes « x la normale » et « Hit ? » se calculent toutes seules.", None),
]
r = 6
for (t, _) in rows:
    rc.cell(row=r, column=1, value=t)
    rc.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
    rc.cell(row=r, column=1).font = BOLD if t.isupper() else BODY
    rc.cell(row=r, column=1).alignment = WRAP
    if len(t) > 105:
        rc.row_dimensions[r].height = 28
    r += 1

# ------------------------------------------------------------------ Reels
rl = wb.create_sheet("Reels")
cols = [("#", 5), ("Statut", 12), ("Source", 22), ("Concept psy", 26), ("Notre reel (titre EN)", 30),
        ("Perso + situation (la « victoire »)", 38), ("Coût caché / twist", 36), ("Hook 0-2 s", 34),
        ("Durée visée (s)", 10), ("Date de publication", 13), ("Vues (dernier relevé)", 12),
        ("Taux 3 s", 10), ("x la normale", 10), ("Hit ?", 8), ("Notes", 40)]
for i, (h, w) in enumerate(cols, 1):
    c = rl.cell(row=1, column=i, value=h)
    c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, CENTER, BOX
    rl.column_dimensions[c.column_letter].width = w
rl.freeze_panes = "C2"

reels = [
    ("Publié", "Code Humain : Le piège… (rat)", "Confort qui piège",
     "The Rat in the Rice Jar",
     "Un rat tombe dans un bocal plein de riz : plus besoin de chercher à manger.",
     "Le riz baisse, les parois montent. Quand il est vide, il peut plus sortir.",
     "Le rat sur le bocal plein + « THE RAT IN THE RICE JAR » en gros.", 77,
     date(2026, 12, 14), 204, 0.309,
     "Version néon. 100 % des vues viennent de non-abonnés. Relevé à environ 5 h de vie. Temps moyen 15 s : début à raccourcir."),
    ("Idée", "Code Humain : La solitude… entouré de monde", "Solitude ≠ être seul",
     "500 Friends, Nobody to Call",
     "Son téléphone affiche 500 amis, des photos de partys partout.",
     "À 2 h du matin, il fait défiler ses contacts : personne à appeler.",
     "Compteur néon « 500 FRIENDS » qui brille au-dessus du bonhomme.", 20,
     None, None, None, ""),
    ("Idée", "Code Humain : Se comprendre, c'est déjà s'aimer", "Conscience de soi",
     "He Could Read Everyone But Himself",
     "Il devine l'humeur de tout le monde, c'est le pro des émotions.",
     "Quelqu'un lui demande « And how are YOU? » : écran blanc dans sa tête.",
     "Bonhomme entouré de bulles d'émotions des autres, la sienne est vide.", 25,
     None, None, None, ""),
    ("Idée", "Code Humain : Jusqu'où ira la cupidité ?", "Cupidité / jamais assez",
     "The Crow Who Wanted Every Shiny Thing",
     "Un corbeau ramasse tout ce qui brille, son nid devient un trésor.",
     "Le nid devient trop lourd et la branche casse.",
     "Le corbeau avec une bague qui brille dans le bec + « MORE ».", 30,
     None, None, None, ""),
    ("Idée", "Code Humain : Ton environnement… tes performances", "L'environnement façonne",
     "Same Seed, Two Pots",
     "Deux graines identiques : une au soleil, une dans le coin sombre.",
     "Celle qu'on traitait de « paresseuse » avait juste jamais eu de lumière.",
     "Deux pots côte à côte, une plante géante, une minuscule.", 25,
     None, None, None, ""),
    ("Idée", "Code Humain : Celui qui a plus rien à perdre", "Pousser quelqu'un à bout",
     "The Quiet Cat in the Corner",
     "Tout le monde pousse le chat tranquille, il recule toujours.",
     "Quand il a plus de coin pour reculer, il arrête de reculer.",
     "Chat dos au mur, ombres géantes autour de lui.", 30,
     None, None, None, "Garder ça sans violence : il se redresse, c'est tout."),
    ("Idée", "Idée Red Kop", "Impuissance apprise / confort",
     "The Bird That Loved Its Cage",
     "La porte de la cage est grande ouverte. Liberté!",
     "L'oiseau reste : dehors, ça lui fait plus peur que la cage.",
     "Cage néon avec la porte ouverte + « FREE? ».", 25,
     None, None, None, "Même famille que le rat : bon candidat pour suivre le hit."),
    ("Idée", "Idée Red Kop", "Inflation du train de vie",
     "The Fish That Won a Bigger Bowl",
     "Le poisson gagne un plus gros bocal. Promotion!",
     "Plus gros bocal, mais toujours un bocal : ton salaire monte, tes dépenses aussi.",
     "Poisson dans un bocal géant + « UPGRADE! ».", 25,
     None, None, None, ""),
    ("Idée", "Idée Red Kop", "Récompenses variables / dopamine",
     "The Slot Machine in Your Pocket",
     "Chaque swipe donne une petite récompense : like, vidéo drôle, notif.",
     "Il lève les yeux : il est 3 h du matin, la soirée a disparu.",
     "Téléphone qui fait « 777 » comme une machine à sous.", 25,
     None, None, None, ""),
    ("Idée", "Idée Red Kop", "Plaire à tout le monde",
     "The Man Who Never Said No",
     "Tout le monde l'adore, il dit oui à tout.",
     "Son agenda est plein pour tout le monde, sauf pour lui.",
     "Bonhomme qui dit « YES » à une file de monde sans fin.", 30,
     None, None, None, ""),
    ("Idée", "Idée Red Kop", "Le but atteint, et après ?",
     "The Dog That Caught the Car",
     "Il a passé sa vie à courir après les autos. Il en attrape enfin une!",
     "Il sait pas quoi faire avec : le but, c'était juste de courir.",
     "Chien qui mord le pare-choc d'une auto néon.", 25,
     None, None, None, ""),
    ("Programmé", "Idée Red Kop (format contraste)", "Motivation", "Reel 7 s : motivation",
     "Deux bonhommes côte à côte, style encre.", "Contraste sans voix, musique lo-fi maison.",
     "Les deux étiquettes opposées en gros.", 7, date(2026, 12, 15), None, None, "Programmé le 15 déc. à 14 h."),
    ("Programmé", "Idée Red Kop (format contraste)", "Argent", "Reel 7 s : argent (spend now vs save now)",
     "Deux bocaux : un qui se vide, un qui se remplit.", "Spend now, broke later. Save now, free later.",
     "SPEND NOW / SAVE NOW en gros.", 7, date(2026, 12, 15), None, None, "Programmé le 15 déc. à 11 h."),
    ("Programmé", "Idée Red Kop (format contraste)", "Confort", "Reel 7 s : comfort vs growth",
     "Un sur le divan, un qui grimpe la montagne.", "Comfort keeps you the same. Growth makes you stronger.",
     "COMFORT / GROWTH en gros.", 7, date(2026, 12, 15), None, None, "Programmé le 15 déc. à 18 h."),
    ("Idée", "Mindset Therapy : Hard things hurt briefly… (30 M)", "Douleur maintenant ou plus tard",
     "Two Doors (contraste)", "Deux portes néon : EASY NOW et HARD NOW.",
     "EASY NOW mène à un long tunnel qui rétrécit, HARD NOW à un court couloir qui finit dans la lumière.",
     "Les deux portes côte à côte, étiquettes en gros.", 12, None, None, None, ""),
    ("Idée", "Mindset Therapy : Some weights are only heavy… (16 M)", "Porter seul",
     "Rowing Alone (contraste)", "Un bonhomme seul dans une chaloupe avec une rame.",
     "Il tourne en rond. À côté, deux bonhommes, deux rames : la chaloupe avance.",
     "ALONE / TOGETHER au-dessus des deux chaloupes.", 12, None, None, None, ""),
    ("Idée", "Mindset Therapy : Every new chapter starts with a gap… (9,5 M)", "Peur du changement",
     "The Bridge Appears (contraste)", "Un bonhomme sur une petite île, une plus grande en face.",
     "Le pont apparaît seulement une planche à la fois, quand il avance.",
     "COMFORT / NEW LIFE sur les deux îles.", 15, None, None, None, ""),
    ("Idée", "Mindset Therapy : Love that burns fast… (4,3 M)", "Constance en amour",
     "Fireworks vs Campfire (contraste)", "Un couple sous des feux d'artifice, un autre autour d'un petit feu.",
     "Les feux d'artifice s'éteignent vite. Au lever du soleil, le petit feu chauffe encore.",
     "FIREWORKS / CAMPFIRE en gros.", 14, None, None, None, ""),
    ("Idée", "Mindset Therapy : If the best part of your week… (1,2 M)", "Vivre pour la fin de semaine",
     "5 Grey Days, 2 Bright Ones (contraste)", "Une barre de semaine : 5 jours gris, 2 jours néon.",
     "Les 2 jours néon passent en un clin d'œil, les 5 gris s'éternisent.",
     "MON à FRI en gris, SAT SUN qui brillent.", 12, None, None, None, ""),
    ("Idée", "Mindset Therapy : The way you handle a child's smallest confidence… (1,1 M)", "Confiance parent-enfant",
     "The Small Secret", "Un petit bonhomme raconte une niaiserie à son parent, qui rit de lui.",
     "Des années plus tard, sa grande nouvelle, il l'annonce à quelqu'un d'autre.",
     "Petit bonhomme qui chuchote, grand bonhomme sur son cell.", 20, None, None, None, "Format histoire, avec voix."),
]
st = DataValidation(type="list", formula1='"Idée,Script,Rendu,Programmé,Publié"', allow_blank=True)
rl.add_data_validation(st)
for i, row in enumerate(reels, 2):
    rl.cell(row=i, column=1, value=i - 1)
    for j, v in enumerate(row, 2):
        if j == 13:
            j = 15  # notes
        rl.cell(row=i, column=j, value=v)
    rl.cell(row=i, column=13, value=f'=IF(K{i}="","",K{i}/Recette!$B$3)')
    rl.cell(row=i, column=14, value=f'=IF(M{i}="","",IF(M{i}>=Recette!$B$4,"HIT",""))')
    for j in range(1, 16):
        c = rl.cell(row=i, column=j)
        c.font, c.border = BODY, BOX
        c.alignment = CENTER if j in (1, 2, 9, 10, 11, 12, 13, 14) else WRAP
    for j in (2, 10, 11, 12):
        rl.cell(row=i, column=j).fill = INPUT
    rl.cell(row=i, column=10).number_format = "yyyy-mm-dd"
    rl.cell(row=i, column=11).number_format = "#,##0"
    rl.cell(row=i, column=12).number_format = "0.0%"
    rl.cell(row=i, column=13).number_format = "0.0\"x\""
    rl.cell(row=i, column=14).font = Font(name=F, size=10, bold=True, color="C2185B")
    st.add(rl.cell(row=i, column=2))
# lignes vides prêtes à remplir
for i in range(len(reels) + 2, len(reels) + 22):
    rl.cell(row=i, column=13, value=f'=IF(K{i}="","",K{i}/Recette!$B$3)')
    rl.cell(row=i, column=14, value=f'=IF(M{i}="","",IF(M{i}>=Recette!$B$4,"HIT",""))')
    for j in range(1, 16):
        c = rl.cell(row=i, column=j)
        c.font, c.border = BODY, BOX
        c.alignment = CENTER if j in (1, 2, 9, 10, 11, 12, 13, 14) else WRAP
    for j in (2, 10, 11, 12):
        rl.cell(row=i, column=j).fill = INPUT
    rl.cell(row=i, column=10).number_format = "yyyy-mm-dd"
    rl.cell(row=i, column=11).number_format = "#,##0"
    rl.cell(row=i, column=12).number_format = "0.0%"
    rl.cell(row=i, column=13).number_format = "0.0\"x\""
    rl.cell(row=i, column=14).font = Font(name=F, size=10, bold=True, color="C2185B")
    st.add(rl.cell(row=i, column=2))
rl["K2"].comment = Comment("Source : Meta, aperçu du reel, 14 déc. 2026 vers 18 h.", "Claude")
rl["L2"].comment = Comment("Source : Meta, taux de visionnement 3 s, 14 déc. 2026.", "Claude")

# ------------------------------------------------------------------ Repérage
rp = wb.create_sheet("Repérage")
hcols = [("Page", 14), ("Description du reel", 40), ("Lien", 44), ("Durée (s)", 9), ("Vues", 12),
         ("J'aime", 10), ("Commentaires", 12), ("Partages", 10), ("x la médiane de la page", 12),
         ("Hit ?", 8), ("Relevé le", 12), ("Statut chez nous", 22)]
for i, (h, w) in enumerate(hcols, 1):
    c = rp.cell(row=1, column=i, value=h)
    c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, CENTER, BOX
    rp.column_dimensions[c.column_letter].width = w
rp.freeze_panes = "C2"
spot = [
    ("Le piège dans lequel nous tombons tous sans nous en rendre compte", "1152204401048482", 74, 3900000, 103000, 889, 10000, "Transformé : Reels #1"),
    ("La solitude peut exister même entouré de monde", "1500110666520809", 19, 1700000, 41500, 679, 5700, "Transformé : Reels #2"),
    ("Se comprendre, c'est déjà s'aimer", "1505177541557558", 25, 1000000, 24900, 1100, 2000, "Transformé : Reels #3"),
    ("Jusqu'où ira la cupidité ?", "1519720399974061", 71, 544000, 19200, 466, 5900, "Transformé : Reels #4"),
    ("Et si ton environnement contrôlait tes performances ?", "1692259622408201", 68, 325000, 6700, 46, 883, "Transformé : Reels #5"),
    ("Ne sous-estime jamais celui qui n'a plus rien à perdre", "2033833607593226", 96, 200000, 4300, 55, 925, "Transformé : Reels #6"),
    ("Tu crois être vraiment propre ?", "1485836843666130", 27, 7900, 276, 4, 23, "À surveiller (publié le 14 déc.)"),
    ("Protège ta lumière intérieure", "1684807723276184", 70, 3700, 172, 1, 19, "À surveiller (récent)"),
    ("La confiance peut parfois nous coûter très cher", "1827893021759077", 65, 5200, 176, None, None, "À surveiller (récent)"),
]
spot = [("Code Humain",) + x for x in spot]
spot += [("Mindset Therapy",) + x for x in [
    ("Hard things hurt briefly, but avoiding them hurts for a lot longer (Path of Discipline)", "3049068035444439", 10, 30000000, None, None, None, "Transformé : Two Doors"),
    ("Some weights are only heavy because you carry them solo (Alone / Together)", "1716019923414307", 15, 16000000, None, None, None, "Transformé : Rowing Alone"),
    ("Every new chapter starts with a gap that feels too wide to cross (Old Life / New Life)", "2635482630289070", 16, 9500000, None, None, None, "Transformé : The Bridge Appears"),
    ("Love that burns fast often has nothing left to burn (All at Once / A Little Every Day)", "1109497385454017", 14, 4300000, None, None, None, "Transformé : Fireworks vs Campfire"),
    ("Somewhere between homework and a full calendar, most of us stopped making time to be amazed", "2123411988291192", 68, 1400000, 10900, 75, 1200, "À regarder"),
    ("The first push never looks like progress (Doer / Planner)", "1556866129625831", 25, 1300000, 4000, 29, 211, "À regarder"),
    ("If the best part of your week is over in a blink, the week might need rethinking", "1816395906083579", 12, 1200000, 14700, 34, 429, "Transformé : 5 Grey Days"),
    ("The way you handle a child's smallest confidence decides who they call with their biggest news", "1131485669791031", 35, 1100000, 15200, 105, 692, "Transformé : The Small Secret"),
    ("Twilight : making of de la scène de baseball", "1547801307106770", 29, 1600000, 14100, 148, None, "Pas pour nous (extrait de film)"),
    ("Warren Buffett et Charlie Munger", "1167548932448067", 24, 1000000, 14100, 88, 639, "Pas pour nous (vraies personnes)"),
]]
n = len(spot)
for i, (page, desc, rid, dur, vues, lk, cm, sh, stat) in enumerate(spot, 2):
    vals = [page, desc, f"https://www.facebook.com/reel/{rid}", dur, vues, lk, cm, sh,
            f"=E{i}/INDEX(Recette!$B${MED_START}:$B${MED_START + 1},MATCH(A{i},Recette!$A${MED_START}:$A${MED_START + 1},0))",
            f'=IF(I{i}>=Recette!$B$4,"HIT","")', date(2026, 12, 14), stat]
    for j, v in enumerate(vals, 1):
        c = rp.cell(row=i, column=j, value=v)
        c.font, c.border = BODY, BOX
        c.alignment = WRAP if j in (2, 3, 12) else CENTER
    rp.cell(row=i, column=3).hyperlink = f"https://www.facebook.com/reel/{rid}"
    rp.cell(row=i, column=3).font = Font(name=F, size=10, color="1155CC", underline="single")
    for j in (5, 6, 7, 8):
        rp.cell(row=i, column=j).number_format = "#,##0"
    rp.cell(row=i, column=9).number_format = "0.0\"x\""
    rp.cell(row=i, column=10).font = Font(name=F, size=10, bold=True, color="C2185B")
    rp.cell(row=i, column=11).number_format = "yyyy-mm-dd"
r = n + 3
rp.cell(row=r, column=1, value="Note : vues, j'aime et partages arrondis tels qu'affichés par Facebook (ex. 3,9 M), relevés le 14 déc. 2026. Durées lues sur la vidéo. Les 3 derniers reels de Code Humain sont trop récents pour juger. Mindset Therapy : seulement les reels pertinents, choisis parmi ses 50 derniers. Cases vides = chiffre pas relevé.")
rp.merge_cells(start_row=r, start_column=1, end_row=r, end_column=12)
rp.cell(row=r, column=1).font = Font(name=F, size=9, italic=True)
rp.cell(row=r, column=1).alignment = WRAP
rp.row_dimensions[r].height = 30

rc.cell(row=MED_START - 1, column=1, value="Page").font = BOLD
rc.cell(row=MED_START - 1, column=2, value="Médiane des vues").font = BOLD
rc.cell(row=MED_START, column=1, value="Code Humain").font = BODY
rc.cell(row=MED_START, column=2, value=f"=MEDIAN(Repérage!E2:E10)").font = BODY
rc.cell(row=MED_START, column=3, value="Calculée sur ses 9 reels (onglet Repérage).").font = BODY
rc.cell(row=MED_START + 1, column=1, value="Mindset Therapy").font = BODY
rc.cell(row=MED_START + 1, column=2, value=125500).font = BLUE
rc.cell(row=MED_START + 1, column=3, value="Médiane de ses 50 derniers reels, relevés sur Facebook le 14 déc. 2026 (chiffres arrondis).").font = BODY
for rr in (MED_START, MED_START + 1):
    rc.cell(row=rr, column=2).number_format = "#,##0"
    rc.cell(row=rr, column=3).alignment = WRAP
rc["A5"].value = None

wb.active = 1
wb.save(OUT)
print("ok")
