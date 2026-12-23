# Kik vs Grip : moteur d'épisodes 2D

Ce dossier fabrique un épisode complet (dessin, animation, sons, musique) en MP4 vertical 1080x1920, sans IA payante et sans filigrane.

## Installer (une seule fois, sur ton Mac)

```
pip3 install pillow numpy
```

FFmpeg est déjà installé (brew install ffmpeg).

## Fabriquer un épisode

```
cd ~/Documents/Content-Creation/kikgrip
python3 kikgrip.py episode_monde.json -o episode_monde.mp4
```

Ça prend environ 1 minute. Pour vérifier quelques images sans tout rendre :

```
python3 kikgrip.py episode_monde.json --preview 0:60,7:170
```

## Écrire un nouvel épisode

Un épisode, c'est un petit fichier JSON : un titre sur 2 lignes et une liste de niveaux (un pays + un gag).

```json
{
  "title": ["CAN KIK SCORE IN", "EVERY COUNTRY?"],
  "levels": [
    {"theme": "brazil", "gag": "goal_corner"},
    {"theme": "france", "gag": "save_baguette"}
  ]
}
```

Le score se calcule tout seul (gag "goal_..." = point pour Kik, gag "save_..." = point pour Grip).

Pays disponibles : 120 pays + moon. Les 7 premiers (brazil, france, egypt, japan, canada, england, morocco) sont dans `kikgrip.py`, les 113 autres dans `pays.py` (décor), `pays_decors.py` (briques de dessin) et `pays_drapeaux.py` (drapeaux). Pour la liste : `python3 -c "import kikgrip; print(sorted(kikgrip.THEMES))"`

Gags disponibles :

| Gag | Ce qui se passe | Résultat |
|---|---|---|
| goal_corner | Grip plonge du mauvais côté | But |
| save_baguette | Grip sort une baguette et renvoie le ballon | Arrêt |
| goal_wind | Tempête de sable, Grip ferme les yeux et se fait pousser | But |
| save_clones | Grip se dédouble en 3 Grip ninjas | Arrêt |
| goal_slip | Grip glisse sur la glace et tourne sur lui-même | But |
| save_umbrella | Grip ouvre un parapluie devant le ballon | Arrêt |
| goal_panenka | Grip plonge trop tôt, Kik fait une louche | But |
| goal_curve | Kik fait une frappe brossée, Grip plonge du mauvais côté | But |
| goal_nutmeg | Grip saute, le ballon roule entre ses jambes | But |
| save_leap | Grip saute très haut et repousse le ballon | Arrêt |
| cliffhanger_float | Sur la Lune, tout flotte, image figée "TO BE CONTINUED" | Suspense (fin d'épisode) |

Les chapeaux viennent avec le pays (béret en France, bandeau au Japon, tuque au Canada, fez au Maroc, sombrero au Mexique, casque viking en Norvège et en Islande, chapeau conique au Vietnam, casques sur la Lune).

Le robot fait tourner les pays : il prend ceux qu'il n'a pas montrés depuis le plus longtemps et évite ceux des 3 derniers épisodes. Les gags spéciaux suivent la météo du pays (pluie = parapluie, neige = glissade, sable = tempête).

## Automatiser avec n8n

1. Un nœud qui écrit le JSON de l'épisode du jour (liste de pays et gags, ou une IA qui les choisit).
2. Un nœud "Execute Command" : `python3 /chemin/kikgrip.py /chemin/episode.json -o /chemin/episode.mp4`
3. Un nœud HTTP qui envoie le MP4 à Zernio pour le publier sur TikTok et YouTube Shorts (ou simplement le robot GitHub plus bas).

## Police

Luckiest Guy (Google Fonts, licence Apache 2.0), dans le dossier fonts.

## Le robot : 3 vidéos par jour, tout seul

GitHub fabrique et publie les vidéos 3 fois par jour (7 h 07, 12 h 07 et 18 h 07, heure de Montréal), gratuitement, sur TikTok (@kik.vs.grip) et YouTube Shorts (@kikvsgrip) avec Zernio (2 comptes gratuits).

- `robot/generate_episode.py` choisit un épisode jamais publié (pays, gags, titre, légende, hashtags).
- `kikgrip.py` fabrique la vidéo.
- `robot/publish.py` l'envoie à Zernio, qui la publie. Il publie seulement sur @kik.vs.grip et @kikvsgrip, même si d'autres comptes sont connectés dans Zernio.
- `state/history.json` garde la liste des épisodes déjà publiés.
- `.github/workflows/publier.yml` donne les heures de publication.

Facebook est sauté pour l'instant (à brancher plus tard).

### Mise en marche (une seule fois)

1. Sur github.com, crée un dépôt **privé** nommé `kikvsgrip`.
2. Téléverse tout le contenu de ce dossier, y compris le dossier caché `.github` (sur Mac, Cmd + Maj + point pour voir les dossiers cachés dans le Finder).
3. Dans le dépôt : Settings, puis Secrets and variables, puis Actions, puis New repository secret. Nom : `ZERNIO_API_KEY`, valeur : ta clé Zernio `sk_...`. Garde cette clé seulement dans le secret, jamais dans un fichier du dépôt.
4. Dans `robot/config.json`, remplace `null` par `true` ou `false` à `youtube_made_for_kids` (voir plus bas).
5. Onglet Actions, choisis « Kik vs Grip - publication automatique », puis Run workflow avec `true` : rien n'est publié, ça vérifie la clé et les deux comptes. Si c'est vert, relance avec `false` pour publier la première vraie vidéo.

Ensuite, le robot tourne tout seul. Si TikTok prend du temps à traiter une vidéo, le robot met un avertissement jaune au lieu de planter. Si GitHub relance l'étape de publication, Zernio ne publie pas la même vidéo deux fois.

### YouTube : « conçu pour les enfants »

YouTube oblige à déclarer si une vidéo est conçue pour les enfants. Si oui, les commentaires et les publicités personnalisées sont coupés. C'est à toi de répondre honnêtement selon le public principal de la série : `true` si c'est d'abord pour les enfants, `false` si c'est pour tout le monde. Le robot refuse de publier sur YouTube tant que ce choix n'est pas fait.
