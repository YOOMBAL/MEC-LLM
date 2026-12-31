# MEC-LLM

Projet de recherche et développement d'un système cognitif local, français d'abord, à mémoire traçable et raisonnement contrôlé.

## État du dépôt — 31 décembre 2026

L'instantané Windows du 31-12-2026 a été transféré sur la branche `main`. L'arbre Git vérifié contient 10 297 fichiers, 1 373 dossiers et 117 302 082 octets déclarés ; l'arbre était non tronqué. L'inventaire de l'archive source, son SHA-256 et les limites de comparaison sont consignés dans [INVENTAIRE_IMPORT_2026-12-31.md](INVENTAIRE_IMPORT_2026-12-31.md).

**Important :** cette vérification porte sur la présence structurelle des objets dans GitHub. Elle ne constitue pas une comparaison bit-à-bit des 10 294 fichiers de l'archive ni une exécution complète des suites de tests. L'écart de trois fichiers et de 462 octets avec l'inventaire initial doit être rapproché du manifeste local.

## Axes de recherche

- Noyau expérimental e1–e7 et intégration C12.
- Recherche D : front-end linguistique, indexation, acquisition et abstraction.
- D5-P01 : prototype initial d'abstraction typée, conservé sur sa branche historique.
- D5-P02 : durcissement expérimental isolé sur la branche `dev/d5-p02`.
- Audit structurel du dépôt sur `dev/d5-p02-audit`.

## Discipline de conservation et de preuve

- Les versions historiques, bancs scellés, journaux et sauvegardes restent immuables.
- Aucune déduplication ni suppression de sauvegarde sans inventaire SHA-256 et décision explicite.
- Les nouvelles recherches vivent dans des dossiers et branches expérimentaux distincts.
- Aucun résultat synthétique n'est présenté comme une validation indépendante.
- Une proposition n'est jamais promue automatiquement en fait.
- Les tests ne sont déclarés réussis que lorsqu'ils ont été exécutés et que leurs sorties sont conservées.

## Prochaine étape

D5-P02 : exécuter les tests locaux, renforcer les cas composés et contre-exemples, puis préparer un banc DEV/VAL d'au moins 120 situations. Le banc VAL doit être scellé avant toute évaluation du prototype. Aucun résultat de validation générale n'est revendiqué.
