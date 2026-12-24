# VEXO Flag Quiz : monde 3D (Shorts YouTube)

Chaîne YouTube `@VEXOFlagQuiz`. Countryballs en 3D style jouet + VEXO (robot animateur) dans la scène. Style et animateur propres à cette chaîne (rien de Kik vs Grip ni des reels Red Kop).

- Rendu 3D en code : three.js dans Chrome sans écran (rendu logiciel, pas de carte graphique). Le même code servira au jeu jouable.
- `scene.js` : `ball(code)` (countryball, drapeau `flag-icons` 1x1 jamais modifié), `vexo()`, décors, 3 scènes (`route`, `arene`, `cache`), tout piloté par le temps `t`.
- `index.html` : cadre 1080x1920 + textes à l'écran (Archivo Black de `../redkop/fonts`).
- `episodes/<ep>.json` : un épisode (pays, manches, gagnant, durées des voix). `voix/<ep>/NN.mp3` : voix Adam (vidIQ, 14 crédits par épisode).
- `jeu.py` : `python3 jeu.py ep02 stills 0 6.5 9.4` (planche), `python3 jeu.py ep02` (vidéo + couverture, un navigateur par cœur), `part k n` et `assemble` pour le rendu en morceaux.
- Rendu rapide sans ordi : workflow `vexo3d-rendu.yml` (12 machines en parallèle, environ 5 minutes, gratuit sur le dépôt public). Lancer : `gh api -X POST repos/zakariajouahi02-tech/kikvsgrip-robots/actions/workflows/vexo3d-rendu.yml/dispatches -f ref=main -f "inputs[ep]=ep02"`. Résultat dans `apercu/vexo3d/` (vidéo + couverture), rien n'est publié.
- `rendu.py` : images fixes de style.

Règles : aucun pays de `pays_exclus` (`robot/config.json`), drapeaux à texte sacré jamais modifiés, aucun écusson, sons CC0 de `core/audio`.

État (24 déc. 2026) : ep01 (Maroc, Nigeria, etc.) rendu et remis à Zak qui le publie lui-même ; ep02 (gros pays connus, la France gagne) rendu par le workflow. Rien de programmé par Claude.
