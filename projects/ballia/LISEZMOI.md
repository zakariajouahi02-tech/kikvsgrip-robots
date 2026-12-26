# VEXO Ballia Flags : monde 3D (page Facebook, ex-Sarang)

Countryballs en 3D + VEXO 3D dessin animé dans le ciel de Ballia. Identité propre à la page : ciel turquoise, violet et turquoise, pas de rouge dans le décor ni l'habillage. Rien des reels Red Kop ni de Kik vs Grip.

- `scene.js` : `ball(code)` (drapeau `flag-icons` 1x1 jamais modifié), `vexo()` (coque blanche, dos violet nuit, visage cyan, disque qui flotte), décor (`ciel`, `nuages`, `blocs`, `ile`), 3 scènes de style : `course` (Flag Race), `vrai` (Find the Real Flag), `dernier` (Last Flag Standing).
- `index.html` : cadre 1080x1920 + textes (Archivo Black de `../redkop/fonts`). Utilise `../vexo3d/node_modules` (faire `npm install` dans `projects/vexo3d`).
- `rendu.py` : `python3 rendu.py` (les 3 images dans `out/`), `python3 rendu.py course:1.2` (scène:temps).
- Faux drapeaux du jeu Real Flag : table `FAUX` (bandes simples seulement).

Règles : aucun pays de `pays_exclus` (`robot/config.json`), aucun écusson, drapeaux à texte sacré jamais modifiés.

- `jeu.py` + `episodes/<ep>.json` : reels complets. `python3 jeu.py race01 stills 0 6.5 8.3 c` (planche, `c` = couverture), `python3 jeu.py race01` (vidéo + couverture, environ 12 minutes sur 2 cœurs). Voix : `voix/<ep>/NN.mp3` (Adam, vidIQ, une tâche `scriptLines` = 14 crédits). Son : profil `core/audio/profils/ballia.json`.
- Jeu 1, Flag Race « LAST PLACE FALLS » : la piste se casse derrière le peloton, le dernier est catapulté toutes les 5 s, finale à deux avec photo-finish. Tout se règle dans le JSON (`ordres` = classement à chaque instant, `elims`, `gagnant`, `finale`, `voix`).

- Jeu 2, Find the Real Flag (`"jeu": "vrai"`) : 3 balles sur 3 socles, une seule a le vrai drapeau, 5 s puis les deux faux tombent dans le plateau. Faux drapeaux dans la table `FAUX` de `scene.js` (bandes `h` ou `v`, mêmes teintes que le vrai fichier). Le vrai drapeau d'un autre pays peut servir de piège (ex. `ci` contre `ie`).

- Jeu 3, Flag Cube (`"jeu": "cube"`) : un cube 3 x 3 mélangé se résout tout seul en drapeau en 8 coups (compteur MOVES LEFT), 3 balles réponses avec leur nom. `bandes` = sens (`h` ou `v`) + les 3 couleurs du vrai fichier. Le jeu tourne dès la première image (accroche urgente, pas d'intro fixe).
- RÈGLE VEXO (Zak, 25 déc.) : la DERNIÈRE manche n'a jamais de réponse (`"bon": -1`), VEXO demande à voix haute de répondre en commentaire.
- Le jeu 1 (Flag Race) est abandonné (Zak, 25 déc.) : ne plus en produire.

- STRUCTURE VEXO (Zak, 25 déc., d'après le reel Ballandia « Pop the Balloons ») : accroche qui lance le jeu, première réponse, puis tout de suite une relance DITE À VOIX HAUTE (« Like and follow for more ... ») vers le premier quart de la vidéo, un « wait for this one » au milieu, dernier drapeau sans réponse (« tell me in the comments »), et la fin s'enchaîne sur le début. Dans un épisode : `messages` (texte à l'écran + son) et une ligne de voix juste après la première réponse. Mettre la relance dans la tâche de voix du reel (0 crédit de plus).

État (25 déc. 2026) : `race01` publié le 25 déc. 7 h, `real01` publié le 25 déc. 19 h, `cube01` (41,2 s) rendu. Copies pour Facebook dans `recettes/a-publier/ballia-*`.
