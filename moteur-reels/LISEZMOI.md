# Moteur des reels (Red Kop Daily et شفرة العقل)
Sauvegarde du moteur de dessin en code. Mode d'emploi : `contenu/projet/02_TECHNIQUE_ET_OUTILS.md`.
Dépendances : `pip install cairocffi opencv-python-headless numpy pillow soundfile --break-system-packages`, ffmpeg.
Si une police manque, copier `fonts/*` dans `~/.fonts/` puis `fc-cache -f`.

Chemins codés en dur : le code cherche les polices dans `/home/claude/proto/ar/fonts/`, `/home/claude/proto/niche/fonts/` et `/usr/share/fonts/truetype/google-fonts/`. Dans une nouvelle session, recréer ces dossiers :
```
mkdir -p /home/claude/proto/ar/fonts /home/claude/proto/niche
cp -r moteur-reels/* /home/claude/proto/niche/
cp moteur-reels/fonts/*.ttf /home/claude/proto/ar/fonts/
```
