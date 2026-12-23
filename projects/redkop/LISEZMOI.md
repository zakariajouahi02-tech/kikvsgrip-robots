# Red Kop Daily : Flag Challenge (moteur des Reels)

Dossier `projects/redkop/` (architecture Content Factory : core/ + projects/). Page Facebook Red Kop Daily (Zernio `@Liverpool.RedKopdaily`). Depuis le 22 déc. 2026 : drapeaux, quiz géographiques et challenges. Phase de validation de 10 jours, 3 Reels par jour, 30 vidéos.

- `rk.py` : identité et rendu (1080x1920, 30 i/s, sans voix). Fond charbon, rouge Red Kop `#FF3347`, or pour le score, vert pour la bonne réponse. Aucun personnage de Kik vs Grip.
- `formats.py` : les formats. Faits : `guess_flag` (Guess the Flag), `odd_flag` (Find the Odd Flag). À faire : Similar Flags, Guess the Country, Flag Elimination, Last Flag Standing, Flag Challenge in 3 Seconds.
- `data/pays.json` : 100 pays (Afrique, Ligue arabe, Maghreb, Moyen-Orient, pays connus pour les comparaisons), sans les pays exclus pour raison politique.
- Drapeaux : paquet npm `flag-icons` (MIT), rendus en code, jamais générés par IA. `npm i flag-icons` dans `/tmp/flagpkg` ou variable `RK_FLAGS`.
- Polices OFL dans `fonts/` (Archivo Black, Inter).
- Drapeaux avec un texte religieux (Arabie saoudite, etc.) : jamais modifiés ni retournés (`TEXTE_SACRE`).

Essai : `python3 proto.py gf` ou `python3 proto.py of` (vidéo dans `out/`), ou `python3 proto.py gf 0 4` pour des images fixes.
