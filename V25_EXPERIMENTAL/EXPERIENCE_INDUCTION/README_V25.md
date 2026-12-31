# MEC-LLM V25 — INDUCTION (README)

**Version :** V25 — apprendre à partir d'observations.
**Dossier :** `MEC-LLM/V25_EXPERIMENTAL/EXPERIENCE_INDUCTION/`
**V24 :** conservée intacte dans `MEC-LLM/V24_EXPERIMENTAL/EXPERIENCE_CAPACITES/`.

## Capacité nouvelle

Le système reçoit des exemples **sans** recevoir la règle. Il propose des
règles candidates, cherche des contre-exemples, teste sur des observations
nouvelles, mesure ses erreurs, et **demande une validation humaine** avant
tout usage d'une règle.

## Corrections intégrées (arbitrage officiel)

- **F1** : une négation explicite bloque l'héritage positif.
- **F2** : R5 (négation) avant R1 (transitivité), dans toutes les fonctions.
- **F3c** : R6 symétrie de `est_identique_à` ; R8 transitivité (distincte).
- **F5** : R7 héritage des négations sur règle explicite, sinon `A_VERIFIER`.

## Reproduction

```bash
cd MEC-LLM/V25_EXPERIMENTAL/EXPERIENCE_INDUCTION

# 1. Tests de corrections (F1/F2/F3c/F5 + non-regression)
python3 mec_tests_corrections.py tout        # attendu : 35 REUSSI

# 2. Protocole experimental complet
python3 mec_experiences.py                   # produit JOURNAL_EXECUTION.txt
                                             # et RESULTATS_V25.json

# 3. Verification independante
python3 mec_verification.py .                # attendu : 14/14 CONFORME
```

## Résultats attendus

| Mesure | Attendu |
|---|---|
| Tests de corrections | 35/35 |
| Expériences (J1–J6 + validation humaine) | 7/7 |
| Évaluateur indépendant | 11 conformes, 0 écart |
| Vérification indépendante | 14/14 CONFORME |

## Statuts épistémologiques

`OBSERVATION` · `HYPOTHESE` · `PARTIELLE` · `REFUTEE` · `INSUFFISANT` ·
`A_VERIFIER` · `DEDUCTION` · `CONTREDIT`

Aucune règle candidate ne devient utilisable sans validation humaine explicite.
Aucune loi scientifique n'est revendiquée.

## Livrables

Voir `RAPPORT_SCIENTIFIQUE_MEC_LLM_V25.md` (§I) et `EMPREINTES_SHA256.txt`.
