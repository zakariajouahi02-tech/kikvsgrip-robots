# VEXO Ballia Flags : monde 3D (page Facebook, ex-Sarang)

Countryballs en 3D + VEXO 3D dessin animé dans le ciel de Ballia. Identité propre à la page : ciel turquoise, violet et turquoise, pas de rouge dans le décor ni l'habillage. Rien des reels Red Kop ni de Kik vs Grip.

- `scene.js` : `ball(code)` (drapeau `flag-icons` 1x1 jamais modifié), `vexo()` (coque blanche, dos violet nuit, visage cyan, disque qui flotte), décor (`ciel`, `nuages`, `blocs`, `ile`), 3 scènes de style : `course` (Flag Race), `vrai` (Find the Real Flag), `dernier` (Last Flag Standing).
- `index.html` : cadre 1080x1920 + textes (Archivo Black de `../redkop/fonts`). Utilise `../vexo3d/node_modules` (faire `npm install` dans `projects/vexo3d`).
- `rendu.py` : `python3 rendu.py` (les 3 images dans `out/`), `python3 rendu.py course:1.2` (scène:temps).
- Faux drapeaux du jeu Real Flag : table `FAUX` (bandes simples seulement).

Règles : aucun pays de `pays_exclus` (`robot/config.json`), aucun écusson, drapeaux à texte sacré jamais modifiés.

État (25 déc. 2026) : 3 images de style dans `apercu/ballia/`. Pas encore de moteur de reel ni de voix. Rien de publié.
