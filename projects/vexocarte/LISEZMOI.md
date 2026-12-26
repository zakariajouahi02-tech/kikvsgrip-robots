# VEXO Flag Quiz : « Guess the Country on the Map »
Carte Natural Earth (domaine public) en vraie perspective + VEXO 3D dans son avion + countryballs. Identite ciel de Ballia.
- `sprites.py us ca mx ...` : images detourees de VEXO, avion, balles, nuages, blocs (modele repris de `../ballia/scene.js`). A lancer d'abord (`npm install` dans `../vexo3d`).
- `carte.py stills 0 6.7 ...` : planche. `carte.py video` : rendu complet (41 s = environ 5 min sur 2 coeurs). `carte.py son` : horaire des voix.
- Manches dans `MANCHES`, voix dans `VOIX`. Derniere manche : `tr=None` (jamais de reponse).
- Frontieres contestees : aucun trait dessine pour les pays de `SANS_TRAIT` (Natural Earth met la Crimee en Russie).
Etat (26 dec. 2026) : prototype envoye a Zak, 14 credits vidIQ. Liste des 20 pays approuvee : US AU BR IT CA JP / MX FR GB EG ZA / DE NO VN PE KE / ZM PY RO BF (dernier sans reponse).

## BANNED OR ALLOWED? Roblox (`roblox.py`)
- Meme carte, meme VEXO. `roblox.py stills t...`, `roblox.py video` (52 s = environ 4 min). Voix : `voix/roblox/`. Manches dans `MANCHES` (`st` = verdict, `None` = jamais de reponse).
- Prototype du 26 dec. 2026 : USA, Egypte, Vietnam, puis Indonesie sans reponse. Attend l'avis de Zak.
