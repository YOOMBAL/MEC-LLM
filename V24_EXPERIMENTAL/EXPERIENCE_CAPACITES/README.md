# MEC-LLM — EXPÉRIENCE_CAPACITES (V24_EXPERIMENTAL)

Espace expérimental **indépendant** du projet MEC-LLM.
Aucun fichier préexistant n'a été modifié : le dossier a été créé entièrement neuf le
2026-12-28, après un audit montrant l'absence de projet MEC-LLM dans l'environnement accessible.

**Nature du système :** prototype de **raisonnement symbolique**.
Ce n'est **ni** un réseau neuronal, **ni** un LLM complet, **ni** une intelligence autonome.

---

## 1. Contenu du dossier

| Fichier | Description |
|---|---|
| `mec_memoire.py` | Mémoire des connaissances (enregistrement, recherche, doublons, JSON/SQLite, empreinte SHA-256) |
| `mec_raisonnement.py` | Déduction (R1–R5) et héritage des propriétés |
| `mec_contradictions.py` | Détection des contradictions (aucune résolution automatique) |
| `mec_moteur_experimental.py` | Façade principale + journal d'exécution |
| `mec_tests.py` | 26 tests unitaires + 10 tests de robustesse |
| `mec_experiences.py` | Les 6 expériences protocolées |
| `mec_verification.py` | **Vérification indépendante** (ne importe pas le moteur) |
| `RESULTATS_EXPERIMENTAUX.json` | Résultats structurés (exécution définitive) |
| `JOURNAL_EXECUTION.txt` | Sorties réelles horodatées |
| `RAPPORT_SCIENTIFIQUE_MEC_LLM.md` | Rapport complet (sections A–H) |
| `LIMITES_ET_ANOMALIES.md` | Anomalies, corrections, limites |
| `RESULTATS_EXPERIMENTAUX_RUN1.json` | **Première** exécution complète (comparaison de reproductibilité) |
| `JOURNAL_EXECUTION_RUN1.txt` | Journal de la première exécution complète |
| `JOURNAL_TESTS_UNITAIRE.txt` | Trace du premier essai des tests |
| `JOURNAL_RUN2_EXTRAIT.txt` | Sortie console de la seconde exécution |

---

## 2. Prérequis

- **Python 3.10+** (développé et testé sous **Python 3.13.18**)
- **Aucune dépendance externe** : bibliothèque standard uniquement
- Système : tout (testé sous Linux Debian 13 ; le code est portable sous Windows/macOS)

Vérification rapide :

```bash
python3 --version
python3 -c "import json, sqlite3, hashlib, tracemalloc, time, subprocess, tempfile; print('OK')"
```

---

## 3. Reproduire les expériences (3 commandes)

```bash
cd MEC-LLM/V24_EXPERIMENTAL/EXPERIENCE_CAPACITES

# 1) Vérifier la syntaxe de tous les modules
python3 -m py_compile *.py

# 2) Exécuter les 6 expériences + 26 tests unitaires + 10 tests de robustesse
#    (écrit JOURNAL_EXECUTION.txt et RESULTATS_EXPERIMENTAUX.json)
python3 mec_experiences.py

# 3) Vérifier les résultats de façon indépendante (28 contrôles)
python3 mec_verification.py .
```

Sortie attendue de l'étape 2 :

```json
{
  "experiences_reussies": 6,
  "experiences_echouees": 0,
  "experiences_non_concluantes": 0,
  "tests_unite_reussis": 26, "tests_unite_echoues": 0, "tests_unite_non_concluants": 0,
  "tests_robustesse_reussis": 10, "tests_robustesse_echoues": 0, "tests_robustesse_non_concluants": 0
}
```

Sortie attendue de l'étape 3 :

```
CONTROLES OK : 28/28
VERDICT      : CONFORME
```

---

## 4. Tests seuls

```bash
python3 mec_tests.py JOURNAL_TESTS_UNITAIRE.txt
```

Les tests distinguent explicitement **REUSSI**, **ECHOUE**, **NON_CONCLUANT** et
**NON_EXECUTE**. Aucun test n'est déclaré réussi sur la simple absence d'exception.

---

## 5. Utiliser le moteur dans un autre script

```python
from mec_moteur_experimental import MoteurExperimental

m = MoteurExperimental()

# Apprendre des faits (type ACQUIS, jamais DEDUIT)
m.apprendre("canari", "est_un", "oiseau", "ma_source")
m.apprendre("oiseau", "est_un", "animal", "ma_source")
m.apprendre("animal", "possede_propriete", "vivant", "ma_source")

# Questionner (réponse justifiée)
p = m.questionner("canari", "est_un", "animal")
print(p.statut)     # DEDUIT
print(p.regle)      # R1_TRANSITIVITE_EST_UN
print(p.premices)   # [FAIT_0001, FAIT_0002]
print(p.etapes)     # étapes complètes du raisonnement

# Détecter les contradictions (sans jamais les résoudre seul)
for c in m.diagnostics():
    print(c.id, c.type, c.fait_a, c.fait_b)

# Résoudre uniquement sur décision humaine explicite
# m.resoudre_humain(c, "conserver_A_rejeter_B")

# Persistance
m.sauvegarder("ma_memoire.json")
m2 = MoteurExperimental.charger("ma_memoire.json")
```

---

## 6. Garanties du prototype

- Une **déduction** est enregistrée avec le type `DEDUIT`, **jamais** `ACQUIS`.
- Un **doublon** est refusé ; un **identifiant en doublon** est refusé.
- Aucune **suppression** : un fait rejeté reste conservé avec le statut `REJETE`.
- Aucune **résolution automatique** de contradiction.
- Les faits `DEDUIT` ne servent **jamais** de prémisse (anti-circularité).
- Cycles et profondeur bornés (50 par défaut).
- **Héritage descendant uniquement** : une propriété du poisson n'est jamais
  attribuée au canari.

---

## 7. Limites à connaître avant toute réutilisation

Non implémentés : apprentissage de règles par induction, réseau neuronal,
compréhension du langage naturel, raisonnement non monotone (exceptions),
gestion de l'incertitude, raisonnement temporel.
Limites détaillées : `LIMITES_ET_ANOMALIES.md`.

---

## 8. Avertissement scientifique

Les temps mesurés dans ce protocole sont de l'ordre de la **milliseconde** et varient
de ±40 % entre deux exécutions : ce ne sont **pas** des benchmarks.
Aucune découverte scientifique n'est revendiquée. Les capacités démontrées sont
**symboliques** : réussite technique ≠ raisonnement général ≠ intelligence.
