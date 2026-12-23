# Banque de sons commune (Content Factory)

Pour toutes les marques (Red Kop, Kik vs Grip, Countryballs). Objectif : l'énergie d'un jeu télévisé (référence : Ballandia, @PlayBallandia) sans aucun risque de réclamation de droits d'auteur.

## Sources autorisées (et rien d'autre)
1. `cc0/kenney/` : 428 sons Kenney (Interface Sounds, UI Audio, Impact Sounds, Digital Audio, Music Jingles). Licence CC0 1.0 (domaine public) : usage commercial permis, attribution non requise. Licence vérifiée dans chaque pack (`LICENSE.txt`) et sur kenney.nl/support le 22 déc. 2026. Copies GitHub et commits dans `cc0/kenney/PROVENANCE.json`.
2. Synthèse maison dans `sons.py` (whoosh, riser, roulement, battement, tic bois, musique de fond 128 BPM) : code écrit par Claude pour Zak, aucune licence tierce.
3. À venir, seulement avec le oui de Zak : musiques originales générées (vidIQ, 25 crédits par piste, libres de droits).

Interdit : extraire un son d'une vidéo d'une autre chaîne, utiliser un morceau commercial, un son « trouvé » sans licence écrite.

## Ballandia (@PlayBallandia), ce qu'on sait (22 déc. 2026)
- Leur page de crédits (playballandia.com/credits.html) dit que leurs sons sont faits par code dans le navigateur : il n'y a pas de fichiers ni de licence à récupérer. On reproduit l'énergie et le rythme avec nos propres sons.
- Analyse détaillée de leurs vidéos (musique, tempo, moments des effets) : à faire avec vidIQ (écoute de Shorts), sur accord de Zak pour les crédits.

## Utilisation (synchronisation automatique)
Le moteur de rendu déclare un événement à chaque action visible ; le profil de la marque choisit les sons.

```python
from core.audio import sons
m = sons.Mixeur(duree, "redkop")      # profils/redkop.json
m.musique()                            # baisse toute seule sous les effets (ducking)
m.evenement(1.0, "tic")
m.evenement(3.0, "bonne_reponse")
m.ecrire("piste.wav")
```

Événements du profil Red Kop : apparition, transition, tic, tic_final, suspense, roulement, bonne_reponse, mauvaise_reponse, faux_trouve, elimination, niveau_suivant, cta, victoire, pas_course. Les variantes tournent d'un événement à l'autre.

- `python3 sons.py catalogue` : remesure tous les sons (durée, niveau, attaque, contour montant ou descendant) dans `catalogue.json`.
- Planche d'écoute Red Kop : `python3 projects/redkop/demo_sons.py`.
