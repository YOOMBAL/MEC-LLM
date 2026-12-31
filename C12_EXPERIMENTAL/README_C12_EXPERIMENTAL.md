# C12_EXPERIMENTAL — INTÉGRATION COGNITIVE (cycle C12)

**Qualification : NON INDEPENDANTE — ÉVALUATION INTERNE.** Ce répertoire contient le cycle C12 du protocole MEC-LLM MASTER-AUTONOMOUS-1.0 : une couche cognitive qui raisonne sur les connaissances **conservées** (e1–e7 de `ESPACE_EXP_E/`), avec mesure anti-auto-illusion.

## Contenu

| Fichier | Rôle |
|---|---|
| `integration_cognitive_c12.py` | moteur cognitif : compréhension (§4.1), récupération anti-confirmatoire via e7 (§4.2), raisonnement traçable rejouable (§4.3), déduction contrôlée (§4.4), refus justifiés (§4.5), apprentissage (§4.6), autocorrection (§4.7) ; moteur FRAIS par problème |
| `tests_integration_cognitive_c12.py` | 42 tests unitaires/intégration du moteur |
| `tests_integration_reelle_c12.py` | 16 tests d'intégration **réelle** e1–e7 (§10) : aucune mémoire parallèle, identifiants préservés, statuts gouvernants, 0 causalité inférée |
| `bancs_c12.py` | générateurs des 8 expériences A–H + scellement SHA-256 |
| `bancs/` | bancs scellés DEV/VAL (1000 problèmes chacun) + certificats de scellement |
| `campagne_c12.py` | phase 1 **aveugle** : conditions A (sans e7) / B (récupération contrôlée) / C (récupération normale) ; lots E export→empreintes→suppression→rechargement réel |
| `reponses_brutes/` | 6000 réponses brutes conservées AVANT toute comparaison |
| `evaluation_c12.py` | évaluateur **séparé** : verdicts (réussite/échec/abstention correcte ou incorrecte/invention), reconstruabilité hors règles récupérées, indicateurs §9 |
| `analyse_c12.py` → `ANALYSE_C12_PAR_EXPERIENCE.json` | analyse calculée depuis les traces brutes (jamais à la main) : contre-exemples réels, limites, confiance |
| `RESULTATS_C12_CAMPAGNE.json` | résultats réels + verdicts §13 |
| `RAPPORT_FINAL_C12.md` | rapport final — **échecs réels de la passe 1 consignés** + causes racines |
| `MANIFESTE_SHA256_C12.txt` | empreintes SHA-256 de tous les livrables |
| `controleur_c12.py` | contrôleur de reprise (doit reconnaître C12) |

## Résultats (passe finale, mêmes bancs scellés)

- Taux globaux : DEV/VAL — A 0.635 · B 0.695 · **C 1.000**.
- Effet mémoire (ΔC−A) : C/E/H +1.00, D +0.65, G +0.40 → **DÉMONTRÉ_DANS_LE_DISPOSITIF** (critère restreint aux expériences mémoire-dépendantes par construction ; C-NON contrôle négatif exclu).
- Verdicts §13 : 9 capacités **VALIDEE_DANS_UN_DOMAINE_LIMITE** ; VALIDEE_INDEPENDAMMENT jamais revendiqué ; « intelligence générale » jamais affirmé.

## Reproduction

```bash
python3 bancs_c12.py        # régénère + scelle les bancs (graines fixes)
python3 campagne_c12.py     # phase 1 aveugle (6 passes, réponses brutes)
python3 evaluation_c12.py   # évaluateur séparé → RESULTATS
python3 analyse_c12.py      # analyse depuis les traces brutes
python3 controleur_c12.py   # contrôleur de reprise
```

## Interdits rappelés

mémoire ≠ compréhension ; association ≠ causalité ; mémorisation ≠ intelligence ; jamais de capacité non démontrée prétendue ; jamais de recalcul d'empreinte pour faire disparaître une divergence ; décisions humaines (e6) intouchables.
