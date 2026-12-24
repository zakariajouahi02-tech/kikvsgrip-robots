# VEXO Flag Quiz : monde 3D (Shorts YouTube)

Chaîne YouTube `@VEXOFlagQuiz`. Countryballs en 3D style jouet + VEXO (robot animateur) dans la scène. Style et animateur propres à cette chaîne (rien de Kik vs Grip ni des reels Red Kop).

- Rendu 3D en code : three.js dans Chrome sans écran (rendu logiciel, pas de carte graphique). Le même code servira au jeu jouable.
- `scene.js` : `ball(code)` (countryball, drapeau `flag-icons` 1x1 jamais modifié), `vexo()`, décors, 3 scènes (`route`, `arene`, `cache`), tout piloté par le temps `t`.
- `index.html` : cadre 1080x1920 + textes à l'écran (Archivo Black de `../redkop/fonts`).
- `jeu.py` : le Short complet (`python3 jeu.py stills 0 6.5 9.4` pour une planche, `python3 jeu.py` pour la vidéo + la couverture).
- `rendu.py` : images fixes de style. `npm install` puis `python3 rendu.py` (sorties dans `out/`), ou `python3 rendu.py route:1.2 arene`.

Règles : aucun pays de `pays_exclus` (`robot/config.json`), drapeaux à texte sacré jamais modifiés, aucun écusson, sons CC0 de `core/audio`.

État (24 déc. 2026) : épisode 1 rendu (`python3 jeu.py`, jeu « If your flag has... you fall », 48 s, voix Adam dans `voix/ep01`, sons `core/audio`). Rendu : environ 1,8 image/s, images reprises si le rendu est coupé (`out/images`). Pas encore publié.
