# Kik vs Grip — fiabilité (24 décembre 2026)

## Contexte et périmètre
Le dépôt public kikvsgrip-robots reste le dépôt de production. Le dépôt privé historique et ses horaires ne sont pas modifiés. Conserver Python, Pollinations, Zernio, les marques et la cadence actuelle. Pas de création de nouveaux contenus, d'annulation ou de republication pendant la réparation.

## Incidents constatés
- Deux premiers passages du robot de commentaires : réponses envoyées, conflit Git à la sauvegarde. Les quatre suivants ont réussi. Dernier passage : 44 réponses.
- YouTube #14 (run 51637313611) : 7 posts acceptés, puis miniature manquante de youtube/odd2-short-03. Le passage #15 a programmé cette dernière. Ne pas relancer #14 : conserver l'historique.
- Annulation Zernio : un DELETE accepté n'implique pas que la publication a disparu; exiger une lecture GET 404 avant tout remplacement.

## Correctifs
- robot/save_state.py : commits limités aux traces réellement écrites; fetch/rebase/push, fusion trois voies des JSON connus, sans force push. Un conflit ambigu ou un échec de push reste rouge et demande rapprochement Zernio avant réessai.
- robot/reliability.py : contrôle du lot entier avant envoi (métadonnées, vraie miniature JPEG, vidéo lisible avec FFprobe, délai), écriture JSON atomique et validation des réponses Zernio.
- YouTube et TikTok : sauvegarde locale après chaque envoi accepté; ID de post et clé idempotente stables; pas de renvoi d'une trace active; remplacement seulement après GET 404. En cas de résultat ambigu, arrêter le reste du lot.
- Facebook prepared Kik/Red Kop : garde par compte, signature et créneau; vérifier la trace distante, enregistrer le Reel avant la Story; pas de nouvelle publication si la trace est ambiguë. Les autres pages conservent leur comportement de publication.
- Commentaires : 4 passages toutes les 6 h, 25 par réseau, 75 au plus en pratique; temporisation 30–90 s conservée. Ne pas répondre si fil incomplet, compte non vérifié ou commentaire déjà répondu. Les erreurs HTTP réelles ne sont pas masquées. Pas de contenu brut des réponses ni de corps d'erreur API dans les nouveaux logs.
- Outils d'annulation : vérification individuelle du statut programmé, confirmation GET 404, trace mise à jour; Story distincte du Reel. Remake manuel bloque si IDs manquants ou annulation incertaine.
- Santé Zernio : contrôle quotidien en lecture seule (comptes, sept prochains jours, créneaux multiples, Stories exclues). Rapport de stock, pas de publication. Les publications créées directement dans les réseaux ne peuvent pas toutes être comptées.
- CI indépendante hors ligne : tests sans clés API ni appel réseau social. Échecs historiques restent visibles; ne jamais les relancer uniquement pour obtenir une coche verte.

## Stockage, sécurité et limites
Le dépôt public était d'environ 1,24 Go, privé 1,9 Go. Ne pas supprimer ni réécrire l'historique : des médias ou URLs sont encore utilisés par Zernio. Avant toute migration, inventorier les références actives et conserver copie vérifiée. Archiver les anciens rendus séparément après confirmation des publications; éviter de commiter build/, caches et temporaires. Les accès restent dans GitHub Secrets; ne jamais copier les secrets, commentaires privés, URLs signées ou tokens dans le dépôt public, le journal ou les notifications. Examiner séparément le passé du dépôt avec GitHub Secret Scanning, si disponible; aucune rotation ou suppression à l'aveugle.

## Validation
Tests Python hors ligne : fusion concurrente réelle via dépôt Git local, refus du lot avec miniature absente, trace existante ignorée, refus d'un statut de publication ambigu, annulation non confirmée, contrôle du stock, exclusion des commentaires déjà répondus et incomplets. YAML/Python analysés localement. Les tests ne garantissent pas la disponibilité des API ni la publication native. Après déploiement, vérifier le nouveau workflow CI, le contrôle de stock et les prochains passages normaux; ne pas republier pour valider.

