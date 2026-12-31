# D5-P02 — RAPPORT DE DURCISSEMENT 2

Date : 2026-12-31  
Branche : `dev/d5-p02-hardening-20261231`  
Base : `dev/d5-p02-clean`  
Commit vérifié : `2903a6ff0df13d4525efdc435a31b2a63b6d72f9`

## Découverte de revue

La revue du code a révélé un défaut prudentiel dans le traitement des contre-exemples. Le moteur utilisait le même filtre que pour les prémisses positives. Or ce filtre écartait un fait contradictoire lorsque sa source était vide ou son statut non admissible. Un contre-exemple mal documenté pouvait donc être ignoré et laisser passer un candidat.

## Correction

- Ajout de `_contre_exemple_compatible`.
- La comparaison d'un contre-exemple porte sur le prédicat, l'arité et la cohérence des entités déjà liées.
- La source et le statut ne neutralisent plus un signal contradictoire.
- Les variables non liées sont traitées comme des jokers conservateurs pour éviter de laisser passer une contradiction potentielle.
- Le comportement reste un refus, sans promotion de faits ni écriture mémoire.

## Régressions ajoutées

Trois tests supplémentaires :
1. Un contre-exemple structurellement correspondant, mais avec statut refusé, bloque le candidat.
2. Un contre-exemple structurellement correspondant, mais sans source, bloque le candidat.
3. Une règle dont la conclusion utilise une variable absente des prémisses est rejetée dès la construction, au lieu de provoquer une erreur tardive.

Le nombre de méthodes de test passe de 23 à 26.

## Résultat CI

Workflow : [D5-P02 tests — run 53043822779](https://github.com/YOOMBAL/MEC-LLM/actions/runs/53043822779)

- Compilation Python 3.11 : réussite.
- 26 méthodes de tests unitaires : réussite.
- Banc DEV de 120 cas : réussite.
- Conclusion GitHub Actions : `success`.

## Limites restantes à traiter

- La provenance de règle est exigée comme champ, mais aucune relation formelle entre les identifiants de provenance de règle et les sources des faits n'est encore vérifiée. Une simple étiquette de source ne prouve pas la vérité d'un fait.
- Les prédicats sont des symboles exacts ; aucun traitement du français libre, des synonymes ou des paraphrases.
- Les domaines, types, statuts et préconditions sont fournis par l'appelant et ne sont pas vérifiés auprès d'une autorité externe.
- Le banc DEV reste co-construit avec le prototype. Le présent rapport ne revendique pas une évaluation indépendante.
- Les résultats ne démontrent ni compréhension du français, ni transfert général, ni intelligence générale.

## Décision

Correction de prudence intégrée dans une branche isolée et vérifiée par CI. PR à garder en brouillon jusqu'à revue. Aucun changement de `main`, aucune fusion et aucune modification des versions historiques.
