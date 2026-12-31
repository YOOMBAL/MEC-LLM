# ESPACE EXPÉRIMENTAL E — MEC-LLM

**Ouvert :** 2026-12-29 (MASTER-AUTONOMOUS-1.0, missions 3–4) · **Indépendance :** AUCUNE dépendance à l'approbation D3-R ; AUCUN moteur (M11–M14), AUCUN banc, AUCUN historique modifié.

## Rôle
Espace versionné pour les évolutions autorisées hors D3-R, selon l'architecture cible du prompt maître (composantes 1, 6, 7, 9, 12 : identités, relations, faits, sources, mémoire persistante).

## État des composants (2026-12-30)
| Composant | Fichier | Tests | Statut réel |
|---|---|---|---|
| e1 — mémoire de connaissances | `memoire_connaissances_e1.py` | 30/30 | Implémenté et testé (persistance traçable uniquement) |
| e2 — relations typées | `relations_typees_e2.py` | 58/58 | Implémenté et testé (schéma applique association ≠ causalité ; ne vérifie PAS la vérité) |
| e3 — questions / hypothèses | `questions_hypotheses_e3.py` | 39/39 | Implémenté et testé (mécanismes déclarés ; capacités générales de raisonnement NON démontrées) |
| e4 — autoévaluation | `autoevaluation_e4.py` | en cours | — |

**Suite complète : 127/127** (non-régression re-exécutée à chaque cycle).

## Garanties principales (épinglees par tests)
- e1 : révision sans destruction ; réfutation sans effacement ; refus des doublons exacts ; export avec empreinte + détection d'altération et de compteur falsifié ; continuité des identifiants.
- e2 : types de relations DÉCLARÉS (registre précis, extension contrôlée) ; **association ≠ dépendance ≠ causalité appliquée par la machine** (causalité : mécanisme obligatoire + 2 preuves + 2 sources distinctes, sinon statut forcé « hypothese » et validation refusée) ; contradictions refusées par défaut (forcer → « contested » tracé + résolution par réfutation) ; empreinte par relation + chaîne de hachage d'historique ; cycles de dépendance signalés.
- e3 : dossiers à ≥2 hypothèses concurrentes ; élimination tracée sans effacement ; classement non concluant tant qu'une concurrente vit ; **conclusion par défaut refusée** (1 vivante + ≥2 preuves pour + ≥2 sources distinctes + soutien ≥ 1.0) et toujours « hypothese_mieux_soutenue / provisoire / jamais un fait » ; déductions : prémisse réfutée refusée, déduction jamais un fait ; questions générées avec ancrages + informations manquantes + prédictions discriminantes.

## Limites déclarées (ne pas sur-déclarer)
- Les trois composants MÉMORISENT et STRUCTURENT ; ils ne COMPRENDENT pas et ne vérifient pas la vérité dans le monde.
- Les scores/confiances sont des valeurs déclarées ; leur agrégation est une heuristique de tri, pas une mesure de vérité.
- Aucune capacité générale (langage, monde réel, raisonnement général) n'est démontrée — seuls les mécanismes listés sont testés.
- Qualification : évaluation interne — « NON INDEPENDANTE — ÉVALUATION INTERNE » tant qu'aucun contrôleur indépendant n'est désigné (décision décideur).

## Sauvegardes
`sauvegardes/avant_e2_2026-12-30/`, `sauvegardes/avant_e3_2026-12-30/` (manifestes SHA-256).

## Feuille de route
- **e4 (C07)** — autoévaluation : registre de prétentions par niveau (implémenté / testé / validé-domaine-limité / **capacité générale : refusé par construction** / non démontré) avec preuves = exécutions réelles des suites ; journal d'erreurs (cause racine + test régressif obligatoires) ; prévisions/résultats à verdict CALCULÉ (pas déclaré) ; rapport d'autoévaluation qualifié NON INDEPENDANTE.
- **e5 (proposé)** — boucle observateur de bout en bout sur domaine synthétique : observations e1 → questions e3 → hypothèses concurrentes → élimination par preuves → conclusion provisoire traçable (démonstration d'enchaînement des composants, toujours sans prétendre comprendre).
- **e6 (proposé)** — mémoire des décisions techniques ordinaires avec empreintes + reprise (déjà amorcé par JOURNAL_EVOLUTION/ETAT_REPRISE à la racine MEC-LLM ; e6 l'intégrerait aux outils e1–e4).
- **Prospectif (décision décideur)** : toute intégration aux moteurs gelés (M11–M14) ou au lexique v1.0.x est INTERDITE sans décision ; v1.0.3 reste PRÊTE POUR DÉCISION, non approuvée.

## Règles de l'espace
1. Toute évolution : sauvegarde → développement → tests (normaux/limites/contradictoires) → non-régression → empreintes → journal.
2. Interdits : modifier les moteurs gelés, les bancs, les attendus historiques, le journal de règles historique ; franchir le point d'arrêt D3-R ; corriger les attendus pour réussir.
3. Causes profondes corrigées, jamais les symptômes ; anomalies consignées dans JOURNAL_EVOLUTION_MEC_LLM.md.
4. Qualification : évaluation interne — jamais présentée comme validation externe.
