# D5-P108 — Orchestration du cycle expérimental

## Objet
P108 relie les fonctions existantes P105 (diagnostic séparé de VALIDATION et TEST),
P106 (priorisation déterministe des plans) et P107 (intégration contrôlée des
résultats). Il fournit une entrée cohérente pour préparer un cycle puis traiter
un résultat fourni explicitement.

## Ce que le module fait
- diagnostique chaque hypothèse à partir de son dossier d'observations ;
- construit les enregistrements attendus par P106 et classe les plans proposés ;
- transmet à P107 un résultat explicitement fourni par l'appelant ;
- indique si le cycle de VALIDATION doit être préparé à nouveau ;
- conserve le cloisonnement TEST et le caractère append-only géré par P107.

## Ce que le module ne fait pas
- ne recherche ni ne télécharge de corpus ;
- n'authentifie pas les sources ni leur indépendance ;
- n'exécute pas les expériences ni n'annote des données ;
- ne crée pas d'observations, de faits ou de règles ;
- ne promeut pas automatiquement une hypothèse ;
- ne prouve aucune découverte linguistique ou vérité objective.

## Tests et qualification
Les tests sont synthétiques et vérifient les interfaces, les transitions,
la séparation des partitions, la non-mutation des entrées et les refus.
Une réussite des tests prouve seulement le comportement logiciel testé.
Elle ne constitue pas une validation empirique des hypothèses grammaticales.

## Limite expérimentale restante
Pour progresser vers une généralisation linguistique réelle, il faut un corpus
autorisé, des annotations et des partitions d'évaluation réellement indépendantes,
des prédictions préenregistrées et une évaluation externe non co-conçue avec
le système. P108 ne remplace aucun de ces prérequis.
