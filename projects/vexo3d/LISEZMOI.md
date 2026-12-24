# VEXO Flag Quiz : monde 3D (Shorts YouTube)

Chaîne YouTube `@VEXOFlagQuiz`. Countryballs en 3D style jouet + VEXO (robot animateur) dans la scène. Style et animateur propres à cette chaîne (rien de Kik vs Grip ni des reels Red Kop).

- Rendu 3D en code : three.js dans Chrome sans écran (rendu logiciel, pas de carte graphique). Le même code servira au jeu jouable.
- `scene.js` : `ball(code)` (countryball, drapeau `flag-icons` 1x1 jamais modifié), `vexo()`, décors, 3 scènes (`route`, `arene`, `cache`), tout piloté par le temps `t`.
- `index.html` : cadre 1080x1920 + textes à l'écran (Archivo Black de `../redkop/fonts`).
- `rendu.py` : images fixes. `npm install` puis `python3 rendu.py` (sorties dans `out/`), ou `python3 rendu.py route:1.2 arene`.

Règles : aucun pays de `pays_exclus` (`robot/config.json`), drapeaux à texte sacré jamais modifiés, aucun écusson, sons CC0 de `core/audio`.

État (23 déc. 2026) : 3 images de style envoyées à Zak pour validation. Rien d'animé ni de publié.
