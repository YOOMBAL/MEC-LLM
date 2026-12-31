# D5-P16 — mémoire persistante et sélection active

P16 donne un support de persistance à la mémoire contrastive P15 et une procédure pour choisir les prochaines paires à faire arbitrer par un humain.

## 1. Journal durable
- Format JSONL versionné, sans écrasement ni API de suppression.
- Chaîne SHA-256 séquentielle : numéro, empreinte précédente et contenu sont contrôlés à la relecture.
- Ajout append-only, vidage et `fsync`; relecture complète après chaque ajout.
- Détection d'une altération, d'une ligne tronquée, d'un saut de séquence ou d'une écriture fondée sur une empreinte périmée.
- Corrections enregistrées comme de nouveaux événements; l'ancien jugement reste dans l'historique.

**Limite de sécurité :** une chaîne de hash détecte les altérations si l'empreinte de référence est conservée hors du fichier. Elle ne prouve pas l'authenticité d'un auteur et un attaquant qui réécrit tout le journal peut recalculer les hashes. Un seul processus écrivain est pris en charge; aucun verrou interprocessus n'est implémenté.

## 2. Comparaison symétrique
Les décisions EQUIVALENT/DISTINCT portent sur une paire. P16 compare les deux orientations (A,B) et (B,A), afin que le seul ordre d'entrée ne modifie pas le classement. Un cas déjà jugé est ignoré même s'il est présenté dans l'ordre inverse.

## 3. Choix des exemples à apprendre
Le sélecteur classe les paires inédites selon leur proximité avec les exemples et le conflit éventuel entre décisions positives et négatives. Il prépare une file de questions destinées au décideur humain. Son score est une heuristique de priorité, pas une mesure probabiliste calibrée; aucune étiquette n'est inventée.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p16 -p "test_*.py" -v`

Tests internes de développement, non indépendants. P16 n'établit ni compréhension autonome ni découverte scientifique.
