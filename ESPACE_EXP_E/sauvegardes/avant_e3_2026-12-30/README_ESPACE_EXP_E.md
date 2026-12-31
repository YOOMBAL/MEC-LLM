# ESPACE EXPÉRIMENTAL E — MEC-LLM

**Ouvert :** 2026-12-29 (MASTER-AUTONOMOUS-1.0, missions 3–4) · **Indépendance :** AUCUNE dépendance à l'approbation D3-R ; AUCUN moteur (M11–M14), AUCUN banc, AUCUN historique modifié.

## Rôle
Espace versionné pour les évolutions autorisées hors D3-R, selon l'architecture cible du prompt maître (composantes 1, 6, 7, 9, 12 : identités, relations, faits, sources, mémoire persistante).

## Composant e1 — mémoire de connaissances (`memoire_connaissances_e1.py`)
- Stockage traçable : chaque entrée = {type, contenu, source, confiance ∈ [0,1], statut ∈ {hypothese, validee, contested, refutee}, historique}.
- Garanties : révision sans destruction (ancien contenu conservé dans l'historique) ; réfutation sans effacement ; refus des doublons exacts ; export/import avec empreinte de contenu vérifiée au chargement (détection d'altération).
- Limites déclarées : ce composant MÉMORISE, il ne COMPREND pas ; aucune capacité générale n'est déclarée — seule la persistance traçable est démontrée par tests.

## Tests
`python3 tests_memoire_e1.py` (28 tests unittest) — couverture : validations d'entrée, identifiants, doublons, recherche, révision traçable, contestation/réfutation, statistiques, persistance + détection d'altération et de compteur falsifié, continuité des identifiants après chargement.

## Feuille de route (cycles suivants, même espace)
- **e2** — base des relations (liens typés entre entrées, avec preuve et statut ; interdiction de confondre association et causalité).
- **e3** — générateur de questions / hypothèses (décomposition de problèmes, observations discriminantes).
- **e4** — autoévaluation (comparaison prévision/résultat, journal des erreurs réutilisable).

## Règles de l'espace
1. Toute évolution : sauvegarde → développement → tests → empreintes → journal.
2. Interdits : modifier les moteurs gelés, les bancs, les attendus historiques, le journal de règles historique ; franchir le point d'arrêt D3-R.
3. Qualification : évaluation interne — jamais présentée comme validation externe.
